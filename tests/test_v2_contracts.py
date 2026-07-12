"""Contract tests for the normative v2 schemas and deterministic rule set."""
from copy import deepcopy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator, FormatChecker

from trading_agent.engine import evaluate_contract, score_signals

ROOT = Path(__file__).parents[1]
SCHEMAS = ROOT / "schemas"
RULES = ROOT / "rules" / "v2"


def load_json(name):
    return json.loads((SCHEMAS / name).read_text(encoding="utf-8"))


def load_yaml(name):
    return yaml.safe_load((RULES / name).read_text(encoding="utf-8"))


@pytest.fixture
def snapshot():
    return json.loads((ROOT / "tests" / "fixtures" / "base_snapshot.json").read_text(encoding="utf-8"))


def errors(schema_name, instance):
    validator = Draft202012Validator(load_json(schema_name), format_checker=FormatChecker())
    return list(validator.iter_errors(instance))


def test_schemas_are_valid_draft_2020_12():
    for name in ("market_snapshot.schema.json", "agent_output.schema.json"):
        Draft202012Validator.check_schema(load_json(name))


def test_market_snapshot_accepts_complete_causal_snapshot(snapshot):
    assert not errors("market_snapshot.schema.json", snapshot)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda s: s.pop("decision_time"),
        lambda s: s["sources"][0].pop("ttl_seconds"),
        lambda s: s["sources"][0].pop("provider"),
        lambda s: s["data_quality"].pop("partial"),
        lambda s: s["bars"][0].pop("is_closed"),
        lambda s: s["calendar"]["events"][0].pop("lifecycle"),
    ],
)
def test_market_snapshot_rejects_missing_contract_fields(snapshot, mutation):
    mutation(snapshot)
    assert errors("market_snapshot.schema.json", snapshot)


def test_market_snapshot_rejects_unknown_fields(snapshot):
    snapshot["silent_default"] = True
    assert errors("market_snapshot.schema.json", snapshot)


def valid_output():
    return {
        "schema_version": "2.0.0",
        "snapshot_id": "snap-001",
        "decision_time": "2026-07-13T12:00:00Z",
        "decision": "BUY",
        "setup_quality_score": 82,
        "quality_band": "high",
        "risk_percent": 0.5,
        "entry": 1.105,
        "stop_loss": 1.1,
        "targets": [1.115],
        "costs": {"unit":"price_per_unit_round_trip", "spread": 0.0001, "commission": 0.00002, "slippage": 0.00003, "swap_roll":0},
        "gross_rr": 2.0,
        "net_rr": 2.1,
        "rules_passed": ["DATA_VALID"],
        "rules_failed": [],
        "vetoes": [],
        "warnings": [],
        "explanation": "All mandatory gates passed.",
    }


def test_agent_output_uses_single_quality_score_and_net_rr():
    output = valid_output()
    assert not errors("agent_output.schema.json", output)
    output["total_score"] = 82
    assert errors("agent_output.schema.json", output)


def test_no_trade_output_forbids_executable_order_fields():
    output = valid_output()
    output.update(
        decision="NO_TRADE",
        setup_quality_score=0,
        quality_band="reject",
        vetoes=["STALE_MANDATORY_FEED"],
    )
    assert errors("agent_output.schema.json", output)
    for key in ("risk_percent", "entry", "stop_loss", "targets", "costs", "gross_rr", "net_rr"):
        output.pop(key)
    assert not errors("agent_output.schema.json", output)


def test_agent_output_rejects_score_band_mismatch():
    output = valid_output()
    output["quality_band"] = "elite"
    assert errors("agent_output.schema.json", output)


def test_rules_have_fixed_priority_and_stop_after_veto():
    policy = load_yaml("decision_policy.yaml")
    assert policy["stop_after_veto"] is True
    assert policy["evaluation_order"] == [
        "input_schema", "data_quality", "calendar", "causality", "safety",
        "portfolio", "net_rr", "scoring", "decision",
    ]
    priorities = [rule["priority"] for rule in policy["veto_rules"]]
    assert priorities == sorted(priorities)
    assert len(priorities) == len(set(priorities))
    assert all(rule["action"] == "NO_TRADE" for rule in policy["veto_rules"])


def test_all_required_fail_closed_vetoes_are_normative():
    policy = load_yaml("decision_policy.yaml")
    ids = {rule["id"] for rule in policy["veto_rules"]}
    assert {
        "INPUT_SCHEMA_INVALID", "MANDATORY_FEED_MISSING", "MANDATORY_FEED_STALE",
        "CLOCK_SKEW_EXCEEDED", "PARTIAL_SNAPSHOT", "CALENDAR_MISSING_OR_STALE",
        "EVENT_BLACKOUT_ACTIVE", "UNCLOSED_BAR", "LOOKAHEAD_DATA",
        "PORTFOLIO_LIMIT_EXCEEDED", "CORRELATED_LIMIT_EXCEEDED", "NET_RR_BELOW_MINIMUM",
    } <= ids


def test_calendar_windows_are_tier_specific_and_lifecycle_complete():
    calendar = load_yaml("calendar.yaml")
    assert calendar["missing_or_stale_action"] == "NO_TRADE"
    assert calendar["event_lifecycle"] == ["scheduled", "active", "released", "revised", "cancelled"]
    assert calendar["calendar_feed"] == {
        "mandatory": True,
        "ttl_source": "source.ttl_seconds",
        "freshness_basis": "source.observed_at",
    }
    assert calendar["window_semantics"]["anchor"]["released"] == "released_at"
    assert calendar["window_semantics"]["anchor"]["revised"] == "revised_at"
    windows = calendar["blackout_windows_minutes"]
    assert set(windows) == {"tier_1", "tier_2", "tier_3"}
    assert windows["tier_1"]["pre"] > windows["tier_2"]["pre"] > windows["tier_3"]["pre"]
    assert windows["tier_1"]["post"] > windows["tier_2"]["post"] > windows["tier_3"]["post"]


def test_score_groups_are_capped_and_bands_do_not_overlap():
    scoring = load_yaml("scoring.yaml")
    assert scoring["score_name"] == "setup_quality_score"
    groups = scoring["groups"]
    assert sum(group["cap"] for group in groups) == scoring["maximum_score"] == 100
    assert all(sum(item["points"] for item in group["signals"]) >= group["cap"] for group in groups)
    bands = scoring["bands"]
    assert bands[0]["min_inclusive"] == 0
    for left, right in zip(bands, bands[1:]):
        assert left["max_exclusive"] == right["min_inclusive"]
    assert bands[-1]["max_inclusive"] == 100


def test_risk_rules_define_portfolio_correlation_and_net_cost_rr():
    risk = load_yaml("risk.yaml")
    limits = risk["limits_percent"]
    assert {"per_trade", "portfolio_open_risk", "correlated_cluster_risk", "daily_loss", "weekly_loss"} <= set(limits)
    rr = risk["net_rr"]
    assert rr["minimum"] > 0
    assert rr["formula"] == "(gross_reward - total_costs) / (gross_risk + total_costs)"
    assert rr["total_costs"] == ["spread", "commission", "slippage", "swap_roll"]


def test_agent_output_enforces_minimum_net_rr_and_band_action():
    output = valid_output()
    output["net_rr"] = 1.999
    assert errors("agent_output.schema.json", output)
    for band, score, required_decision in (("reject", 40, "NO_TRADE"), ("watch", 65, "WAIT")):
        candidate = valid_output()
        candidate.update(quality_band=band, setup_quality_score=score)
        assert errors("agent_output.schema.json", candidate)
        candidate["decision"] = required_decision
        for key in ("risk_percent", "entry", "stop_loss", "targets", "costs", "gross_rr", "net_rr"):
            candidate.pop(key)
        if required_decision == "NO_TRADE":
            candidate["vetoes"] = ["SCORE_BELOW_MINIMUM"]
        assert not errors("agent_output.schema.json", candidate)
    output = valid_output()
    output.update(quality_band="high", setup_quality_score=82, decision="WAIT")
    for key in ("risk_percent", "entry", "stop_loss", "targets", "costs", "gross_rr", "net_rr"):
        output.pop(key)
    assert errors("agent_output.schema.json", output)


def test_event_lifecycle_timestamps_are_conditionally_required(snapshot):
    event = snapshot["calendar"]["events"][0]
    event["lifecycle"] = "released"
    assert errors("market_snapshot.schema.json", snapshot)
    event["released_at"] = "2026-07-13T11:50:00Z"
    assert not errors("market_snapshot.schema.json", snapshot)
    event["lifecycle"] = "revised"
    assert errors("market_snapshot.schema.json", snapshot)
    event["revised_at"] = "2026-07-13T11:55:00Z"
    assert not errors("market_snapshot.schema.json", snapshot)


def test_snapshot_requires_auditable_signal_and_cluster_dependencies(snapshot):
    snapshot["signals"][0].pop("observed_at")
    assert errors("market_snapshot.schema.json", snapshot)
    snapshot["signals"][0]["observed_at"] = "2026-07-13T11:59:59Z"
    snapshot["candidate_trade"].pop("correlation_clusters")
    assert errors("market_snapshot.schema.json", snapshot)
    snapshot["candidate_trade"]["correlation_clusters"] = ["usd-short"]
    snapshot["portfolio"]["positions"].append({"position_id":"p","risk_percent":0.1,"correlation_clusters":["usd-short"]})
    snapshot["portfolio"]["positions"][0].pop("correlation_clusters")
    assert errors("market_snapshot.schema.json", snapshot)


@pytest.mark.parametrize(
    "mutate, expected",
    [
        (lambda s: s["sources"].pop(0), "MANDATORY_FEED_MISSING"),
        (lambda s: s["sources"][0].update(status="error"), "MANDATORY_FEED_MISSING"),
        (lambda s: s["sources"][0].update(observed_at="2026-07-13T11:59:54Z"), "MANDATORY_FEED_STALE"),
        (lambda s: s["sources"][0].update(status="partial"), "PARTIAL_SNAPSHOT"),
        (lambda s: s["data_quality"].update(clock_skew_seconds=2.01), "CLOCK_SKEW_EXCEEDED"),
        (lambda s: s["calendar"].update(status="error"), "CALENDAR_MISSING_OR_STALE"),
        (lambda s: s["signals"][0].update(observed_at="2026-07-13T12:00:01Z"), "LOOKAHEAD_DATA"),
        (lambda s: s["bars"][0].update(is_closed=False), "UNCLOSED_BAR"),
    ],
)
def test_behavioral_fail_closed_states(snapshot, mutate, expected):
    mutate(snapshot)
    assert evaluate_contract(snapshot)["veto"] == expected


def test_freshness_uses_observed_at_source_ttl_inclusively(snapshot):
    source = snapshot["sources"][0]
    source.update(observed_at="2026-07-13T11:59:55Z", received_at="2026-07-13T11:00:00Z")
    assert evaluate_contract(snapshot)["veto"] is None
    source["observed_at"] = "2026-07-13T11:59:54.999999Z"
    assert evaluate_contract(snapshot)["veto"] == "MANDATORY_FEED_STALE"


def test_signal_dependencies_enforce_closed_and_causal_bars(snapshot):
    snapshot["bars"][0]["close_time"] = "2026-07-13T12:00:01Z"
    assert evaluate_contract(snapshot)["veto"] == "UNCLOSED_BAR"
    snapshot["bars"][0].update(close_time="2026-07-13T11:59:59Z", is_closed=True)
    snapshot["signals"][0]["bar_dependencies"] = ["unknown-bar"]
    assert evaluate_contract(snapshot)["veto"] == "UNKNOWN_SIGNAL_DEPENDENCY"


@pytest.mark.parametrize(
    "decision_time, lifecycle, timestamp_field, timestamp, blocked",
    [
        ("2026-07-13T13:30:00Z", "scheduled", None, None, True),
        ("2026-07-13T13:29:59Z", "scheduled", None, None, False),
        ("2026-07-13T14:30:00Z", "released", "released_at", "2026-07-13T14:00:00Z", True),
        ("2026-07-13T14:30:01Z", "released", "released_at", "2026-07-13T14:00:00Z", False),
        ("2026-07-13T15:00:00Z", "cancelled", None, None, False),
    ],
)
def test_event_window_boundaries(snapshot, decision_time, lifecycle, timestamp_field, timestamp, blocked):
    snapshot["decision_time"] = decision_time
    snapshot["as_of"] = decision_time
    for source in snapshot["sources"]:
        source["observed_at"] = decision_time
        source["received_at"] = decision_time
    event = snapshot["calendar"]["events"][0]
    event["lifecycle"] = lifecycle
    if timestamp_field:
        event[timestamp_field] = timestamp
    result = evaluate_contract(snapshot)
    assert (result["veto"] == "EVENT_BLACKOUT_ACTIVE") is blocked


def test_first_veto_order_stops_deterministically(snapshot):
    snapshot["sources"][0]["status"] = "stale"
    snapshot["data_quality"]["clock_skew_seconds"] = 99
    result = evaluate_contract(snapshot)
    assert result == {"decision": "NO_TRADE", "veto": "MANDATORY_FEED_STALE"}


def test_future_release_timestamp_is_lookahead(snapshot):
    event = snapshot["calendar"]["events"][0]
    event.update(lifecycle="released", released_at="2026-07-13T12:00:01Z")
    assert evaluate_contract(snapshot)["veto"] == "LOOKAHEAD_DATA"


def test_scoring_deduplicates_signal_ids_and_applies_group_caps():
    asserted = ["higher_timeframe_alignment", "higher_timeframe_alignment", "regime_supports_setup", "macro_alignment"]
    assert score_signals(asserted) == 25


def test_net_rr_and_prospective_portfolio_risk_are_behavioral(snapshot):
    assert evaluate_contract(snapshot)["veto"] is None
    # Keep the sizing declaration internally coherent so these mutations reach
    # the prospective portfolio gates rather than failing the sizing audit.
    snapshot["candidate_trade"].update(risk_percent=1.01, quantity=2.02)
    assert evaluate_contract(snapshot)["veto"] == "PORTFOLIO_LIMIT_EXCEEDED"
    snapshot["candidate_trade"].update(risk_percent=1.0, quantity=2.0)
    snapshot["portfolio"]["positions"].append({
        "position_id": "existing-usd-short",
        "risk_percent": 0.51,
        "correlation_clusters": ["usd-short"],
    })
    assert evaluate_contract(snapshot)["veto"] == "CORRELATED_LIMIT_EXCEEDED"
    snapshot["portfolio"]["positions"][0]["risk_percent"] = 0.5
    snapshot["candidate_trade"]["target"] = 1.115
    assert evaluate_contract(snapshot)["veto"] == "NET_RR_BELOW_MINIMUM"

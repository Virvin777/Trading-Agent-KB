"""Behavior-first tests for the deterministic v2 reference engine."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from trading_agent.engine import evaluate, quality_band, score_signals
from trading_agent.validation import validate_output, validate_snapshot

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def snapshot():
    return json.loads((FIXTURES / "base_snapshot.json").read_text(encoding="utf-8"))


def asserted(snapshot, count=None):
    ids = [signal["signal_id"] for signal in snapshot["signals"]]
    return ids if count is None else ids[:count]


def test_validation_api_reports_paths_and_validates_engine_output(snapshot):
    assert validate_snapshot(snapshot) == []
    broken = deepcopy(snapshot)
    broken.pop("decision_time")
    assert any("decision_time" in error for error in validate_snapshot(broken))
    assert validate_output(evaluate(snapshot)) == []


def test_scoring_is_boolean_deduplicated_capped_and_banded():
    assert score_signals(["higher_timeframe_alignment"] * 3 + ["regime_supports_setup", "macro_alignment"]) == 25
    assert quality_band(0) == "reject"
    assert quality_band(59) == "reject"
    assert quality_band(60) == "watch"
    assert quality_band(69) == "watch"
    assert quality_band(70) == "medium"
    assert quality_band(80) == "high"
    assert quality_band(90) == "elite"
    assert quality_band(100) == "elite"


@pytest.mark.parametrize("direction", ["BUY", "SELL"])
def test_golden_executable_decisions_are_schema_valid(snapshot, direction):
    snapshot["snapshot_id"] = f"golden-{direction.lower()}"
    snapshot["candidate_trade"]["direction"] = direction
    if direction == "SELL":
        snapshot["candidate_trade"].update(entry=1.105, stop_loss=1.110, target=1.094)
        for signal in snapshot["signals"]: signal["direction"] = "SELL"
    result = evaluate(snapshot)
    assert result["decision"] == direction
    assert result["setup_quality_score"] == 100
    assert result["quality_band"] == "elite"
    assert result["rules_failed"] == result["vetoes"] == []
    assert result["net_rr"] >= 2
    assert validate_output(result) == []


def test_golden_wait_for_watch_quality_and_no_candidate(snapshot):
    snapshot.pop("candidate_trade")
    snapshot["signals"] = snapshot["signals"][:5]  # 62 points after caps
    result = evaluate(snapshot)
    assert result["decision"] == "WAIT"
    assert result["quality_band"] == "watch"
    assert result["vetoes"] == []
    assert "NO_EXECUTABLE_SETUP" in result["warnings"]
    assert validate_output(result) == []


def test_high_quality_without_executable_candidate_is_wait_not_inferred_trade(snapshot):
    snapshot.pop("candidate_trade")
    result = evaluate(snapshot)
    assert result["decision"] == "WAIT"
    assert result["quality_band"] == "elite"
    assert result["setup_quality_score"] == 100
    assert result["warnings"] == ["NO_EXECUTABLE_SETUP"]
    assert validate_output(result) == []


def test_golden_no_trade_for_reject_score(snapshot):
    # Retain the mandatory non-scoring stop gate while reducing scoring evidence.
    snapshot["signals"] = [snapshot["signals"][0], snapshot["signals"][-1]]
    result = evaluate(snapshot)
    assert result["decision"] == "NO_TRADE"
    assert result["vetoes"] == ["SCORE_BELOW_MINIMUM"]
    assert "SCORE_BELOW_MINIMUM" in result["rules_failed"]
    assert "entry" not in result
    assert validate_output(result) == []


@pytest.mark.parametrize(
    "mutate,veto",
    [
        (lambda s: s["sources"].pop(0), "MANDATORY_FEED_MISSING"),
        (lambda s: s["sources"][0].update(status="error"), "MANDATORY_FEED_MISSING"),
        (lambda s: s["sources"][0].update(status="stale"), "MANDATORY_FEED_STALE"),
        (lambda s: s["sources"][0].update(status="partial"), "PARTIAL_SNAPSHOT"),
        (lambda s: s["calendar"].update(status="stale"), "CALENDAR_MISSING_OR_STALE"),
        (lambda s: s["calendar"]["events"][0].update(scheduled_at="2026-07-13T12:10:00Z"), "EVENT_BLACKOUT_ACTIVE"),
        (lambda s: s["data_quality"].update(clock_skew_seconds=3), "CLOCK_SKEW_EXCEEDED"),
        (lambda s: s["bars"][0].update(is_closed=False), "UNCLOSED_BAR"),
        (lambda s: s["signals"][0].update(bar_dependencies=["absent"]), "UNKNOWN_SIGNAL_DEPENDENCY"),
        (lambda s: s["signals"][0].update(observed_at="2026-07-13T12:00:01Z"), "LOOKAHEAD_DATA"),
        (lambda s: s["portfolio"].update(daily_loss_percent=2), "LOSS_LIMIT_REACHED"),
        (lambda s: s["portfolio"].update(weekly_loss_percent=5), "LOSS_LIMIT_REACHED"),
        (lambda s: s["portfolio"].update(consecutive_losses=3), "CONSECUTIVE_LOSS_LIMIT_REACHED"),
        (lambda s: s["candidate_trade"].update(risk_percent=1.01), "SIZING_MISMATCH"),
        (lambda s: s["portfolio"].update(open_risk_percent=2.6), "PORTFOLIO_LIMIT_EXCEEDED"),
        (lambda s: s["portfolio"]["positions"].append({"position_id":"p-risk","risk_percent":1.1,"correlation_clusters":["usd-short"]}), "CORRELATED_LIMIT_EXCEEDED"),
        (lambda s: s["candidate_trade"].update(target=1.115), "NET_RR_BELOW_MINIMUM"),
    ],
)
def test_veto_matrix(snapshot, mutate, veto):
    mutate(snapshot)
    result = evaluate(snapshot)
    assert result["decision"] == "NO_TRADE"
    assert result["vetoes"] == [veto]
    assert result["rules_failed"] == [veto]
    assert validate_output(result) == []


def test_invalid_input_fails_closed_without_assuming_identity():
    result = evaluate({"schema_version": "2.0.0"})
    assert result["decision"] == "NO_TRADE"
    assert result["vetoes"] == ["INPUT_SCHEMA_INVALID"]
    assert validate_output(result) == []

    non_object = evaluate(None)
    assert non_object["vetoes"] == ["INPUT_SCHEMA_INVALID"]
    assert validate_output(non_object) == []


def test_first_veto_stops_evaluation_and_scoring(snapshot):
    snapshot["sources"][0]["status"] = "stale"
    snapshot["data_quality"]["clock_skew_seconds"] = 99
    result = evaluate(snapshot)
    assert result["vetoes"] == ["MANDATORY_FEED_STALE"]
    assert result["setup_quality_score"] == 0
    assert result["rules_passed"] == ["INPUT_SCHEMA_VALID", "MANDATORY_FEEDS_PRESENT"]


def test_future_quote_is_lookahead_before_quote_freshness(snapshot):
    snapshot["quote"]["observed_at"] = "2026-07-13T12:00:01Z"
    result = evaluate(snapshot)
    assert result["vetoes"] == ["LOOKAHEAD_DATA"]


def test_unclosed_bar_has_priority_over_unknown_signal_dependency(snapshot):
    snapshot["bars"][0]["is_closed"] = False
    snapshot["signals"][1]["bar_dependencies"] = ["absent"]
    result = evaluate(snapshot)
    assert result["vetoes"] == ["UNCLOSED_BAR"]

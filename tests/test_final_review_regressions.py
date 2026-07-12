"""Regression tests for defects found during the v2 final review."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path

import pytest

from trading_agent.backtest import Bar, TradePlan, run_backtest
from trading_agent.engine import evaluate, evaluate_contract, score_signals
from trading_agent.validation import strict_json_dumps, validate_snapshot

FIXTURE = Path(__file__).parent / "fixtures" / "base_snapshot.json"

@pytest.fixture
def snap():
    return json.loads(FIXTURE.read_text())

@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_nonfinite_input_and_json_output_fail_closed(snap, value):
    snap["portfolio"]["equity"] = value
    result = evaluate(snap)
    assert result["decision"] == "NO_TRADE"
    assert result["vetoes"] == ["INPUT_SCHEMA_INVALID"]
    assert "NaN" not in strict_json_dumps(result)
    with pytest.raises(ValueError):
        strict_json_dumps({"bad": value})


def test_lowercase_rfc3339_and_runtime_error_are_schema_valid(snap, monkeypatch):
    for key in ("decision_time", "as_of"):
        snap[key] = snap[key].replace("T", "t").replace("Z", "z")
    assert validate_snapshot(snap) == []
    assert evaluate(snap)["decision"] == "BUY"
    monkeypatch.setattr("trading_agent.engine._config", lambda name: (_ for _ in ()).throw(OSError("broken")))
    result = evaluate(snap)
    assert result["decision"] == "NO_TRADE"
    assert result["vetoes"] == ["INTERNAL_ERROR"]

@pytest.mark.parametrize("state", ["closed", "holiday", "maintenance", "rollover"])
def test_market_state_is_canonical_and_fail_closed(snap, state):
    snap["market_state"].update(session_state=state, tradable=False)
    assert evaluate_contract(snap)["veto"] == "MARKET_CLOSED"


def test_signal_registry_dependencies_warmup_direction_and_geometry(snap):
    bad = deepcopy(snap); bad["signals"][0]["warmup"]["completed"] -= 1
    assert evaluate_contract(bad)["veto"] == "INCOMPLETE_SIGNAL_WARMUP"
    bad = deepcopy(snap); bad["signals"][0]["direction"] = "SELL"
    assert evaluate_contract(bad)["veto"] == "SIGNAL_DIRECTION_MISMATCH"
    bad = deepcopy(snap); bad["signals"][1]["signal_id"] = bad["signals"][0]["signal_id"]
    assert evaluate_contract(bad)["veto"] == "DUPLICATE_SIGNAL_ID"
    bad = deepcopy(snap); bad["signals"][0]["source_feed"] = "unknown"
    assert evaluate_contract(bad)["veto"] == "UNKNOWN_SIGNAL_DEPENDENCY"
    bad = deepcopy(snap); bad["bars"][0]["high"] = bad["bars"][0]["low"] - .01
    assert evaluate_contract(bad)["veto"] == "INVALID_BAR_DATA"


def test_cluster_quote_sizing_and_calendar_point_in_time(snap):
    bad = deepcopy(snap); bad["candidate_trade"]["correlation_clusters"] = ["unknown"]
    assert evaluate_contract(bad)["veto"] == "UNKNOWN_CORRELATION_CLUSTER"
    bad = deepcopy(snap); bad["quote"]["ask"] = bad["quote"]["bid"] - .001
    assert evaluate_contract(bad)["veto"] == "INVALID_QUOTE"
    bad = deepcopy(snap); bad["quote"]["observed_at"] = "2026-07-13T11:59:00Z"
    assert evaluate_contract(bad)["veto"] == "STALE_QUOTE"
    bad = deepcopy(snap); bad["candidate_trade"]["quantity"] *= 2
    assert evaluate_contract(bad)["veto"] == "SIZING_MISMATCH"
    bad = deepcopy(snap); bad["calendar"]["events"][0]["received_at"] = "2026-07-13T12:00:01Z"
    assert evaluate_contract(bad)["veto"] == "LOOKAHEAD_DATA"


def test_signal_evidence_exclusivity_and_stop_noise_gate(snap):
    asserted = [
        {"signal_id": "higher_timeframe_alignment", "evidence_id": "same", "exclusivity_group": None},
        {"signal_id": "regime_supports_setup", "evidence_id": "same", "exclusivity_group": None},
        {"signal_id": "macro_alignment", "evidence_id": "other", "exclusivity_group": "context-model"},
        {"signal_id": "regime_supports_setup", "evidence_id": "third", "exclusivity_group": "context-model"},
    ]
    assert score_signals(asserted) == 25

    missing = deepcopy(snap)
    missing["signals"] = [s for s in missing["signals"] if s["signal_id"] != "stop_outside_noise"]
    assert evaluate_contract(missing)["veto"] == "STOP_INSIDE_NOISE"
    false = deepcopy(snap)
    next(s for s in false["signals"] if s["signal_id"] == "stop_outside_noise")["value"] = False
    assert evaluate_contract(false)["veto"] == "STOP_INSIDE_NOISE"


def test_cancelled_and_unmapped_calendar_events_do_not_black_out(snap):
    cancelled = deepcopy(snap)
    cancelled["calendar"]["events"][0].update(
        lifecycle="cancelled", cancelled_at="2026-07-13T11:59:00Z"
    )
    assert evaluate_contract(cancelled)["veto"] is None

    unmapped = deepcopy(snap)
    unmapped["calendar"]["events"][0].update(
        scheduled_at="2026-07-13T12:00:00Z", affected_instrument_ids=["USDJPY"]
    )
    assert evaluate_contract(unmapped)["veto"] is None


def test_backtest_enters_next_bar_and_models_unfilled_orders():
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    bars = [Bar(timestamp=t0+timedelta(hours=i), close_time=t0+timedelta(hours=i+1), open=100, high=101, low=99, close=100) for i in range(3)]
    with pytest.raises(ValueError, match="after signal"):
        run_backtest(bars, [TradePlan("BUY", bars[1].open_time, bars[1].open_time, 100, 90, 120)])
    result = run_backtest(bars, [TradePlan("BUY", bars[0].open_time+timedelta(minutes=59), bars[1].open_time, 90, 80, 120, order_type="limit")])
    assert result.unfilled_count == 1
    assert result.trade_count == 0

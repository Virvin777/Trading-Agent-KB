"""Presence and contract tests for Task 3 normative knowledge specifications."""
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
KNOWLEDGE = ROOT / "knowledge"

SPECS = {
    "market": KNOWLEDGE / "market_structure" / "operational_definitions.md",
    "indicators": KNOWLEDGE / "indicators" / "indicator_specification.md",
    "macro": KNOWLEDGE / "macro" / "live_macro_model.md",
    "xauusd": KNOWLEDGE / "instruments" / "xauusd_playbook.md",
    "xagusd": KNOWLEDGE / "instruments" / "xagusd_playbook.md",
    "brent": KNOWLEDGE / "instruments" / "brent_playbook.md",
    "forex": KNOWLEDGE / "instruments" / "forex_pair_playbook.md",
}


def text(name):
    return SPECS[name].read_text(encoding="utf-8")


def assert_terms(document, terms):
    folded = document.casefold()
    missing = [term for term in terms if term.casefold() not in folded]
    assert not missing, f"missing normative terms: {missing}"


@pytest.mark.parametrize("path", SPECS.values())
def test_all_task3_specs_exist_and_are_normative(path):
    document = path.read_text(encoding="utf-8")
    assert "**Status:** normative" in document
    assert "NO_TRADE" in document
    assert "rules/v2/" in document


def test_market_structure_is_numeric_and_causal():
    assert_terms(text("market"), [
        "effective_at", "left bars", "right bars", "closed-bar-only", "tick_size",
        "ATR(14)", "BOS", "CHoCH", "MSS", "liquidity sweep", "equal highs",
        "equal lows", "order block", "fair value gap", "dealing range",
        "displacement", "invalidation",
    ])


def test_indicator_defaults_are_reproducible_and_source_aware():
    assert_terms(text("indicators"), [
        "EMA", "ATR", "ADX", "RSI", "MACD", "VWAP", "volume profile", "CVD",
        "timezone", "warm-up", "source", "Wilder", "closed-bar-only",
        "unsupported", "NO_TRADE",
    ])


def test_macro_model_has_point_in_time_registry_and_pair_differential():
    assert_terms(text("macro"), [
        "provider registry", "UTC", "scheduled", "released", "revised", "surprise",
        "rate differential", "real yield", "DXY", "dynamic correlation", "hysteresis",
        "decay", "currency score", "base_score - quote_score", "NO_TRADE",
    ])


@pytest.mark.parametrize("name", ["xauusd", "xagusd", "brent", "forex"])
def test_playbooks_define_market_hours_costs_risk_and_clusters(name):
    assert_terms(text(name), [
        "session", "rollover", "DST", "holiday", "spread ratio", "drivers",
        "risk adjustment", "correlation cluster", "mandatory", "NO_TRADE",
    ])


def test_instrument_specific_contracts_are_not_generic():
    assert_terms(text("xauusd"), ["real yields", "DXY", "central-bank", "geopolitical"])
    assert_terms(text("xagusd"), ["gold/silver ratio", "industrial", "solar", "XAUUSD"])
    assert_terms(text("brent"), ["OPEC+", "inventories", "term structure", "geopolitical"])
    assert_terms(text("forex"), ["base currency", "quote currency", "rate differential", "DXY"])


@pytest.mark.parametrize(
    "legacy,link",
    [
        (KNOWLEDGE / "market_structure" / "institutional_market_concepts.md", "operational_definitions.md"),
        (KNOWLEDGE / "indicators" / "quantitative_filters_multi_factor_model.md", "indicator_specification.md"),
        (KNOWLEDGE / "macro" / "forex_macro_knowledge.md", "live_macro_model.md"),
    ],
)
def test_legacy_notes_link_to_v2_with_explicit_precedence(legacy, link):
    document = legacy.read_text(encoding="utf-8")
    assert link in document
    assert "v2 normative specification takes precedence" in document

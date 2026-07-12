# Trading-Agent-KB v2 Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Convert the static Trading-Agent-KB into a deterministic, fail-closed, testable trading-decision specification with reproducible generated artifacts, instrument playbooks, RAG provenance, and validation/backtest tooling.

**Architecture:** Canonical YAML and JSON Schema define inputs, scoring, vetoes, portfolio risk and output. A small Python reference engine validates snapshots and produces deterministic BUY/SELL/WAIT/NO_TRADE decisions. A reproducible build generates all dist/RAG/graph artifacts from curated sources; pytest provides unit, golden, causality, drift and backtest-harness tests.

**Tech Stack:** Python 3, PyYAML, jsonschema, pytest, Markdown, YAML, JSON/JSONL.

---

### Task 1: Canonical schemas and deterministic rules

**Files:**
- Create: `schemas/market_snapshot.schema.json`
- Create: `schemas/agent_output.schema.json`
- Create: `rules/v2/*.yaml`
- Create: `knowledge/core/data_contract_and_causality.md`
- Modify: `rules/agent_rule_engine.md`

**Acceptance:** Fail-closed data freshness/calendar/closed-bar vetoes; non-overlapping score bands; one `setup_quality_score`; explicit group caps; event windows; portfolio limits; net RR.

### Task 2: Reference decision engine with strict TDD

**Files:**
- Create: `trading_agent/__init__.py`
- Create: `trading_agent/engine.py`
- Create: `trading_agent/validation.py`
- Create: `tests/test_engine.py`
- Create: `tests/fixtures/*.json`

**Acceptance:** Tests are observed failing before implementation; deterministic golden BUY/SELL/WAIT/NO_TRADE; stale/missing/calendar/unclosed-bar/RR/portfolio vetoes; no score double counting beyond caps.

### Task 3: Formal market/macro/instrument specifications

**Files:**
- Create: `knowledge/market_structure/operational_definitions.md`
- Create: `knowledge/indicators/indicator_specification.md`
- Create: `knowledge/macro/live_macro_model.md`
- Create: `knowledge/instruments/{xauusd,xagusd,brent,forex_pair}_playbook.md`
- Modify: related curated knowledge files to link to normative v2 specs.

**Acceptance:** Causal pivots, closed-bar rules, numeric BOS/CHoCH/sweep/displacement definitions, fully parameterized indicators, currency differential macro model, dynamic correlations, session/rollover rules and instrument-specific drivers.

### Task 4: Build, RAG, graph, schemas and drift tests

**Files:**
- Rewrite: `scripts/build_kb.py`
- Create: `scripts/validate_kb.py`
- Create: `tests/test_build_and_schemas.py`
- Generate: `dist/*`, `rag/*`, `graph/*`, `json/*`

**Acceptance:** One deterministic build regenerates all declared artifacts with hashes/provenance; atomic writes; schema validation; atomic semantic RAG chunks; drift test; README documents actual behavior.

### Task 5: Backtest/calibration harness and final integration

**Files:**
- Create: `trading_agent/backtest.py`
- Create: `tests/test_backtest.py`
- Create: `docs/validation-and-calibration.md`
- Modify: `README.md`

**Acceptance:** Causal event ordering, spread/commission/slippage/net-RR, MFE/MAE, expectancy, profit factor, drawdown, Brier score and calibration buckets; synthetic fixtures are labeled as tests only; no performance claims without external historical data.

### Verification

Run:

```bash
python3 scripts/build_kb.py --check
python3 scripts/validate_kb.py
python3 -m pytest -q
python3 scripts/build_kb.py
python3 scripts/build_kb.py --check
git diff --check
git status --short
```

Then independent spec review and code-quality/security review, fix all blocking findings, commit and push the submodule, update the parent vault submodule pointer, commit and push the parent vault.

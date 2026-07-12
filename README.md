# Trading-Agent-KB v2

An offline, deterministic knowledge base for trading-agent research, normative rules, schemas, ontology seeds, retrieval-augmented generation (RAG), and knowledge-graph exports.

## Source of truth

The canonical curated inputs are:

- `knowledge/**/*.md` — maintained domain knowledge;
- `rules/v2/*.yaml` — normative v2 decision, causality, calendar, scoring, and risk rules;
- `schemas/*.json` — Draft 2020-12 data contracts;
- `ontology/*.yaml` — curated ontology seeds used by applicable JSON exports.

`source_parts/Knowledge_Base_Part_01.md` through `Knowledge_Base_Part_09.md` are a historical import archive. They are **not normative** and are never read by the v2 generator. The same-named `Knowledge_Base_Part_*.md` files at the repository root are deprecated compatibility copies; do not edit or use them as generator inputs. New knowledge belongs in `knowledge/`, not in additional numbered parts.

## Generated artifacts

Run `scripts/build_kb.py` to produce all derived files:

- `dist/knowledge_base.md` — curated knowledge in stable path order with source markers;
- `dist/rules.yaml` and `json/rules.json` — deterministic bundles of `rules/v2` documents and source hashes;
- `dist/rag_chunks.md` and `rag/chunks/chunks.md` — identical heading-delimited semantic chunks;
- `rag/metadata/chunks.jsonl` — stable chunk identities, curated source paths, sections, exact line ranges, version, and content hashes;
- `graph/nodes.json`, `graph/edges.json`, `graph/graph.json`, `graph/trading_knowledge_graph.md`, and `dist/graph.json` — heading hierarchy and unambiguous wikilink relationships;
- `json/ontology_entities.json` — ontology entity export;
- `json/patterns.json` and `dist/patterns.json` — pattern entities selected from the ontology seed without invented records;
- `dist/manifest.json` — SHA-256 and byte-size identities for every canonical input and generated artifact.

Generated files must not be edited manually. They contain no wall-clock timestamp, so identical canonical inputs produce byte-identical outputs. Writes use a temporary file and atomic replacement; already-current files are left untouched.

## Offline workflow

```sh
# Edit only canonical inputs, then rebuild.
python3 scripts/build_kb.py

# CI/read-only drift check: computes expected bytes but performs no writes.
python3 scripts/build_kb.py --check

# Validate JSON, JSONL, YAML, schemas/fixtures, IDs, priorities, score bands,
# RAG hashes and lineage, graph endpoints, and manifest/generator drift.
python3 scripts/validate_kb.py

# Run the complete behavioral and artifact test suite.
python3 -m pytest -q
```

Both checking commands run without network access. `--check` exits nonzero if any declared artifact is absent or differs from canonical generation. The validator also exits nonzero for malformed structured data, schema or fixture failures, duplicate IDs within a collection, invalid rule ordering/bands, broken RAG provenance, graph endpoints, or manifest drift.

## Offline backtest and calibration harness

`trading_agent.backtest` provides a deterministic harness for validating explicit
trade plans on ordered closed OHLC bars. It fails closed on duplicate/out-of-order
bars, unclosed bars, noncausal entries, and invalid BUY/SELL geometry. Execution
models adverse gaps, spread, commission, slippage, partial exits, timeout/end-of-data
exits, and explicit same-bar ambiguity. The primary default is conservative
`stop_first`; `target_first` is marked sensitivity-only. Outputs include net R,
MAE/MFE, equity, expectancy, win rate, profit factor, maximum drawdown, and trade
count. Calibration helpers provide Brier score, counted reliability buckets, and
chronological expanding walk-forward splits.

This is not a trading strategy and makes no performance claim. Test fixtures are
synthetic tests only. Historical validation must meet the external-data acceptance,
causality, instrument/timeframe/regime reporting, and portfolio-correlation
requirements in [Validation and calibration](docs/validation-and-calibration.md).

## Repository structure

- `knowledge/` — canonical curated trading knowledge by domain;
- `rules/v2/` — canonical normative v2 rules (`rules/` also contains deprecated v1 material);
- `schemas/` — canonical input/output contracts;
- `ontology/` — canonical ontology seeds;
- `scripts/` — deterministic build and offline validation entry points;
- `rag/`, `graph/`, `json/`, `dist/` — generated agent-consumption artifacts;
- `source_parts/` — non-normative historical archive;
- `tests/` — contracts, behavioral tests, fixtures, and generation checks.

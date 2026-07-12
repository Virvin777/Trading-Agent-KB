# Agent Rule Engine v2 — Normative Decision Specification

**Status:** normative v2. The executable contracts are `schemas/market_snapshot.schema.json`, `schemas/agent_output.schema.json`, and `rules/v2/*.yaml`. This document explains them. If v1 source prose or top-level legacy YAML conflicts, v2 wins.

## 1. Deterministic evaluation order

Evaluate exactly once in this order:

1. input schema
2. data quality and mandatory-feed freshness
3. calendar lifecycle/window
4. as-of and closed-bar causality
5. safety/loss/market gates
6. prospective portfolio and correlated exposure
7. net reward:risk after costs
8. capped setup quality score
9. decision/output validation

Veto priorities are unique in `rules/v2/decision_policy.yaml`. **Stop after the first veto.** Emit `NO_TRADE` with that veto ID. Do not continue to score, size, infer direction, or emit entry/stop/target fields. Errors and unknown states fail closed.

## 2. Data and causality gates

The snapshot MUST validate against its schema. Prices and calendar are mandatory. Every source MUST provide provider, observed/received timestamps, TTL, mandatory flag, and status. Missing, stale, partial, error, future-dated, or excessive-clock-skew input vetoes. Freshness uses the source TTL and the inclusive rule `0 <= decision_time - observed_at <= ttl_seconds`.

Calendar status MUST be current. Inclusive affected-asset blackout windows are Tier 1: 30/30 minutes pre/post, Tier 2: 15/15, Tier 3: 5/5. Lifecycle is `scheduled → active → released → revised` or `cancelled`; active events veto and revisions restart the post-window. Unknown lifecycle/tier fails closed.

`as_of <= decision_time`. A consumed bar MUST be closed and have `close_time <= as_of`. All observations, event releases/revisions, indicators, patterns, pivots and structure signals MUST have been available by `as_of`. Any lookahead or unclosed-bar dependency vetoes.

Detailed semantics: `knowledge/core/data_contract_and_causality.md`.

## 3. Safety and portfolio gates

Default limits are defined in `rules/v2/risk.yaml`:

- per-trade risk: at most 1.0% equity;
- projected portfolio open risk: at most 3.0%;
- projected correlated-cluster risk: at most 1.5%;
- maximum open positions: 5;
- daily loss at 2.0% or weekly loss at 5.0%: veto.

All exposure checks are prospective: include the candidate before comparing. Correlated exposure is absolute stop risk in the candidate's configured cluster; unknown classification vetoes.

Use net RR only:

`(gross_reward - total_costs) / (gross_risk + total_costs)`

where total costs include spread, commission and slippage on a one-unit round-trip basis. Missing costs, invalid denominator, or net RR below 2.0 vetoes.

## 4. Sole score and bands

The only aggregate score is `setup_quality_score`. Each boolean signal ID contributes at most once. Compute each group raw sum, clamp it to the explicit group cap, then sum capped groups:

| Group | Cap |
|---|---:|
| context | 25 |
| structure | 25 |
| liquidity | 20 |
| confirmation | 20 |
| execution quality | 10 |

Unknown signals receive zero points. Do not reuse v1 `score`, `total_score`, directional setup scores, probability increments, confidence, or trend-strength values as extra score channels.

Bands are non-overlapping: `[0,60)` reject/`NO_TRADE`; `[60,70)` watch/`WAIT`; `[70,80)` medium; `[80,90)` high; `[90,100]` elite. A trade band permits BUY/SELL only after every earlier gate passes and direction is unambiguous. Otherwise return `WAIT`.

## 5. Output

Output MUST validate against `agent_output.schema.json` and contain snapshot ID, decision time, decision, sole score, band, passed/failed rules, vetoes, warnings, and explanation. BUY/SELL requires risk, entry, stop, targets, all cost components, gross RR and net RR, with no veto. `WAIT` and `NO_TRADE` forbid executable order fields; `NO_TRADE` requires at least one veto and reject band.

## 6. v1 migration notes

Useful v1 concepts—capital protection, HTF context, confirmation, structure/liquidity, explainability, loss limits and minimum RR—are retained but made deterministic. Important replacements:

- multiple uncapped/overlapping scores → one group-capped score;
- overlapping `total_score >=` clauses → disjoint intervals;
- Tier-1-only 15-minute check → tier-specific lifecycle windows;
- gross RR → net RR after spread, commission and slippage;
- `skip_or_reduce_size` / `reduce_confidence_or_skip` → explicit deterministic action;
- no input freshness/as-of contract → mandatory fail-closed snapshot contract;
- v1 output shape → strict conditional v2 output schema.

Original source material and `rules/*.yaml` outside `rules/v2/` are preserved as historical guidance and MUST NOT be executed as v2 rules. Machine-readable details are in `rules/v2/migration_v1.yaml`.

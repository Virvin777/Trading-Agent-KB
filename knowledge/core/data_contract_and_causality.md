# Data Contract and Point-in-Time Causality (v2)

**Status:** normative. Keywords **MUST**, **MUST NOT**, **SHALL**, and **SHALL NOT** are requirements. The machine-readable authority is `schemas/*.schema.json` plus `rules/v2/*.yaml`; conflicts with v1 material are resolved in favor of v2.

## Canonical boundary

A decision consumes one immutable `market_snapshot.schema.json` object and emits one `agent_output.schema.json` object. Times are RFC 3339 UTC instants. `snapshot_id` binds output to input. Unknown fields and missing required fields are invalid; an implementation MUST NOT invent defaults to make an invalid snapshot tradable.

Every source records the feed, provider, observation/receipt timestamps, TTL, mandatory flag, and explicit status. Freshness is evaluated at `decision_time`:

`age_seconds = decision_time - observed_at`

A source is current exactly when `0 <= age_seconds <= ttl_seconds` and status is `ok`. Prices and calendar are mandatory. A missing, stale, partial, errored, future-dated mandatory feed, incomplete snapshot, contradictory quality flags, or clock skew above the supplied maximum MUST immediately produce `NO_TRADE`.

JSON Schema validates shape, not ordering between timestamps. The reference engine MUST enforce all cross-field temporal comparisons in `rules/v2/data_quality.yaml` and `causality.yaml`.

## As-of and closed-bar rule

`as_of` is the latest instant whose information may affect the decision and MUST be no later than `decision_time`. Every consumed observation must have been available at or before `as_of`. A feature, pattern, pivot, indicator, structure break, or score signal MUST use bars with both `is_closed == true` and `close_time <= as_of`. Intrabar values may be carried for display but MUST NOT influence a decision. An unclosed consumed bar, future release/revision, missing timestamp, incomplete indicator warm-up, or any lookahead evidence is a fail-closed veto.

Historical simulation MUST present data in original availability order, including release and revision times. Later revisions MUST NOT overwrite the value visible to an earlier decision.

## Calendar lifecycle

Events move through `scheduled`, `active`, `released`, `revised`, or `cancelled`. Tier windows in `rules/v2/calendar.yaml` are inclusive and apply only to affected assets:

| Tier | Before | After |
|---|---:|---:|
| 1 | 30 min | 30 min |
| 2 | 15 min | 15 min |
| 3 | 5 min | 5 min |

`active` always vetoes. A release uses `released_at` (falling back to scheduled time); a revision restarts the post-window from `revised_at`. Cancelled events do not create a window. Missing/stale/partial calendar data, unknown tier/lifecycle, or a missing required lifecycle timestamp vetoes rather than assuming safety.

## Deterministic execution

Rules execute in the unique priority order in `decision_policy.yaml`. At the first veto the engine MUST stop: it MUST NOT score, size, select direction, or emit executable order fields. `NO_TRADE` identifies the first veto. If every gate passes, each recognized signal contributes once to its named group, each group is clamped to its cap, and the capped groups form the sole `setup_quality_score` (0–100). The score maps to exactly one non-overlapping band.

Risk is prospective. Candidate risk is added to open portfolio and correlation-cluster exposure before comparison. Unknown correlation classification vetoes. Net RR—not gross RR—is the gate:

`net_rr = (gross_reward - spread - commission - slippage) / (gross_risk + spread + commission + slippage)`

Missing costs, a non-positive denominator, or `net_rr < 2.0` vetoes.

## Audit requirements

Outputs retain passed/failed rule IDs, veto ID(s), score, band, costs, gross/net RR when executable, warnings, explanation, decision time, and snapshot ID. `WAIT` and `NO_TRADE` cannot contain executable order fields. The same canonical snapshot and rule version MUST produce byte-equivalent semantic output.

## v1 migration

The original source parts and top-level `rules/*.yaml` remain useful background but are non-normative. In particular:

- v1's several score names become one capped `setup_quality_score`; do not add old scores together.
- Overlapping `>=` quality clauses become half-open bands.
- The gross `RR >= 2` check becomes net RR after all modeled costs.
- The single Tier-1 window becomes lifecycle-aware tier pre/post windows.
- Ambiguous actions such as “skip or reduce size” become explicit `WAIT` or fail-closed `NO_TRADE`.
- Legacy output is transformed to the v2 schema; missing data is not defaulted.

See `rules/v2/migration_v1.yaml` for the machine-readable migration note.

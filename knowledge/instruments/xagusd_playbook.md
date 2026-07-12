# XAGUSD Operational Playbook (v2)

**Status:** normative for XAGUSD-specific context, subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`, and all v2 normative knowledge specs. No provider or performance is implied. **Mandatory unavailable => NO_TRADE**; no live feed may be invented.

## 1. Instrument and mandatory inputs

XAGUSD is USD per troy ounce for one explicitly identified spot/CFD or futures-derived product. Registry fields MUST include symbol, venue, tick size, multiplier, contract/roll logic, quote basis, volume kind, timezone, and holiday calendar. Mandatory feeds: executable bid/ask, canonical bars, event calendar, schedule/holiday state, portfolio and complete costs. XAUUSD, industrial, solar, inventory, or CVD data become mandatory only when used; unsupported optional data contributes nothing.

## 2. Sessions, rollover, DST, holidays, and spread

Use venue hours, never assumed 24/7. UTC storage and IANA `Europe/London` / `America/New_York` session labels handle **DST**. London/New York liquidity and overlap are preferred context. The venue-defined **rollover** and swap/maintenance cutoff control execution: block 5 minutes before/after, then require two valid quotes. Closed market or unknown schedule => `NO_TRADE`. On published **holiday**/early close, risk adjustment is 50% in the final 2 hours; do not extrapolate normal liquidity.

**Spread ratio** `SR=spread / median(prior 60 valid same-session M1 spreads)`, minimum 45. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `(1.5,2.0]` halves risk. Silver gaps and slippage MUST be in net RR.

## 3. Specific drivers

XAGUSD combines precious-metal and industrial beta. Drivers: US real yields, DXY/USD score, XAUUSD, **gold/silver ratio** (`XAUUSD/XAGUSD` from synchronized closed observations), global manufacturing/China activity, mine supply/inventories, electronics and **solar** demand, and risk regime. Falling real yields/weak USD can support silver; improving industrial demand may support it, while risk-off can conflict with safe-haven narratives. Signs MUST be measured using the macro model's dynamic correlation, never hard-coded from folklore.

The gold/silver ratio needs synchronized source-compatible closes and full warm-up; its rise/fall is relative performance, not standalone direction. XAUUSD confirmation is optional unless asserted. Calendar release/revision lifecycle follows `rules/v2/calendar.yaml`.

## 4. Setup and risk adjustments

All pivots/features are causal and closed-bar-only. Stop lies beyond structural invalidation plus `max(2*tick_size,0.10*ATR14)`. Base risk is set only by `rules/v2/risk.yaml`, then cumulative multipliers capped at 1.0: elevated spread `0.5`; holiday/early close `0.5`; `ATR14 > 1.5*20-day same-time median` `0.5`; material conflict between precious and industrial registered driver scores `0.5`. Missing a driver declared mandatory is `NO_TRADE`, not a reduction. All costs and v2 net RR remain gates.

## 5. Portfolio correlation cluster

Assign every candidate to `precious-metals`, `silver-industrial-beta`, and directional `usd-direction`. XAUUSD shares precious-metals; copper/industrial commodities may share industrial-beta only through configured classification. Risk is prospectively summed under `rules/v2/risk.yaml`; XAUUSD and XAGUSD are not independent risk slots. Unknown **correlation cluster** mapping => `NO_TRADE`; dynamic correlation adjusts classification review, not instant leverage.

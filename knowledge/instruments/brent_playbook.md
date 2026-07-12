# Brent Operational Playbook (v2)

**Status:** normative for the configured Brent product and subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`. No provider or performance claim is made. Required schedule, curve, inventory, or news feed that is not configured is **mandatory unavailable => NO_TRADE** when used; never invent it.

## 1. Instrument and contract identity

“Brent” MUST resolve to an executable symbol and venue: dated futures, rolling CFD, or other product. Registry fields include currency, tick value, multiplier, expiry, first/last trade dates, settlement, timezone, holiday calendar, price adjustment and deterministic **rollover** rule. Continuous and front-month prices cannot be mixed. Roll gaps are not market returns; structure/ATR warm-up restarts on an unadjusted contract switch, while adjusted series MUST identify adjustment vintage.

Mandatory inputs: executable bid/ask, canonical bars, current calendar, venue/contract schedule and holiday state, portfolio, costs, and contract metadata. Curve/inventory/OPEC+/geopolitical feeds are mandatory if they drive a setup.

## 2. Sessions, rollover, DST, holidays, and spreads

Use the venue's versioned hours in its IANA timezone and convert to UTC. **DST** and **holiday**/early-close changes come only from that calendar. No trading during closure, settlement/maintenance block, or unknown schedule. Block new trades 10 minutes either side of configured daily settlement and 30 minutes around contract rollover; resume after two valid quotes and stable contract identity. Final two hours of a holiday early close use 50% risk adjustment.

**Spread ratio** `SR=current spread / median(prior 60 valid same-session M1 spreads)`, minimum 45. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `(1.5,2.0]` halves risk. Contract transition costs, commission and slippage enter v2 net RR.

## 3. Specific drivers and event handling

Drivers: **OPEC+** decisions/compliance and spare capacity, physical disruptions and geopolitical shipping risk, registered official petroleum **inventories**, refinery utilization/margins, global demand/PMIs, USD, weather, freight, and Brent **term structure**. Term structure defaults to synchronized `front - second` spread: positive backwardation and negative contango; exact contracts and days-to-expiry are stored. Never infer inventory/OPEC/headline results before timestamped release.

Inventory actual/consensus/revision uses `live_macro_model.md`; lifecycle and blackout use `rules/v2/calendar.yaml`. OPEC+ or geopolitical headlines require a registered timestamped feed and uncertain/active events cause `NO_TRADE` through the calendar policy. Curve direction is context only, especially near expiry.

## 4. Setup and risk adjustments

Require causal closed-bar structure. Stops sit beyond structural invalidation plus `max(2*tick_size,0.10*ATR14)`. Base risk comes from `rules/v2/risk.yaml`; cumulative risk adjustment multipliers, capped at 1.0: settlement/holiday liquidity `0.5`, elevated spread `0.5`, high volatility (`ATR14 >1.5*20-day same-time median`) `0.5`, within 2 trading days of planned contract roll `0.5`, and registered supply shock/uncertain OPEC event `0.5` after its blackout ends. During active/blackout event action is `NO_TRADE`, not sizing down.

## 5. Portfolio correlation cluster

Every position belongs to `energy`, `oil-direction`, and directional `usd-direction`; CAD/NOK and energy equities MAY share oil-beta only when configured. Multiple Brent/WTI/product positions are summed prospectively, not treated as diversified. The portfolio **correlation cluster** limit in `rules/v2/risk.yaml` prevails. Unknown cluster or contract exposure => `NO_TRADE`.

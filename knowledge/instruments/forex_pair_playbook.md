# Forex Pair Operational Playbook (v2)

**Status:** normative for supported deliverable/spot/CFD FX pairs, subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`, and the v2 macro/technical specifications. It registers no provider and claims no performance. Any required live feed not configured is **mandatory unavailable => NO_TRADE**; providers and values MUST NOT be invented.

## 1. Pair identity and mandatory data

Parse exactly six-letter `BASEQUOTE`: price is units of **quote currency** per one **base currency**. Direction is macro `base_score - quote_score`; BUY owns base/sells quote, SELL does inverse. Registry MUST identify executable symbol, provider/venue, tick/pip size, lot/contract value, settlement and swap convention, quote timezone, holiday calendars for both currencies, and deliverable versus CFD basis.

Mandatory: executable bid/ask, canonical bars, current calendar covering both currencies, trading/holiday schedule, portfolio, and all costs. Macro-aligned setups additionally require each currency's configured policy/2y and release feeds. Missing either leg is not neutral: `NO_TRADE`.

## 2. Sessions, rollover, DST, holidays, and costs

Store UTC; derive Sydney/Tokyo/London/New York **session** labels from configured IANA calendars. London/New York **DST** transition weeks shift overlap in UTC; fixed offsets are forbidden. Favor pair-relevant liquid sessions (JPY Asia; EUR/GBP London; USD New York/overlap; AUD/NZD Asia), but session is not a trigger.

Use provider **rollover** and swap cutoff. No new order 5 minutes before through 10 minutes after; resume only after two valid quotes. Triple-swap day and rate are provider contract fields and modeled as cost when holding through cutoff. Market closure, single-currency **holiday**, unknown DST/schedule, or absent swap cost for a planned overnight hold => `NO_TRADE`. On one-leg holiday/early close, risk adjustment `0.5` outside the primary overlap.

**Spread ratio** `SR=current spread / median(prior 60 valid same-pair same-session M1 spreads)`, minimum 45. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `(1.5,2.0]` halves risk. Spread, commission, slippage and applicable swap enter net RR.

## 3. Pair macro and specific drivers

First score currencies via `live_macro_model.md`, then compute the **rate differential**, yield/real-yield differential, and `pair_differential = base_score - quote_score`. DXY is a USD context only and cannot be double-counted. Drivers by currency: USD—Fed, US yields, inflation/labor/growth, DXY; EUR—ECB, euro inflation/growth and sovereign spreads; GBP—BoE, wages/inflation/growth; JPY—BoJ/JGB, intervention and risk; CHF—SNB/defensive risk; CAD—BoC/oil/US demand; AUD—RBA/China/industrial commodities/risk; NZD—RBNZ/dairy/risk. Dynamic correlation is required before commodity/risk beta scores.

Tier events affecting either leg follow `rules/v2/calendar.yaml`. Conflicting pair differential is neutral; no release prediction. Crosses inherit both legs' events, never only USD calendar events.

## 4. Setup and risk adjustment

Require causal closed-bar structure and stop beyond invalidation by `max(2*tick_size,0.10*ATR14)`. Base risk comes only from `rules/v2/risk.yaml`; cumulative multipliers capped at 1.0: one-leg holiday `0.5`, elevated spread `0.5`, high volatility (`ATR14 >1.5*20-day same-time median`) `0.5`, macro differential neutral/technical-only `0.5` when macro is optional. If macro is declared mandatory and unavailable, action is `NO_TRADE`. Net RR after all costs remains mandatory.

## 5. Portfolio correlation cluster

Candidates carry directional exposures for both legs, e.g. long EURUSD => `eur-long` and `usd-short`, plus `fx-major`/`fx-cross` and configured commodity/risk clusters. EURUSD and GBPUSD longs therefore share USD-short; USDJPY long and EURUSD short may share USD-long. Sum absolute prospective stop risk by every shared **correlation cluster** under `rules/v2/risk.yaml`; do not net exposures unless a future normative hedge model explicitly permits it. Unknown pair mapping => `NO_TRADE`.

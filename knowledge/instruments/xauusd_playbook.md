# XAUUSD Operational Playbook (v2)

**Status:** normative for XAUUSD-specific context, subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`, plus the v2 market, indicator, and macro specifications. It defines no provider or performance. Every mandatory feed must be registry-configured; **mandatory unavailable => NO_TRADE**.

## 1. Instrument and mandatory inputs

XAUUSD is USD per troy ounce of the configured spot/CFD/futures-derived product. Symbol, contract/roll method, tick size, quote currency, trading calendar, venue timezone, and price/volume kind MUST be explicit; products are not interchangeable. Mandatory: executable bid/ask, canonical OHLC bars, current event calendar, instrument schedule/holiday state, portfolio/cost inputs, and any macro driver asserted by the setup. Real volume/CVD is optional and unavailable unless registered.

## 2. Sessions, rollover, DST, and holidays

The provider's versioned schedule is authority. Analytics use UTC, while London and New York labels derive from IANA `Europe/London` and `America/New_York` calendars, automatically respecting **DST**; fixed UTC “kill zones” are forbidden. Preferred liquidity context is London, New York, and their actual overlap, but session alone cannot authorize a trade.

The daily **rollover**/maintenance interval and swap cutoff come from the executable venue schedule. No new order from 5 minutes before through 5 minutes after the configured rollover, and not until two consecutive valid quotes pass spread controls. On full closure, `NO_TRADE`; on an early-close or **holiday**, use the published schedule and apply a 50% risk adjustment during the final 2 open hours. Unknown schedule/holiday/DST mapping is mandatory unavailable and `NO_TRADE`.

Define **spread ratio** `SR=(current_ask-current_bid) / median(spread of prior 60 valid same-session one-minute observations)`. Require 45 observations. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `1.5<SR<=2.0` => 50% base risk; otherwise no spread adjustment. Always include spread, commission, slippage in v2 net RR.

## 3. Specific drivers and directional interpretation

Primary drivers are US 2y/policy expectations, US 10y **real yields**, DXY/USD score, inflation/labor releases, central-bank demand/context, geopolitical and financial-risk regime, and physical/ETF positioning only when point-in-time registered. Falling real yields or weaker DXY often support gold; rising values often oppose it, but sign is accepted only from the live macro model and valid dynamic correlation. **Central-bank** flow is slow context, not an intraday trigger. A geopolitical headline is never inferred; use a timestamped registered event/news feed or treat it unavailable.

A directional macro assertion requires fresh US real-yield and USD/DXY inputs if configured mandatory. Conflicting macro is neutral, not overridden. Tier events follow `rules/v2/calendar.yaml`; do not predict releases.

## 4. Setup and risk adjustments

Use causal structure from `operational_definitions.md`; closed-bar confirmation is mandatory. Candidate stop MUST be outside invalidation by at least `max(2*tick_size,0.10*ATR14)` and net RR >= v2 minimum after costs. Base risk comes only from `rules/v2/risk.yaml`; multipliers are cumulative and capped at 1.0: holiday/early-close `0.5`, elevated spread `0.5`, high-volatility (`ATR14 > 1.5*20-day same-time median`) `0.5`, geopolitical registered active shock `0.5`. A multiplier reduces, never increases, risk; if projected portfolio gates fail, `NO_TRADE`.

## 5. Portfolio correlation cluster

Every candidate belongs to `precious-metals`, `usd-direction` (USD-long for short gold; USD-short for long gold), and `real-yield-duration`. XAGUSD positions share precious-metals; USD pairs and rate-sensitive assets may share other clusters when configured. Cluster exposure is prospective under `rules/v2/risk.yaml`; unknown classification => `NO_TRADE`. Correlation notes describe risk aggregation, not guaranteed direction.

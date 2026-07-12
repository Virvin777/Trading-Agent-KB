# Indicator Specification (v2)

**Status:** normative. This specification is subordinate to `schemas/market_snapshot.schema.json` and `rules/v2/causality.yaml`, `data_quality.yaml`, and `scoring.yaml`. Unsupported or unavailable mandatory data, incomplete warm-up, stale provenance, or indeterminate session boundaries MUST yield `NO_TRADE`; implementations MUST NOT invent a provider, proxy, volume, or result.

## 1. Universal calculation contract

Indicators are calculated per `(instrument, source, timeframe, price basis, parameters, algorithm_version)` on canonical bars sorted by `(close_time, bar_id)`. The **closed-bar-only** rule applies: every dependency MUST be closed with `close_time <= as_of`. `observed_at` is the latest dependency close. Values are computed in IEEE-754 double precision without intermediate rounding; display rounding cannot affect decisions.

Bar/session **timezone** is UTC. Exchange-local sessions MAY be used only from a versioned venue calendar with IANA timezone and DST/holiday mapping recorded in provenance. No local-machine timezone is permitted. The configured market-data **source** is authoritative; feeds cannot be silently mixed. Price defaults to close; typical price is `(high+low+close)/3` where specified.

Warm-up below is the minimum eligibility, not permission to backfill pre-availability history. Seeded recursive indicators need contiguous valid bars. A gap, source switch, contract roll, adjusted/unadjusted switch, or session reset restarts the relevant warm-up unless a documented continuous series is supplied.

## 2. Default parameter registry

| Indicator | Normative formula/defaults | Minimum warm-up | Reset / caveat |
|---|---|---:|---|
| EMA | `EMA_t=alpha*x_t+(1-alpha)*EMA_(t-1)`, `alpha=2/(n+1)`; close; n=20,50,200; seed SMA(n) | n bars | Continuous by timeframe; no lookahead seed |
| ATR | True range `max(H-L, abs(H-prevC), abs(L-prevC))`; Wilder RMA, n=14; seed mean first 14 TR | 15 bars (prior close + 14 TR) | Price units; gaps included |
| ADX | Wilder +DM/-DM and TR, n=14; `DX=100*abs(+DI--DI)/(+DI+-DI)`, ADX seeded from first 14 DX | 28 bars after first comparison (29 prices) | denominator zero => unavailable, not zero trend |
| RSI | Wilder average gain/loss, close, n=14; seed first 14 changes | 15 prices | avg loss=0 and gain>0 =>100; both zero =>50 |
| MACD | close EMA fast=12, slow=26; line=fast-slow; signal EMA=9; histogram=line-signal | 34 bars minimum; 26 to seed line + 8 signal updates | Both EMAs use SMA seeds; document library differences |
| VWAP | session cumulative `sum(typical_price*volume)/sum(volume)` | first eligible session bar; denominator >0 | Reset each configured trading session |
| Volume | raw source volume; SMA=20; relative volume=`volume/SMA20(previous completed bars)` | 21 bars | Tick volume is not centralized traded volume |
| Volume profile | fixed session; typical-price assigned to tick-size bins; POC=max bin; 70% value area expanded from POC by next-largest adjacent bin, lower bin wins ties | complete session for final profile | Intraday profile is explicitly developing; requires trade/volume allocation |
| CVD | `CVD_t=CVD_(t-1)+buy_volume-sell_volume`; aggressor side from venue flags | first event/session; reset at session start | Quote/tick direction proxy is not default CVD |

## 3. EMA, volatility, trend, and momentum semantics

EMA alignment uses the same closed bar and source: bullish only when `close > EMA20 > EMA50 > EMA200`; bearish is strict inverse; equality is neutral. EMA slope is `EMA_t-EMA_(t-1)`. ATR expansion means `ATR14 > 1.10 * median(ATR14 over prior 20 closed bars)`; compression means `<0.90*median`; otherwise normal. These labels require 35 price bars beyond ATR seeding.

ADX regime defaults: `<20` non-trending, `[20,25)` developing, `[25,40]` established, `>40` strong; ADX gives strength, not direction, which comes from +DI/-DI. RSI thresholds are 70/30 and centerline 50 but cannot independently create an entry. MACD confirmation requires line/histogram sign aligned with direction on the closed bar; crossover means current relation differs from prior closed bar. Divergence is unsupported unless a separate causal pivot algorithm and parameters are declared.

## 4. VWAP and volume family

VWAP requires the executable instrument's venue/session calendar and genuine nonnegative volume. For decentralized spot FX/CFD feeds, volume is often provider tick volume; label `volume_kind=tick`, do not call it consolidated volume, and never combine providers. If volume is absent, VWAP, volume, volume profile, and CVD are unavailable; if any is mandatory, `NO_TRADE`.

A developing volume profile at `as_of` may be used only if labeled `developing=true`; it must not use the eventual session close. If only OHLCV bars exist, assigning all volume to typical-price bins is an approximation and provenance MUST say so; trade-level distribution claims are forbidden.

CVD requires signed executed volume from an explicitly registered feed. Lee-Ready, bid/ask, or tick-rule classification is allowed only as a separately named algorithm with quote timestamps, tie rule, and accuracy caveat; it MUST NOT masquerade as true aggressor CVD. OTC spot FX has no universal CVD.

## 5. Provenance and availability

Each signal records source feed/provider registry key, symbol/contract, timeframe, UTC session ID, parameters, formula/version, warm-up count, `observed_at`, and exact `bar_dependencies`. Corporate/contract adjustments and roll logic must be versioned. Provider names in examples are forbidden unless actually configured; this document registers no live providers.

An unsupported live feed has status `missing`/`error`, never fabricated `ok`. Under `rules/v2/data_quality.yaml`, any **mandatory unavailable => NO_TRADE**. Optional unavailable indicators contribute no points and no negative or synthetic value. Indicators only confirm context and remain subject to group caps in `rules/v2/scoring.yaml`; this specification makes no performance claim.

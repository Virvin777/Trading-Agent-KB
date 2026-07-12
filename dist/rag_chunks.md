# Trading-Agent-KB v2 semantic chunks

Generated; do not edit.

<!-- chunk: knowledge-core-data_contract_and_causality--l1--729ef679a35f -->
<!-- source: knowledge/core/data_contract_and_causality.md#L1-L4 -->
# Data Contract and Point-in-Time Causality (v2)

**Status:** normative. Keywords **MUST**, **MUST NOT**, **SHALL**, and **SHALL NOT** are requirements. The machine-readable authority is `schemas/*.schema.json` plus `rules/v2/*.yaml`; conflicts with v1 material are resolved in favor of v2.

---

<!-- chunk: knowledge-core-data_contract_and_causality--l17--f37701f0764c -->
<!-- source: knowledge/core/data_contract_and_causality.md#L17-L22 -->
## As-of and closed-bar rule

`as_of` is the latest instant whose information may affect the decision and MUST be no later than `decision_time`. Every consumed observation must have been available at or before `as_of`. A feature, pattern, pivot, indicator, structure break, or score signal MUST use bars with both `is_closed == true` and `close_time <= as_of`. Intrabar values may be carried for display but MUST NOT influence a decision. An unclosed consumed bar, future release/revision, missing timestamp, incomplete indicator warm-up, or any lookahead evidence is a fail-closed veto.

Historical simulation MUST present data in original availability order, including release and revision times. Later revisions MUST NOT overwrite the value visible to an earlier decision.

---

<!-- chunk: knowledge-core-data_contract_and_causality--l23--35aa7ed6a28f -->
<!-- source: knowledge/core/data_contract_and_causality.md#L23-L34 -->
## Calendar lifecycle

Events move through `scheduled`, `active`, `released`, `revised`, or `cancelled`. Tier windows in `rules/v2/calendar.yaml` are inclusive and apply only to affected assets:

| Tier | Before | After |
|---|---:|---:|
| 1 | 30 min | 30 min |
| 2 | 15 min | 15 min |
| 3 | 5 min | 5 min |

`active` always vetoes. A release uses `released_at` (falling back to scheduled time); a revision restarts the post-window from `revised_at`. Cancelled events do not create a window. Missing/stale/partial calendar data, unknown tier/lifecycle, or a missing required lifecycle timestamp vetoes rather than assuming safety.

---

<!-- chunk: knowledge-core-data_contract_and_causality--l35--ff8ce4105682 -->
<!-- source: knowledge/core/data_contract_and_causality.md#L35-L44 -->
## Deterministic execution

Rules execute in the unique priority order in `decision_policy.yaml`. At the first veto the engine MUST stop: it MUST NOT score, size, select direction, or emit executable order fields. `NO_TRADE` identifies the first veto. If every gate passes, each recognized signal contributes once to its named group, each group is clamped to its cap, and the capped groups form the sole `setup_quality_score` (0–100). The score maps to exactly one non-overlapping band.

Risk is prospective. Candidate risk is added to open portfolio and correlation-cluster exposure before comparison. Unknown correlation classification vetoes. Net RR—not gross RR—is the gate:

`net_rr = (gross_reward - spread - commission - slippage) / (gross_risk + spread + commission + slippage)`

Missing costs, a non-positive denominator, or `net_rr < 2.0` vetoes.

---

<!-- chunk: knowledge-core-data_contract_and_causality--l45--30ca68b61d61 -->
<!-- source: knowledge/core/data_contract_and_causality.md#L45-L48 -->
## Audit requirements

Outputs retain passed/failed rule IDs, veto ID(s), score, band, costs, gross/net RR when executable, warnings, explanation, decision time, and snapshot ID. `WAIT` and `NO_TRADE` cannot contain executable order fields. The same canonical snapshot and rule version MUST produce byte-equivalent semantic output.

---

<!-- chunk: knowledge-core-data_contract_and_causality--l49--210267bf9d64 -->
<!-- source: knowledge/core/data_contract_and_causality.md#L49-L60 -->
## v1 migration

The original source parts and top-level `rules/*.yaml` remain useful background but are non-normative. In particular:

- v1's several score names become one capped `setup_quality_score`; do not add old scores together.
- Overlapping `>=` quality clauses become half-open bands.
- The gross `RR >= 2` check becomes net RR after all modeled costs.
- The single Tier-1 window becomes lifecycle-aware tier pre/post windows.
- Ambiguous actions such as “skip or reduce size” become explicit `WAIT` or fail-closed `NO_TRADE`.
- Legacy output is transformed to the v2 schema; missing data is not defaulted.

See `rules/v2/migration_v1.yaml` for the machine-readable migration note.

---

<!-- chunk: knowledge-core-data_contract_and_causality--l5--44794cee3e79 -->
<!-- source: knowledge/core/data_contract_and_causality.md#L5-L16 -->
## Canonical boundary

A decision consumes one immutable `market_snapshot.schema.json` object and emits one `agent_output.schema.json` object. Times are RFC 3339 UTC instants. `snapshot_id` binds output to input. Unknown fields and missing required fields are invalid; an implementation MUST NOT invent defaults to make an invalid snapshot tradable.

Every source records the feed, provider, observation/receipt timestamps, TTL, mandatory flag, and explicit status. Freshness is evaluated at `decision_time`:

`age_seconds = decision_time - observed_at`

A source is current exactly when `0 <= age_seconds <= ttl_seconds` and status is `ok`. Prices and calendar are mandatory. A missing, stale, partial, errored, future-dated mandatory feed, incomplete snapshot, contradictory quality flags, or clock skew above the supplied maximum MUST immediately produce `NO_TRADE`.

JSON Schema validates shape, not ordering between timestamps. The reference engine MUST enforce all cross-field temporal comparisons in `rules/v2/data_quality.yaml` and `causality.yaml`.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l1--4c0c208e62b4 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L1-L2 -->
# Knowledge_Base_Part_01

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l103--0dae7ce80e5c -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L103-L113 -->
## Roadmap

Part02 Candlestick encyclopedia
Part03 Forex knowledge
Part04 Execution
Part05 Quant
Part06 Institutional concepts
Part07 Agent engine
Part08 Knowledge graph
Part09 JSON
Part10 RAG corpus

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l15--436ce976dd00 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L15-L16 -->
## Market regimes

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l17--dd9e9a34983e -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L17-L21 -->
### Trend
- HH/HL = bullish
- LH/LL = bearish
- Prefer pullbacks and continuation.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l22--08407eaf0020 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L22-L26 -->
### Range
- Buy support.
- Sell resistance.
- Ignore middle of range.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l27--22dc099afec4 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L27-L31 -->
### Expansion
- ATR increasing.
- Volume increasing.
- Breakout probability higher.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l3--a154f2c2c52a -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L3-L6 -->
## Trading Agent Core Foundations

This is an original AI-oriented knowledge base.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l32--c64404058dae -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L32-L35 -->
### Compression
- Expect false breakouts.
- Liquidity collection.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l36--4541879ad56f -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L36-L50 -->
## Pattern scoring

Trend: 30
Location: 20
Confirmation: 20
Volume: 10
Volatility: 10
Risk/Reward: 10

Score:
90-100 Exceptional
75-89 High
60-74 Acceptable
<60 Reject

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l51--e00dbfc8e1a1 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L51-L71 -->
## Hammer

Context:
Downtrend.

Requirements:
Small body.
Lower wick >=2x body.
Upper wick minimal.

Confirmation:
Support.
Volume.
Bullish close next candle.

Entry:
Break high.

Stop:
Below low.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l7--efcfbaf602b4 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L7-L14 -->
### Core principles

- Markets are probabilistic.
- Context is more important than patterns.
- Protect capital first.
- Higher timeframe dominates lower timeframe.
- Risk management has priority over prediction.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l72--b6c787441de8 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L72-L77 -->
## Bullish Engulfing

Best at support after sustained decline.

Avoid in sideways markets.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l78--9c1d566a057f -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L78-L85 -->
## News filter

Avoid opening new trades around:
- CPI
- NFP
- FOMC
- Interest rate decisions

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l86--816ce41647fd -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L86-L91 -->
## Risk

Risk/trade <=1%
Daily loss <=2%
Three consecutive losses -> stop trading.

---

<!-- chunk: knowledge-core-trading_agent_core_foundations--l92--246fcdfb4cc5 -->
<!-- source: knowledge/core/trading_agent_core_foundations.md#L92-L102 -->
## Agent rule

IF trend
AND structure
AND confirmation
AND RR>=2

THEN create signal

ELSE no trade.

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l1--aa1b3a67adce -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L1-L1 -->
# Knowledge_Base_Part_04

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l110--40026fd020c5 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L110-L128 -->
# 8. Trading Journal

Required fields:
- Date/time
- Instrument
- Session
- Setup type
- HTF bias
- Entry
- Stop
- Target
- Exit
- RR achieved
- Screenshot
- Mistakes
- Lessons learned

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l129--f327eaa675e9 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L129-L142 -->
# 9. Quality Score

Execution (0-25)
Analysis (0-25)
Risk discipline (0-25)
Emotional discipline (0-25)

90-100 Institutional quality
75-89 Good
60-74 Needs review
<60 Poor execution

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l143--f13ae3c774fc -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L143-L155 -->
# 10. Agent Safety Rules

Reject trade if:
- Spread abnormal
- Liquidity extremely low
- High-impact news imminent
- RR < 2
- Daily loss limit reached
- Weekly loss limit reached
- Confidence score < 70

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l156--016c0e5b7de8 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L156-L168 -->
# 11. Post-Trade Review

For every trade:
- Was the setup valid?
- Was execution according to plan?
- Was risk respected?
- Did macro context agree?
- What can be improved?

Store review with the trade record.

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l169--399676f86325 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L169-L181 -->
# 12. Output Schema

{
  "signal": "BUY|SELL|NO_TRADE",
  "confidence": 0,
  "risk_percent": 0.5,
  "entry": null,
  "stop_loss": null,
  "take_profit": [],
  "rr": null,
  "reasoning": [],
  "journal_required": true
}

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l19--62f9c8cd24d2 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L19-L35 -->
# 2. Position Sizing

Inputs:
- Account equity
- Max risk %
- Entry
- Stop Loss
- Instrument volatility (ATR)

Rules:
- Default risk: 0.5%
- Maximum risk: 1%
- Reduce risk by 50% after two consecutive losses.
- Never increase position size to recover losses.

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l2--f427c5e91e20 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L2-L3 -->
# Trade Execution & Risk Management (Agent Edition)

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l36--0163801267cd -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L36-L49 -->
# 3. Stop Loss

Priority:
1. Market structure
2. Swing high/low
3. ATR
4. Fixed distance (last resort)

Invalid:
- Stops placed inside normal market noise.
- Stops moved farther from entry.

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l4--03cdd7e98b63 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L4-L18 -->
## 1. Execution Pipeline

1. Detect market regime
2. Determine higher timeframe bias
3. Validate market structure
4. Check macro filter
5. Validate setup
6. Calculate position size
7. Place order
8. Monitor risk
9. Manage position
10. Exit and journal trade

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l50--c91feb449917 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L50-L65 -->
# 4. Take Profit

Priority:
- Major support/resistance
- Liquidity pool
- Measured move
- Risk/Reward

Minimum RR:
2:1

Preferred RR:
3:1+

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l66--5859fa404189 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L66-L79 -->
# 5. Trade Management

After +1R:
- Consider moving stop to break-even only if structure supports it.

After +2R:
- Partial profit optional (25–50%).

Never:
- Close winners solely due to fear.
- Hold losers hoping for recovery.

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l80--b595d7bb146e -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L80-L93 -->
# 6. Trailing Stop

Use only when:
- Strong trend
- Rising ATR
- Higher highs / higher lows

Methods:
- Swing trailing
- ATR trailing
- EMA trailing

---

---

<!-- chunk: knowledge-execution-trade_execution_and_risk_management--l94--59b462d74437 -->
<!-- source: knowledge/execution/trade_execution_and_risk_management.md#L94-L109 -->
# 7. Daily Risk Limits

Maximum daily loss:
2%

Maximum weekly loss:
5%

Three consecutive losses:
Stop trading for the session.

Five losing days in a row:
Review strategy before resuming.

---

---

<!-- chunk: knowledge-indicators-indicator_specification--l1--c92cc22fdbfc -->
<!-- source: knowledge/indicators/indicator_specification.md#L1-L4 -->
# Indicator Specification (v2)

**Status:** normative. This specification is subordinate to `schemas/market_snapshot.schema.json` and `rules/v2/causality.yaml`, `data_quality.yaml`, and `scoring.yaml`. Unsupported or unavailable mandatory data, incomplete warm-up, stale provenance, or indeterminate session boundaries MUST yield `NO_TRADE`; implementations MUST NOT invent a provider, proxy, volume, or result.

---

<!-- chunk: knowledge-indicators-indicator_specification--l13--47a678fd67bf -->
<!-- source: knowledge/indicators/indicator_specification.md#L13-L26 -->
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

---

<!-- chunk: knowledge-indicators-indicator_specification--l27--da4e78dfa403 -->
<!-- source: knowledge/indicators/indicator_specification.md#L27-L32 -->
## 3. EMA, volatility, trend, and momentum semantics

EMA alignment uses the same closed bar and source: bullish only when `close > EMA20 > EMA50 > EMA200`; bearish is strict inverse; equality is neutral. EMA slope is `EMA_t-EMA_(t-1)`. ATR expansion means `ATR14 > 1.10 * median(ATR14 over prior 20 closed bars)`; compression means `<0.90*median`; otherwise normal. These labels require 35 price bars beyond ATR seeding.

ADX regime defaults: `<20` non-trending, `[20,25)` developing, `[25,40]` established, `>40` strong; ADX gives strength, not direction, which comes from +DI/-DI. RSI thresholds are 70/30 and centerline 50 but cannot independently create an entry. MACD confirmation requires line/histogram sign aligned with direction on the closed bar; crossover means current relation differs from prior closed bar. Divergence is unsupported unless a separate causal pivot algorithm and parameters are declared.

---

<!-- chunk: knowledge-indicators-indicator_specification--l33--add9383cbcb9 -->
<!-- source: knowledge/indicators/indicator_specification.md#L33-L40 -->
## 4. VWAP and volume family

VWAP requires the executable instrument's venue/session calendar and genuine nonnegative volume. For decentralized spot FX/CFD feeds, volume is often provider tick volume; label `volume_kind=tick`, do not call it consolidated volume, and never combine providers. If volume is absent, VWAP, volume, volume profile, and CVD are unavailable; if any is mandatory, `NO_TRADE`.

A developing volume profile at `as_of` may be used only if labeled `developing=true`; it must not use the eventual session close. If only OHLCV bars exist, assigning all volume to typical-price bins is an approximation and provenance MUST say so; trade-level distribution claims are forbidden.

CVD requires signed executed volume from an explicitly registered feed. Lee-Ready, bid/ask, or tick-rule classification is allowed only as a separately named algorithm with quote timestamps, tie rule, and accuracy caveat; it MUST NOT masquerade as true aggressor CVD. OTC spot FX has no universal CVD.

---

<!-- chunk: knowledge-indicators-indicator_specification--l41--25da194e7fe0 -->
<!-- source: knowledge/indicators/indicator_specification.md#L41-L45 -->
## 5. Provenance and availability

Each signal records source feed/provider registry key, symbol/contract, timeframe, UTC session ID, parameters, formula/version, warm-up count, `observed_at`, and exact `bar_dependencies`. Corporate/contract adjustments and roll logic must be versioned. Provider names in examples are forbidden unless actually configured; this document registers no live providers.

An unsupported live feed has status `missing`/`error`, never fabricated `ok`. Under `rules/v2/data_quality.yaml`, any **mandatory unavailable => NO_TRADE**. Optional unavailable indicators contribute no points and no negative or synthetic value. Indicators only confirm context and remain subject to group caps in `rules/v2/scoring.yaml`; this specification makes no performance claim.

---

<!-- chunk: knowledge-indicators-indicator_specification--l5--80786dfe26a5 -->
<!-- source: knowledge/indicators/indicator_specification.md#L5-L12 -->
## 1. Universal calculation contract

Indicators are calculated per `(instrument, source, timeframe, price basis, parameters, algorithm_version)` on canonical bars sorted by `(close_time, bar_id)`. The **closed-bar-only** rule applies: every dependency MUST be closed with `close_time <= as_of`. `observed_at` is the latest dependency close. Values are computed in IEEE-754 double precision without intermediate rounding; display rounding cannot affect decisions.

Bar/session **timezone** is UTC. Exchange-local sessions MAY be used only from a versioned venue calendar with IANA timezone and DST/holiday mapping recorded in provenance. No local-machine timezone is permitted. The configured market-data **source** is authoritative; feeds cannot be silently mixed. Price defaults to close; typical price is `(high+low+close)/3` where specified.

Warm-up below is the minimum eligibility, not permission to backfill pre-availability history. Seeded recursive indicators need contiguous valid bars. A gap, source switch, contract roll, adjusted/unadjusted switch, or session reset restarts the relevant warm-up unless a documented continuous series is supplied.

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l1--03277a56b56d -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L1-L1 -->
# Knowledge_Base_Part_05

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l107--9dbe78a39e62 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L107-L118 -->
# 6. MACD

Valid uses:
- Momentum confirmation
- Trend continuation
- Divergence

Reject:
Blind crossover trades.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l119--acbfbde2083a -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L119-L131 -->
# 7. VWAP

Above VWAP:
Institutional buying pressure.

Below VWAP:
Institutional selling pressure.

Strongest:
Retest of VWAP after breakout.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l132--96c6d2c98d57 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L132-L144 -->
# 8. Volume Analysis

Volume Expansion
Confirms breakouts.

Volume Contraction
Suggests weak participation.

High volume rejection candle:
Important reversal candidate.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l14--ed6ed89c8d5b -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L14-L41 -->
# 1. Indicator Hierarchy

Primary
- Market Structure
- Trend
- Liquidity
- Support / Resistance

Secondary
- EMA
- ATR
- ADX
- RSI
- MACD
- VWAP
- Volume

Tertiary
- Bollinger Bands
- Stochastic
- CCI
- Williams %R

Rule:
Never allow tertiary indicators to override primary context.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l145--c0231a374da7 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L145-L157 -->
# 9. Volume Profile

Key Areas:
- HVN (High Volume Node)
- LVN (Low Volume Node)
- Point of Control (POC)

Agent Rules:
Trade reactions at HVN.
Expect acceleration through LVN.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l158--54993e2dda51 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L158-L169 -->
# 10. Cumulative Volume Delta (CVD)

Positive CVD:
Aggressive buyers.

Negative CVD:
Aggressive sellers.

Divergence between price and CVD increases reversal probability.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l170--d8785c522c65 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L170-L193 -->
# 11. Multi-Timeframe Matrix

Weekly:
Macro trend.

Daily:
Primary bias.

4H:
Swing setup.

1H:
Execution preparation.

15M:
Precise entry.

5M:
Optional execution refinement.

Never execute against Weekly and Daily bias without exceptional evidence.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l194--20539a806416 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L194-L220 -->
# 12. Composite Confidence Score

Trend                 20
Structure             20
Liquidity             15
Volume                10
EMA Alignment         10
ATR Regime            10
Momentum              10
Macro Context          5

Maximum = 100

Interpretation:

90-100 Elite setup

80-89 High quality

70-79 Tradable

60-69 Weak

<60 Reject

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l2--9fc93c9c5784 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L2-L5 -->
# Quantitative Filters & Multi-Factor Signal Model (Agent Edition)

> **v2 precedence:** This note remains non-normative background. For reproducible calculations, source/timezone/warm-up rules, and availability handling, use [Indicator Specification v2](indicator_specification.md). The v2 normative specification takes precedence over conflicting defaults, composite scores, sizing, and outputs below; `schemas/*.schema.json` and `rules/v2/*.yaml` remain authoritative.

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l221--971f7d229705 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L221-L236 -->
# 13. Dynamic Position Sizing

Confidence >= 90
Risk = 1.0%

80-89
Risk = 0.75%

70-79
Risk = 0.50%

Below 70
No trade.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l237--118549c4f524 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L237-L248 -->
# 14. AI Decision Output

{
 "setup_quality":"elite|high|medium|reject",
 "trend_score":0,
 "structure_score":0,
 "volume_score":0,
 "macro_score":0,
 "total_score":0,
 "recommended_risk":0,
 "execution_allowed":true
}

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l42--6cc8eaf5c39e -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L42-L62 -->
# 2. EMA Filter

EMA20
Short-term trend.

EMA50
Intermediate trend.

EMA200
Institutional trend.

Bullish alignment:
Price > EMA20 > EMA50 > EMA200

Bearish alignment:
Price < EMA20 < EMA50 < EMA200

Reject signals when EMA alignment strongly contradicts the trade.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l6--9afc405ef0df -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L6-L13 -->
## Purpose

This module defines quantitative filters that increase or decrease confidence
in a trading setup. Indicators never generate trades by themselves; they
validate or invalidate a setup identified from market structure.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l63--d147dee9e65a -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L63-L77 -->
# 3. ATR Filter

ATR Rising:
- Expansion
- Breakout potential

ATR Falling:
- Compression
- Mean reversion

ATR Spike:
Expect increased stop distance and reduced position size.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l78--11052a0eae7a -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L78-L93 -->
# 4. ADX Filter

ADX < 20
No trend.

20-25
Developing trend.

25-40
Healthy trend.

>40
Strong trend but increasing exhaustion risk.

---

---

<!-- chunk: knowledge-indicators-quantitative_filters_multi_factor_model--l94--56bf41c840e7 -->
<!-- source: knowledge/indicators/quantitative_filters_multi_factor_model.md#L94-L106 -->
# 5. RSI

Do not use RSI alone.

Preferred uses:
- Bullish divergence
- Bearish divergence
- Trend pullbacks

Ignore simple overbought/oversold signals in strong trends.

---

---

<!-- chunk: knowledge-instruments-brent_playbook--l1--1523ad418e04 -->
<!-- source: knowledge/instruments/brent_playbook.md#L1-L4 -->
# Brent Operational Playbook (v2)

**Status:** normative for the configured Brent product and subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`. No provider or performance claim is made. Required schedule, curve, inventory, or news feed that is not configured is **mandatory unavailable => NO_TRADE** when used; never invent it.

---

<!-- chunk: knowledge-instruments-brent_playbook--l11--479e0fce7a7e -->
<!-- source: knowledge/instruments/brent_playbook.md#L11-L16 -->
## 2. Sessions, rollover, DST, holidays, and spreads

Use the venue's versioned hours in its IANA timezone and convert to UTC. **DST** and **holiday**/early-close changes come only from that calendar. No trading during closure, settlement/maintenance block, or unknown schedule. Block new trades 10 minutes either side of configured daily settlement and 30 minutes around contract rollover; resume after two valid quotes and stable contract identity. Final two hours of a holiday early close use 50% risk adjustment.

**Spread ratio** `SR=current spread / median(prior 60 valid same-session M1 spreads)`, minimum 45. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `(1.5,2.0]` halves risk. Contract transition costs, commission and slippage enter v2 net RR.

---

<!-- chunk: knowledge-instruments-brent_playbook--l17--afb678693dd5 -->
<!-- source: knowledge/instruments/brent_playbook.md#L17-L22 -->
## 3. Specific drivers and event handling

Drivers: **OPEC+** decisions/compliance and spare capacity, physical disruptions and geopolitical shipping risk, registered official petroleum **inventories**, refinery utilization/margins, global demand/PMIs, USD, weather, freight, and Brent **term structure**. Term structure defaults to synchronized `front - second` spread: positive backwardation and negative contango; exact contracts and days-to-expiry are stored. Never infer inventory/OPEC/headline results before timestamped release.

Inventory actual/consensus/revision uses `live_macro_model.md`; lifecycle and blackout use `rules/v2/calendar.yaml`. OPEC+ or geopolitical headlines require a registered timestamped feed and uncertain/active events cause `NO_TRADE` through the calendar policy. Curve direction is context only, especially near expiry.

---

<!-- chunk: knowledge-instruments-brent_playbook--l23--f0b5d549af37 -->
<!-- source: knowledge/instruments/brent_playbook.md#L23-L26 -->
## 4. Setup and risk adjustments

Require causal closed-bar structure. Stops sit beyond structural invalidation plus `max(2*tick_size,0.10*ATR14)`. Base risk comes from `rules/v2/risk.yaml`; cumulative risk adjustment multipliers, capped at 1.0: settlement/holiday liquidity `0.5`, elevated spread `0.5`, high volatility (`ATR14 >1.5*20-day same-time median`) `0.5`, within 2 trading days of planned contract roll `0.5`, and registered supply shock/uncertain OPEC event `0.5` after its blackout ends. During active/blackout event action is `NO_TRADE`, not sizing down.

---

<!-- chunk: knowledge-instruments-brent_playbook--l27--211a4828c307 -->
<!-- source: knowledge/instruments/brent_playbook.md#L27-L29 -->
## 5. Portfolio correlation cluster

Every position belongs to `energy`, `oil-direction`, and directional `usd-direction`; CAD/NOK and energy equities MAY share oil-beta only when configured. Multiple Brent/WTI/product positions are summed prospectively, not treated as diversified. The portfolio **correlation cluster** limit in `rules/v2/risk.yaml` prevails. Unknown cluster or contract exposure => `NO_TRADE`.

---

<!-- chunk: knowledge-instruments-brent_playbook--l5--facaabd69c71 -->
<!-- source: knowledge/instruments/brent_playbook.md#L5-L10 -->
## 1. Instrument and contract identity

“Brent” MUST resolve to an executable symbol and venue: dated futures, rolling CFD, or other product. Registry fields include currency, tick value, multiplier, expiry, first/last trade dates, settlement, timezone, holiday calendar, price adjustment and deterministic **rollover** rule. Continuous and front-month prices cannot be mixed. Roll gaps are not market returns; structure/ATR warm-up restarts on an unadjusted contract switch, while adjusted series MUST identify adjustment vintage.

Mandatory inputs: executable bid/ask, canonical bars, current calendar, venue/contract schedule and holiday state, portfolio, costs, and contract metadata. Curve/inventory/OPEC+/geopolitical feeds are mandatory if they drive a setup.

---

<!-- chunk: knowledge-instruments-forex_pair_playbook--l1--78e27f1399da -->
<!-- source: knowledge/instruments/forex_pair_playbook.md#L1-L4 -->
# Forex Pair Operational Playbook (v2)

**Status:** normative for supported deliverable/spot/CFD FX pairs, subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`, and the v2 macro/technical specifications. It registers no provider and claims no performance. Any required live feed not configured is **mandatory unavailable => NO_TRADE**; providers and values MUST NOT be invented.

---

<!-- chunk: knowledge-instruments-forex_pair_playbook--l11--72f51fc5411c -->
<!-- source: knowledge/instruments/forex_pair_playbook.md#L11-L18 -->
## 2. Sessions, rollover, DST, holidays, and costs

Store UTC; derive Sydney/Tokyo/London/New York **session** labels from configured IANA calendars. London/New York **DST** transition weeks shift overlap in UTC; fixed offsets are forbidden. Favor pair-relevant liquid sessions (JPY Asia; EUR/GBP London; USD New York/overlap; AUD/NZD Asia), but session is not a trigger.

Use provider **rollover** and swap cutoff. No new order 5 minutes before through 10 minutes after; resume only after two valid quotes. Triple-swap day and rate are provider contract fields and modeled as cost when holding through cutoff. Market closure, single-currency **holiday**, unknown DST/schedule, or absent swap cost for a planned overnight hold => `NO_TRADE`. On one-leg holiday/early close, risk adjustment `0.5` outside the primary overlap.

**Spread ratio** `SR=current spread / median(prior 60 valid same-pair same-session M1 spreads)`, minimum 45. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `(1.5,2.0]` halves risk. Spread, commission, slippage and applicable swap enter net RR.

---

<!-- chunk: knowledge-instruments-forex_pair_playbook--l19--8a1ae660ecc6 -->
<!-- source: knowledge/instruments/forex_pair_playbook.md#L19-L24 -->
## 3. Pair macro and specific drivers

First score currencies via `live_macro_model.md`, then compute the **rate differential**, yield/real-yield differential, and `pair_differential = base_score - quote_score`. DXY is a USD context only and cannot be double-counted. Drivers by currency: USD—Fed, US yields, inflation/labor/growth, DXY; EUR—ECB, euro inflation/growth and sovereign spreads; GBP—BoE, wages/inflation/growth; JPY—BoJ/JGB, intervention and risk; CHF—SNB/defensive risk; CAD—BoC/oil/US demand; AUD—RBA/China/industrial commodities/risk; NZD—RBNZ/dairy/risk. Dynamic correlation is required before commodity/risk beta scores.

Tier events affecting either leg follow `rules/v2/calendar.yaml`. Conflicting pair differential is neutral; no release prediction. Crosses inherit both legs' events, never only USD calendar events.

---

<!-- chunk: knowledge-instruments-forex_pair_playbook--l25--4011693550d0 -->
<!-- source: knowledge/instruments/forex_pair_playbook.md#L25-L28 -->
## 4. Setup and risk adjustment

Require causal closed-bar structure and stop beyond invalidation by `max(2*tick_size,0.10*ATR14)`. Base risk comes only from `rules/v2/risk.yaml`; cumulative multipliers capped at 1.0: one-leg holiday `0.5`, elevated spread `0.5`, high volatility (`ATR14 >1.5*20-day same-time median`) `0.5`, macro differential neutral/technical-only `0.5` when macro is optional. If macro is declared mandatory and unavailable, action is `NO_TRADE`. Net RR after all costs remains mandatory.

---

<!-- chunk: knowledge-instruments-forex_pair_playbook--l29--12117aebbffe -->
<!-- source: knowledge/instruments/forex_pair_playbook.md#L29-L31 -->
## 5. Portfolio correlation cluster

Candidates carry directional exposures for both legs, e.g. long EURUSD => `eur-long` and `usd-short`, plus `fx-major`/`fx-cross` and configured commodity/risk clusters. EURUSD and GBPUSD longs therefore share USD-short; USDJPY long and EURUSD short may share USD-long. Sum absolute prospective stop risk by every shared **correlation cluster** under `rules/v2/risk.yaml`; do not net exposures unless a future normative hedge model explicitly permits it. Unknown pair mapping => `NO_TRADE`.

---

<!-- chunk: knowledge-instruments-forex_pair_playbook--l5--36ee86739be4 -->
<!-- source: knowledge/instruments/forex_pair_playbook.md#L5-L10 -->
## 1. Pair identity and mandatory data

Parse exactly six-letter `BASEQUOTE`: price is units of **quote currency** per one **base currency**. Direction is macro `base_score - quote_score`; BUY owns base/sells quote, SELL does inverse. Registry MUST identify executable symbol, provider/venue, tick/pip size, lot/contract value, settlement and swap convention, quote timezone, holiday calendars for both currencies, and deliverable versus CFD basis.

Mandatory: executable bid/ask, canonical bars, current calendar covering both currencies, trading/holiday schedule, portfolio, and all costs. Macro-aligned setups additionally require each currency's configured policy/2y and release feeds. Missing either leg is not neutral: `NO_TRADE`.

---

<!-- chunk: knowledge-instruments-xagusd_playbook--l1--1b60169c2683 -->
<!-- source: knowledge/instruments/xagusd_playbook.md#L1-L4 -->
# XAGUSD Operational Playbook (v2)

**Status:** normative for XAGUSD-specific context, subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`, and all v2 normative knowledge specs. No provider or performance is implied. **Mandatory unavailable => NO_TRADE**; no live feed may be invented.

---

<!-- chunk: knowledge-instruments-xagusd_playbook--l15--3ea50a88fe86 -->
<!-- source: knowledge/instruments/xagusd_playbook.md#L15-L20 -->
## 3. Specific drivers

XAGUSD combines precious-metal and industrial beta. Drivers: US real yields, DXY/USD score, XAUUSD, **gold/silver ratio** (`XAUUSD/XAGUSD` from synchronized closed observations), global manufacturing/China activity, mine supply/inventories, electronics and **solar** demand, and risk regime. Falling real yields/weak USD can support silver; improving industrial demand may support it, while risk-off can conflict with safe-haven narratives. Signs MUST be measured using the macro model's dynamic correlation, never hard-coded from folklore.

The gold/silver ratio needs synchronized source-compatible closes and full warm-up; its rise/fall is relative performance, not standalone direction. XAUUSD confirmation is optional unless asserted. Calendar release/revision lifecycle follows `rules/v2/calendar.yaml`.

---

<!-- chunk: knowledge-instruments-xagusd_playbook--l21--742a050e64c7 -->
<!-- source: knowledge/instruments/xagusd_playbook.md#L21-L24 -->
## 4. Setup and risk adjustments

All pivots/features are causal and closed-bar-only. Stop lies beyond structural invalidation plus `max(2*tick_size,0.10*ATR14)`. Base risk is set only by `rules/v2/risk.yaml`, then cumulative multipliers capped at 1.0: elevated spread `0.5`; holiday/early close `0.5`; `ATR14 > 1.5*20-day same-time median` `0.5`; material conflict between precious and industrial registered driver scores `0.5`. Missing a driver declared mandatory is `NO_TRADE`, not a reduction. All costs and v2 net RR remain gates.

---

<!-- chunk: knowledge-instruments-xagusd_playbook--l25--25f9394db03e -->
<!-- source: knowledge/instruments/xagusd_playbook.md#L25-L27 -->
## 5. Portfolio correlation cluster

Assign every candidate to `precious-metals`, `silver-industrial-beta`, and directional `usd-direction`. XAUUSD shares precious-metals; copper/industrial commodities may share industrial-beta only through configured classification. Risk is prospectively summed under `rules/v2/risk.yaml`; XAUUSD and XAGUSD are not independent risk slots. Unknown **correlation cluster** mapping => `NO_TRADE`; dynamic correlation adjusts classification review, not instant leverage.

---

<!-- chunk: knowledge-instruments-xagusd_playbook--l5--1b524914ffe3 -->
<!-- source: knowledge/instruments/xagusd_playbook.md#L5-L8 -->
## 1. Instrument and mandatory inputs

XAGUSD is USD per troy ounce for one explicitly identified spot/CFD or futures-derived product. Registry fields MUST include symbol, venue, tick size, multiplier, contract/roll logic, quote basis, volume kind, timezone, and holiday calendar. Mandatory feeds: executable bid/ask, canonical bars, event calendar, schedule/holiday state, portfolio and complete costs. XAUUSD, industrial, solar, inventory, or CVD data become mandatory only when used; unsupported optional data contributes nothing.

---

<!-- chunk: knowledge-instruments-xagusd_playbook--l9--67c0c8a9e1a1 -->
<!-- source: knowledge/instruments/xagusd_playbook.md#L9-L14 -->
## 2. Sessions, rollover, DST, holidays, and spread

Use venue hours, never assumed 24/7. UTC storage and IANA `Europe/London` / `America/New_York` session labels handle **DST**. London/New York liquidity and overlap are preferred context. The venue-defined **rollover** and swap/maintenance cutoff control execution: block 5 minutes before/after, then require two valid quotes. Closed market or unknown schedule => `NO_TRADE`. On published **holiday**/early close, risk adjustment is 50% in the final 2 hours; do not extrapolate normal liquidity.

**Spread ratio** `SR=spread / median(prior 60 valid same-session M1 spreads)`, minimum 45. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `(1.5,2.0]` halves risk. Silver gaps and slippage MUST be in net RR.

---

<!-- chunk: knowledge-instruments-xauusd_playbook--l1--c1fa21c8594a -->
<!-- source: knowledge/instruments/xauusd_playbook.md#L1-L4 -->
# XAUUSD Operational Playbook (v2)

**Status:** normative for XAUUSD-specific context, subordinate to `schemas/*.schema.json`, `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `risk.yaml`, plus the v2 market, indicator, and macro specifications. It defines no provider or performance. Every mandatory feed must be registry-configured; **mandatory unavailable => NO_TRADE**.

---

<!-- chunk: knowledge-instruments-xauusd_playbook--l17--5ff66f5dbc07 -->
<!-- source: knowledge/instruments/xauusd_playbook.md#L17-L22 -->
## 3. Specific drivers and directional interpretation

Primary drivers are US 2y/policy expectations, US 10y **real yields**, DXY/USD score, inflation/labor releases, central-bank demand/context, geopolitical and financial-risk regime, and physical/ETF positioning only when point-in-time registered. Falling real yields or weaker DXY often support gold; rising values often oppose it, but sign is accepted only from the live macro model and valid dynamic correlation. **Central-bank** flow is slow context, not an intraday trigger. A geopolitical headline is never inferred; use a timestamped registered event/news feed or treat it unavailable.

A directional macro assertion requires fresh US real-yield and USD/DXY inputs if configured mandatory. Conflicting macro is neutral, not overridden. Tier events follow `rules/v2/calendar.yaml`; do not predict releases.

---

<!-- chunk: knowledge-instruments-xauusd_playbook--l23--8b36a4321e2f -->
<!-- source: knowledge/instruments/xauusd_playbook.md#L23-L26 -->
## 4. Setup and risk adjustments

Use causal structure from `operational_definitions.md`; closed-bar confirmation is mandatory. Candidate stop MUST be outside invalidation by at least `max(2*tick_size,0.10*ATR14)` and net RR >= v2 minimum after costs. Base risk comes only from `rules/v2/risk.yaml`; multipliers are cumulative and capped at 1.0: holiday/early-close `0.5`, elevated spread `0.5`, high-volatility (`ATR14 > 1.5*20-day same-time median`) `0.5`, geopolitical registered active shock `0.5`. A multiplier reduces, never increases, risk; if projected portfolio gates fail, `NO_TRADE`.

---

<!-- chunk: knowledge-instruments-xauusd_playbook--l27--8a7e139530a9 -->
<!-- source: knowledge/instruments/xauusd_playbook.md#L27-L29 -->
## 5. Portfolio correlation cluster

Every candidate belongs to `precious-metals`, `usd-direction` (USD-long for short gold; USD-short for long gold), and `real-yield-duration`. XAGUSD positions share precious-metals; USD pairs and rate-sensitive assets may share other clusters when configured. Cluster exposure is prospective under `rules/v2/risk.yaml`; unknown classification => `NO_TRADE`. Correlation notes describe risk aggregation, not guaranteed direction.

---

<!-- chunk: knowledge-instruments-xauusd_playbook--l5--4b4a6b5f88c6 -->
<!-- source: knowledge/instruments/xauusd_playbook.md#L5-L8 -->
## 1. Instrument and mandatory inputs

XAUUSD is USD per troy ounce of the configured spot/CFD/futures-derived product. Symbol, contract/roll method, tick size, quote currency, trading calendar, venue timezone, and price/volume kind MUST be explicit; products are not interchangeable. Mandatory: executable bid/ask, canonical OHLC bars, current event calendar, instrument schedule/holiday state, portfolio/cost inputs, and any macro driver asserted by the setup. Real volume/CVD is optional and unavailable unless registered.

---

<!-- chunk: knowledge-instruments-xauusd_playbook--l9--8ff3262a1e8d -->
<!-- source: knowledge/instruments/xauusd_playbook.md#L9-L16 -->
## 2. Sessions, rollover, DST, and holidays

The provider's versioned schedule is authority. Analytics use UTC, while London and New York labels derive from IANA `Europe/London` and `America/New_York` calendars, automatically respecting **DST**; fixed UTC “kill zones” are forbidden. Preferred liquidity context is London, New York, and their actual overlap, but session alone cannot authorize a trade.

The daily **rollover**/maintenance interval and swap cutoff come from the executable venue schedule. No new order from 5 minutes before through 5 minutes after the configured rollover, and not until two consecutive valid quotes pass spread controls. On full closure, `NO_TRADE`; on an early-close or **holiday**, use the published schedule and apply a 50% risk adjustment during the final 2 open hours. Unknown schedule/holiday/DST mapping is mandatory unavailable and `NO_TRADE`.

Define **spread ratio** `SR=(current_ask-current_bid) / median(spread of prior 60 valid same-session one-minute observations)`. Require 45 observations. `SR>2.0` or spread `>0.10*ATR14(M5)` => `NO_TRADE`; `1.5<SR<=2.0` => 50% base risk; otherwise no spread adjustment. Always include spread, commission, slippage in v2 net RR.

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l1--9e5abd677da2 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L1-L1 -->
# Knowledge_Base_Part_03

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l104--edb01672ec94 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L104-L112 -->
## RBNZ

NZD influenced by:
- Dairy exports
- Commodity cycle
- China

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l113--f61e24f91bfe -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L113-L121 -->
## Bank of Canada

CAD strongest drivers:
- Oil
- BoC policy
- US economy

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l122--e204b2d01c31 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L122-L140 -->
# 3. Trading Sessions

Sydney
Low liquidity.

Tokyo
JPY active.

London
Highest institutional participation.

New York
Highest USD volatility.

London/New York overlap
Preferred execution window.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l141--3dc66d1c670e -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L141-L167 -->
# 4. Currency Characteristics

EURUSD
Trend-friendly
Low spread

GBPUSD
Higher volatility
False breakouts common

USDJPY
Rate-sensitive

AUDUSD
Commodity sensitive

USDCAD
Oil correlation

USDCHF
Risk sentiment

NZDUSD
High beta

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l168--f66f572244bd -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L168-L183 -->
# 5. Correlations

Positive:
EURUSD ↔ GBPUSD

Negative:
EURUSD ↔ DXY

Oil ↑ -> CAD stronger

Gold ↑ often supports CHF and sometimes AUD.

Correlations are dynamic; validate regularly.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l184--96d5a744b37d -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L184-L197 -->
# 6. News Engine

Before Tier-1 news:
- Reduce exposure
- Avoid breakout entries

Immediately after:
- Wait for spread normalization
- Confirm direction with price

Never predict the release.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l198--2639fc341926 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L198-L210 -->
# 7. Volatility Regimes

Low ATR:
Favor mean reversion.

High ATR:
Favor trend continuation.

ATR expansion after compression:
Highest opportunity.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l2--024aa8cdb29d -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L2-L5 -->
# Forex Macro Knowledge (Agent Edition)

> **v2 precedence:** This note is preserved as qualitative legacy context. For point-in-time providers, event vintages, surprise/decay, dynamic regimes, currency scores, and pair differentials, use [Live Macro Model v2](live_macro_model.md). The v2 normative specification takes precedence over conflicting heuristics, scores, sessions, and actions below; `schemas/*.schema.json` and `rules/v2/*.yaml` remain authoritative.

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l211--b575b9d5e3da -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L211-L224 -->
# 8. Macro Score

Central bank 30
Rates 20
Inflation 15
Employment 15
Growth 10
Risk sentiment 10

Score >80:
Strong macro bias.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l225--664ea42c034f -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L225-L232 -->
# 9. Agent Rules

IF macro bias aligns with technical bias
AND session is London or NY overlap
AND no imminent Tier-1 release
THEN allow execution.

Else reduce confidence.

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l35--caaf27820456 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L35-L36 -->
# 2. Central Banks

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l37--0daa385cb9c1 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L37-L54 -->
## Federal Reserve (USD)

Primary objectives:
- Inflation
- Employment

Bullish USD:
- Hawkish guidance
- Higher rates
- Sticky inflation

Bearish USD:
- Dovish guidance
- Rate cuts
- Weak labor

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l55--3b2a96a0f43e -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L55-L64 -->
## ECB (EUR)

Watch:
- Inflation
- Energy prices
- PMI
- Peripheral bond spreads

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l6--d4bd070cf7c3 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L6-L8 -->
## Objective
Transform macroeconomic information into machine-readable trading context.

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l65--da9faf23d6e2 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L65-L76 -->
## Bank of England

Drivers:
- Wage growth
- Inflation
- Housing
- GDP

GBP highly sensitive to surprises.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l77--d20c1acfe8f8 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L77-L87 -->
## Bank of Japan

Drivers:
- Yield Curve Control
- Inflation
- Government intervention

JPY strengthens during global risk-off.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l88--64cd169ee973 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L88-L93 -->
## SNB

CHF behaves as defensive currency.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l9--523b19a52151 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L9-L34 -->
# 1. Macro Priority

Tier 1
- Interest Rate Decisions
- Central Bank Statements
- CPI
- NFP (USD)
- GDP
- Employment

Tier 2
- PMI
- Retail Sales
- PPI
- Consumer Confidence

Tier 3
- Housing
- Inventories
- Secondary surveys

Agent:
Ignore Tier 3 unless confirming existing bias.

---

---

<!-- chunk: knowledge-macro-forex_macro_knowledge--l94--7a9730753077 -->
<!-- source: knowledge/macro/forex_macro_knowledge.md#L94-L103 -->
## RBA

AUD influenced by:
- China
- Iron ore
- Commodities
- Global growth

---

---

<!-- chunk: knowledge-macro-live_macro_model--l1--dcc03d4eae75 -->
<!-- source: knowledge/macro/live_macro_model.md#L1-L4 -->
# Live Macro Model (v2)

**Status:** normative. This point-in-time model operates under `rules/v2/causality.yaml`, `calendar.yaml`, `data_quality.yaml`, and `scoring.yaml`. It defines contracts, not live connectivity. No provider is bundled or endorsed. Any required live feed not explicitly configured in the provider registry is **mandatory unavailable => NO_TRADE**; never invent providers, releases, forecasts, revisions, yields, correlations, or performance.

---

<!-- chunk: knowledge-macro-live_macro_model--l11--0111641f2bd1 -->
<!-- source: knowledge/macro/live_macro_model.md#L11-L18 -->
## 2. Event lifecycle, surprise, and revisions

Calendar records follow `scheduled -> active -> released -> revised` or `cancelled` and the inclusive blackout windows in `rules/v2/calendar.yaml`. Scheduled metadata is usable after receipt; actual values only after `released_at <= as_of`; revisions only after `revised_at <= as_of`. Store every vintage. Never overwrite the value visible to an earlier decision.

For release `i`, standardized surprise is `z_i = clip((actual_i-consensus_i)/sigma_i, -3, 3) * polarity`, where `sigma_i` is the sample standard deviation of the prior 20 causally available first-release errors for the same series and transformation, excluding `i`. Minimum history is 12; otherwise surprise is unavailable. `polarity` (+1/-1) is a registry field indicating whether a higher result is normally currency-positive; unknown polarity is unavailable. Consensus must identify provider, contributor cutoff, count, timestamp, and vintage. No consensus or zero sigma means no surprise score, never zero surprise.

Revision surprise is separate: `(revised-prior_vintage)/revision_sigma`, available only at `revised_at`, clipped to +/-3 and decayed from that time. It cannot retroactively alter first-release surprise.

---

<!-- chunk: knowledge-macro-live_macro_model--l19--3ee57eff9e67 -->
<!-- source: knowledge/macro/live_macro_model.md#L19-L29 -->
## 3. Rates, yields, DXY, and transformations

Policy expectation uses a registered market-implied or published-policy series; yield uses like-for-like sovereign maturity and close timestamp. Default horizons are 2-year nominal yield and policy rate. For currencies A/B:

- **rate differential:** `policy_A - policy_B` and 20-business-day change.
- yield differential: `nominal_2y_A - nominal_2y_B` and change.
- **real yield:** inflation-linked 10-year yield when directly registered; otherwise `nominal_10y - registered inflation_expectation_10y`, explicitly labeled proxy. Never mix maturities silently.
- real-yield differential: `real_10y_A-real_10y_B`.

DXY is an external USD factor only when an entitled, registered DXY series is present. No homemade basket may be labeled DXY. Use closed observations with known timezone and TTL. Level signals use 20/60-business-day z-scores; changes use 5/20-day returns. Each needs the full window plus current observation.

---

<!-- chunk: knowledge-macro-live_macro_model--l30--64485936324e -->
<!-- source: knowledge/macro/live_macro_model.md#L30-L41 -->
## 4. Decay, component normalization, and currency scores

Every component is clipped to `[-3,3]` then mapped to `[-1,1]` by division by 3. Event impulse decay is `x(t)=x0*2^(-age/half_life)` from release/revision availability; defaults: Tier 1 = 3 business days, Tier 2 = 2, Tier 3 = 1. Rate/yield trend half-life is 20 business days; risk/commodity factor half-life is 5. Newer valid observations replace continuing level components but event impulses add and are clipped. Missing is not zero.

Default currency score, only when all mandatory configured components are available:

`currency_score = 0.35*policy_and_2y + 0.20*inflation_surprise + 0.15*growth_labor_surprise + 0.15*real_yield + 0.10*risk_factor + 0.05*commodity_factor`

Each composite is a weighted available registry mapping with sign fixed before observation; weights are renormalized only among components explicitly configured optional. Policy/2y and release components are mandatory for an executable macro-aligned FX decision by default. Scores are clipped to `[-1,1]` and retain component provenance.

For pair BASE/QUOTE, calculate exactly `pair_differential = base_score - quote_score`. Directional macro state: bullish if `>= +0.25`, bearish if `<= -0.25`, neutral otherwise. A pair must never be scored by adding independent bullish labels. USD factor sign is naturally handled by base/quote ordering; DXY cannot be counted twice inside USD score and as an extra pair term.

---

<!-- chunk: knowledge-macro-live_macro_model--l42--1df1ae77169f -->
<!-- source: knowledge/macro/live_macro_model.md#L42-L47 -->
## 5. Dynamic correlations and significance

Static folklore correlations are context only. A **dynamic correlation** uses synchronized closed daily log returns, same UTC cutoff, pairwise complete observations, 60-business-day rolling Pearson correlation, minimum 45 paired returns. Also compute 20-day correlation for change detection. Winsorize each return series at causal expanding 1st/99th percentiles after 100 observations; no future sample statistics.

A correlation is actionable only when `abs(r60)>=0.30`, its sign agrees with `r20`, and at least 10 observations have passed since a sign change. If the signs disagree, correlation state is unstable and contributes zero; if required for risk classification, unknown means `NO_TRADE`. Correlation is not causation and supplies no standalone direction.

---

<!-- chunk: knowledge-macro-live_macro_model--l48--5c7279a965c5 -->
<!-- source: knowledge/macro/live_macro_model.md#L48-L53 -->
## 6. Regime state, hysteresis, and state changes

Regime inputs may include global equity return/volatility, credit spread, rates volatility, commodity factors, and DXY only when registered. Normalize each with a causal 252-business-day rolling z-score (minimum 126). Default risk composite is the configured equal-weight mean after fixed signs; fewer than all mandatory inputs makes it unavailable.

Use **hysteresis**: enter risk-off after composite `>= +1.0` for 3 consecutive closed daily observations; exit only after `<= +0.50` for 3. Enter risk-on at `<= -1.0` for 3; exit after `>= -0.50` for 3. Otherwise retain prior state; initial state is neutral after 3 valid observations. Regime changes are effective at the final confirming observation and are not backdated.

---

<!-- chunk: knowledge-macro-live_macro_model--l5--06a44d6abcdc -->
<!-- source: knowledge/macro/live_macro_model.md#L5-L10 -->
## 1. Macro provider registry contract

Before use, each feed MUST have a versioned registry entry containing: `registry_key`, legal provider name, dataset/series ID, asset/currency coverage, field mapping and units, nominal/real/seasonal-adjustment basis, source timezone and IANA calendar, release timestamp semantics, publication/revision policy, polling cadence, entitlement, expected latency, TTL, mandatory flag, and fallback policy. Each observation carries registry key, provider observation ID, value, unit, period, vintage, `scheduled_at`, provider `observed_at`, local `received_at`, status, and sequence/checksum when available.

There is no implicit fallback. Cross-provider substitution creates a new series and restarts calibration/warm-up. A configured fallback may be used only when its mapping and priority are deterministic and is logged. All engine instants are RFC 3339 **UTC**; source-local timestamps are converted with the registry's historical timezone rules. Unknown/ambiguous timestamps, stale or partial mandatory series, and clock skew violations produce `NO_TRADE`.

---

<!-- chunk: knowledge-macro-live_macro_model--l54--b9d4c660e5fe -->
<!-- source: knowledge/macro/live_macro_model.md#L54-L57 -->
## 7. Currency driver registry

Registry mappings SHOULD cover: USD (Fed expectations, US 2y/real yields, inflation/labor/growth, DXY); EUR (ECB, euro-area inflation/growth, core/periphery spreads); GBP (BoE, wages/inflation/growth); JPY (BoJ, JGB yields, intervention risk and global risk); CHF (SNB, inflation and defensive risk); CAD (BoC, Canada data and oil); AUD (RBA, Australia data, China/industrial commodities); NZD (RBNZ, New Zealand data, dairy/risk). These are hypotheses, not fixed signs: commodity/risk betas require valid dynamic-correlation state and must not duplicate release/rate components.

---

<!-- chunk: knowledge-macro-live_macro_model--l58--0cb8a1d0fee6 -->
<!-- source: knowledge/macro/live_macro_model.md#L58-L60 -->
## 8. Decision and audit policy

Macro can emit `macro_alignment` only after pair/instrument mapping, freshness, lifecycle, warm-up, decay, and provenance pass. Neutral or unavailable optional context yields no points. Calendar gates always precede scoring. Store component values, raw observation IDs/vintages, transformations, weights, effective timestamps, registry version, regime state, and pair differential. This model predicts no release and claims no historical or live performance.

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l1--23d3981c8f51 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L1-L1 -->
# Knowledge_Base_Part_06

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l102--c4a1c293d568 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L102-L115 -->
# 8. Order Blocks

Definition:
Area preceding impulsive displacement.

Requirements:
- Clear imbalance
- Structural break
- Strong follow-through

Treat as potential reaction zones, not guaranteed support/resistance.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l116--bb43fc89073e -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L116-L123 -->
# 9. Breaker Blocks

Former order block invalidated and later reused.

Use only after confirmed structural change.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l124--124222a96d14 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L124-L133 -->
# 10. Mitigation Blocks

Possible institutional re-entry areas after impulse.

Require:
- Trend alignment
- Confirmation candle

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l13--afcba2307549 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L13-L29 -->
# 1. Market Structure

Bullish:
- Higher High (HH)
- Higher Low (HL)

Bearish:
- Lower High (LH)
- Lower Low (LL)

Hierarchy:
Weekly > Daily > H4 > H1 > M15 > M5

Never allow a lower timeframe to override higher timeframe structure without confirmation.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l134--bbee2d94475b -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L134-L146 -->
# 11. Fair Value Gap (FVG)

Definition:
Three-candle imbalance leaving little traded area.

Agent logic:
Score increases if:
- Trend aligned
- Near structure
- Volume supports impulse

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l147--46f2f2ed9048 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L147-L160 -->
# 12. Premium / Discount

Use dealing range.

Upper half:
Premium.

Lower half:
Discount.

Prefer buying in discount and selling in premium when trend agrees.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l161--e226b1e6184e -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L161-L172 -->
# 13. Kill Zones

Highest activity:
- London Open
- London/New York overlap

Lower reliability:
Late US session
Holiday sessions

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l173--c8600b25fe0c -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L173-L184 -->
# 14. Auction Market Theory

Market alternates between:
- Balance
- Imbalance

Strategy:
Trade imbalance continuation.
Trade balance extremes only with confirmation.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l185--96363e8d83e2 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L185-L196 -->
# 15. Order Flow Concepts

Useful inputs:
- Footprint
- Delta
- CVD
- Absorption

Use as confirmation only.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l197--12fdf7e4ba4d -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L197-L214 -->
# 16. Institutional Confidence Model

Structure          25
Liquidity          20
Order Block        10
FVG                10
Volume             10
Macro              10
Trend              15

Score:
90-100 Exceptional
80-89 High
70-79 Tradable
<70 Reject

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l2--78636c2c9d69 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L2-L5 -->
# Institutional Market Concepts (Agent Edition)

> **v2 precedence:** This note is retained as useful legacy context. For executable definitions, use [Operational Market-Structure Definitions v2](operational_definitions.md). The v2 normative specification takes precedence over every conflicting or ambiguous definition, score, threshold, and output below; `schemas/*.schema.json` and `rules/v2/*.yaml` remain the highest authority.

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l215--993a91972264 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L215-L226 -->
# 17. Agent Output

{
 "market_phase":"trend|range|transition",
 "structure":"bullish|bearish|neutral",
 "bos":true,
 "choch":false,
 "liquidity_event":"buy_side|sell_side|none",
 "order_block":true,
 "fvg":true,
 "institutional_score":88
}

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l30--c805ca01b215 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L30-L47 -->
# 2. Break of Structure (BOS)

Definition:
Continuation break in the direction of the existing trend.

Bullish BOS:
Price closes above previous swing high.

Bearish BOS:
Price closes below previous swing low.

Preferred confirmation:
- Strong close
- Above-average volume
- ATR expansion

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l48--24691138c9bd -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L48-L57 -->
# 3. Change of Character (CHoCH)

Definition:
First structural indication that the current trend may be ending.

Agent rule:
Treat as an early warning, not an automatic reversal signal.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l58--23631caa56a1 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L58-L68 -->
# 4. Market Structure Shift (MSS)

Requirements:
- CHoCH
- Displacement candle
- Follow-through

Confidence increases if supported by macro and volume.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l6--23fd4e876c66 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L6-L12 -->
## Scope

This module describes institutional-style concepts frequently used by discretionary
traders. They should be treated as contextual tools, not universally validated laws.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l69--c07e1a130d2f -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L69-L81 -->
# 5. Liquidity

Types:
- Buy-side liquidity (above highs)
- Sell-side liquidity (below lows)

Common behavior:
Markets often trade through obvious highs/lows before reversing or continuing.

Do not assume every liquidity sweep causes reversal.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l82--0ca4ff6aefc2 -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L82-L92 -->
# 6. Liquidity Sweep

Characteristics:
- Fast move beyond swing
- Rejection or continuation

Confirmation:
Wait for close and subsequent structure.

---

---

<!-- chunk: knowledge-market_structure-institutional_market_concepts--l93--cc019a83d12f -->
<!-- source: knowledge/market_structure/institutional_market_concepts.md#L93-L101 -->
# 7. Equal Highs / Equal Lows

Interpretation:
Potential liquidity pools.

Higher probability when visible on H1 or higher.

---

---

<!-- chunk: knowledge-market_structure-operational_definitions--l1--2c13fb267c84 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L1-L4 -->
# Operational Market-Structure Definitions (v2)

**Status:** normative. **MUST**, **MUST NOT**, and **SHALL** are requirements. This document operationalizes signals consumed under `rules/v2/causality.yaml`, `data_quality.yaml`, and `scoring.yaml`; those machine-readable rules and the schemas prevail on conflict. Any unavailable mandatory input, unknown tick size, incomplete warm-up, or ambiguity produces `NO_TRADE` rather than an inferred value.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l18--ab8f1ea866dd -->
<!-- source: knowledge/market_structure/operational_definitions.md#L18-L23 -->
## 2. Causal pivot algorithm

Defaults are **left bars `L=2` and right bars `R=2`**. For candidate index `i`, a pivot high exists when `high[i]` is strictly greater than every high in `i-L..i-1` and greater than or equal to every high in `i+1..i+R`; ties on the right resolve to the earliest candidate. Pivot low is the inverse (`<` left, `<=` right). All `L+R+1` bars MUST be closed.

The pivot's price time is `close_time[i]`, but its **effective_at** is `close_time[i+R]`. It MUST NOT be used for any decision with `as_of < effective_at`. Store pivot type, price, candidate bar ID, all dependency IDs, `L`, `R`, and `effective_at`. Alternating same-type pivots collapse causally: retain the more extreme high/low; ties retain the earlier effective pivot. A higher high/lower low comparison requires separation greater than `eq_tol`; otherwise it is equal, not directional.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l24--901762633ba2 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L24-L33 -->
## 3. BOS, CHoCH, and MSS

Use the latest effective alternating pivot sequence on one declared timeframe. A break requires a closed bar to close beyond the reference pivot by at least `eps`; wick-only penetration is not a break.

- **Bullish BOS:** established bullish structure (latest classified legs include HL then HH) and `close >= prior effective swing high + eps`. Bearish BOS is symmetric below a prior swing low.
- **Bullish CHoCH:** established bearish structure (LH/LL) and first close `>= latest effective LH + eps`; bearish CHoCH is the inverse below the latest HL. CHoCH is a warning, not by itself a reversal trade.
- **MSS:** a CHoCH whose break bar is displacement and for which the next closed bar follows through: bullish `close_next > close_break`, bearish `close_next < close_break`, without closing back across the broken pivot. Thus MSS `effective_at` is the follow-through bar close.

Each event stores direction, reference pivot/bar, break bar, threshold, ATR, tick size, dependencies, and effective_at. Invalidation occurs if a later closed bar closes beyond the opposite pivot by `eps`; events never rewrite history.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l34--e2affa8d80c3 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L34-L39 -->
## 4. Liquidity sweep and equal levels

**Equal highs** are at least two effective pivot highs, no more than 20 closed bars apart pairwise, with `max(price)-min(price) <= eq_tol`; equal lows are symmetric. The level is their arithmetic mean rounded to tick size and becomes effective only when the last member pivot is effective. A cluster is invalidated by a qualifying close beyond it.

A bearish **liquidity sweep** of a high/reference level requires one closed bar with `high >= level + eps` and `close <= level - eps`; a bullish sweep of a low requires `low <= level - eps` and `close >= level + eps`. The rejection bar range MUST be at least `0.80 * ATR(14)`. The event is effective at that bar close. A close remaining beyond the level is continuation, not a sweep. Sweep direction describes expected reaction (bearish after highs, bullish after lows); it cannot assert reversal without later structure confirmation.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l40--9efaf04cdd53 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L40-L45 -->
## 5. Order blocks

A bullish **order block** is the full `[low, high]` of the last bearish closed candle among the three bars immediately before a bullish displacement bar that causes a valid bullish BOS/CHoCH. Bearish is symmetric. If none exists, no block. The block becomes effective with the break event, not at its historical candle.

Record origin and break dependencies. A first revisit is mitigation when price overlaps the zone by at least one tick. Invalidation is a closed bar `close <= low-eps` for bullish or `close >= high+eps` for bearish. After invalidation it cannot score; no hindsight replacement is allowed. An order block is a reaction zone, never guaranteed support/resistance.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l46--83b6a4083bc3 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L46-L51 -->
## 6. Fair value gap (FVG)

For three consecutive closed bars `(A,B,C)`, a bullish **fair value gap** exists when `low[C] - high[A] >= max(2*tick_size, 0.20*ATR(14)[B])`, B is bullish displacement, and the zone is `[high[A], low[C]]`. Bearish requires `low[A] - high[C]` by the same threshold and bearish B, zone `[high[C], low[A]]`. It is effective at C close.

Track remaining unfilled interval. A wick touching any part is partial fill; full mitigation occurs when price traverses the far boundary. Invalidation/full fill ends scoring. Source bars and ATR dependency MUST remain attached.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l5--98e99e2c0f9f -->
<!-- source: knowledge/market_structure/operational_definitions.md#L5-L17 -->
## 1. Common data and closed-bar-only contract

All calculations are per instrument and timeframe on canonical OHLC[V] bars ordered by `(close_time, bar_id)`. A consumed bar MUST have `is_closed == true` and `close_time <= as_of`. This is a **closed-bar-only** policy: no provisional pivot, intrabar break, repainting feature, or later revision may score. Prices are normalized to the instrument `tick_size`; comparisons use unrounded source prices, while thresholds are rounded up to a whole tick.

Default volatility is Wilder `ATR(14)` on the same timeframe, requiring the previous close and 14 true ranges after seed. Define:

- `eps = max(2 * tick_size, 0.10 * ATR(14))` (minimum meaningful break/rejection distance).
- `eq_tol = max(3 * tick_size, 0.10 * ATR(14))`.
- `body = abs(close-open)`, `range = high-low`, and `body_ratio = body/range` (zero if range is zero).
- A **displacement** bar has `range >= 1.50 * ATR(14)`, `body_ratio >= 0.70`, and closes in the upper 20% of its range when bullish or lower 20% when bearish.

Missing ATR, nonpositive tick size, duplicate/irregular ordering, or insufficient bars makes dependent features unavailable. If mandatory to a candidate, action is `NO_TRADE`.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l52--4eec893d0d82 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L52-L57 -->
## 7. Dealing range, premium, and discount

A **dealing range** is the interval between the latest opposite effective pivots that bound the current impulse, selected only after a BOS: bullish range = last effective swing low before the bullish BOS through the broken swing high; bearish is inverse. Both pivots and break MUST precede `as_of`. `range = high-low` MUST be at least `2.0*ATR(14)` or the range is unavailable.

Equilibrium is `(high+low)/2`; discount is `[low, equilibrium)`, premium is `(equilibrium, high]`, with equilibrium neutral. Invalidation occurs on a confirmed opposite CHoCH or when a newer BOS establishes a replacement range. Location is context only and MUST NOT override v2 risk, calendar, causality, or scoring gates.

---

<!-- chunk: knowledge-market_structure-operational_definitions--l58--b7f569c4e857 -->
<!-- source: knowledge/market_structure/operational_definitions.md#L58-L60 -->
## 8. Multi-timeframe and audit precedence

Each feature is computed independently per timeframe; lower-timeframe events never rewrite higher-timeframe state. A signal may claim higher-timeframe alignment only when both feature versions and dependency bars are available as of the decision. Every emitted signal follows `market_snapshot.schema.json`: `observed_at=effective_at`, `source_feed`, algorithm/version provenance, and all `bar_dependencies`. If this specification cannot classify an edge case deterministically, the feature is absent; if required, `NO_TRADE`.

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l1--f30597c5c593 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L1-L1 -->
# Knowledge_Base_Part_02

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l103--dfd415598c0f -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L103-L107 -->
## Evening Star
Three-candle bearish reversal.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l108--b8f277e6553d -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L108-L121 -->
## Doji
Meaning:
Balance.

Trade only when:
- Trend exists
- Located at key level
- Confirmed

Ignore:
- Random consolidations.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l122--a313af58a33f -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L122-L127 -->
## Dragonfly Doji
Bullish at support.
Needs confirmation.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l128--9be230a2f460 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L128-L133 -->
## Gravestone Doji
Bearish at resistance.
Needs confirmation.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l134--c55d5ddfa104 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L134-L139 -->
## Three White Soldiers
Trend continuation/reversal.
Reject if candles are excessively extended.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l140--d4f7d09d1087 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L140-L144 -->
## Three Black Crows
Bearish equivalent.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l145--0687c10f5ef3 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L145-L162 -->
# Universal Confirmation Matrix

Trend alignment +30
Support/Resistance +20
Volume +15
ATR expansion +10
Momentum divergence +10
Higher timeframe +15

Maximum score =100

>=85 Institutional quality
70-84 High quality
55-69 Moderate
<55 Ignore

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l163--0a9e55ffc956 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L163-L171 -->
# Pattern Priority

1 Market structure
2 Trend
3 Liquidity
4 Pattern
5 Indicators

Pattern never overrides structure.

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l19--5703040bd2a7 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L19-L39 -->
## Hammer
Type: Bullish reversal
Context: Downtrend
Reliability: Medium-High
Confirmation:
- Bullish close next candle
- Support
- Volume increase
Failure:
- Close below low
Entry: Break high
Stop: Below low
Exit:
- Resistance
- RR>=2
Reject:
- Sideways
- Low ATR

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l2--6e81f2246a46 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L2-L3 -->
# Candlestick Encyclopedia (Agent Edition)

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l4--0e656aff4c48 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L4-L18 -->
## Standard Schema
Every pattern:
- Type
- Context
- Reliability
- Confirmation
- Failure
- Entry
- Stop
- Exit
- Filters
- AI Score Factors

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l40--34b9cea30000 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L40-L46 -->
## Inverted Hammer
Context: Downtrend
Requires bullish confirmation.
Stronger with RSI divergence.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l47--aa9b3f3427d6 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L47-L52 -->
## Hanging Man
Context: Uptrend
Warning only until bearish confirmation.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l53--9b271081af6b -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L53-L63 -->
## Shooting Star
Context: Uptrend
Requirements:
- Long upper wick
- Small body
- Weak close
Confirmation:
- Next candle bearish

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l64--0293378b5a98 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L64-L74 -->
## Bullish Engulfing
Requirements:
- Existing decline
- Bullish body engulfs previous bearish body
Confidence increases:
- Support
- High volume
- HTF trend exhaustion

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l75--e04814242eac -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L75-L79 -->
## Bearish Engulfing
Mirror of bullish engulfing.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l80--cd621c74b345 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L80-L85 -->
## Harami
Represents volatility contraction.
Trade only with confirmation.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l86--d912a7969834 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L86-L91 -->
## Piercing Line
Bullish reversal after decline.
Second candle closes above midpoint of previous body.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l92--737b90e61483 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L92-L96 -->
## Dark Cloud Cover
Bearish equivalent of Piercing.

---

---

<!-- chunk: knowledge-patterns-candlestick_encyclopedia--l97--875372ad0414 -->
<!-- source: knowledge/patterns/candlestick_encyclopedia.md#L97-L102 -->
## Morning Star
Three-candle bullish reversal.
Best after extended decline.

---

---

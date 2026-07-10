## knowledge_base_part_01

Source: `Knowledge_Base_Part_01.md`

# Knowledge_Base_Part_01

## Trading Agent Core Foundations

This is an original AI-oriented knowledge base.

### Core principles

- Markets are probabilistic.
- Context is more important than patterns.
- Protect capital first.
- Higher timeframe dominates lower timeframe.
- Risk management has priority over prediction.

## Market regimes

### Trend
- HH/HL = bullish
- LH/LL = bearish
- Prefer pullbacks and continuation.

### Range
- Buy support.
- Sell resistance.
- Ignore middle of range.

### Expansion
- ATR increasing.
- Volume increasing.
- Breakout probability higher.

### Compression
- Expect false breakouts.
- Liquidity collection.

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

## Bullish Engulfing

Best at support after sustained decline.

Avoid in sideways markets.

## News filter

Avoid opening new trades around:
- CPI
- NFP
- FOMC
- Interest rate decisions

## Risk

Risk/trade <=1%
Daily loss <=2%
Three consecutive losses -> stop trading.

## Agent rule

IF trend
AND structure
AND confirmation
AND RR>=2

THEN create signal

ELSE no trade.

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

## knowledge_base_part_02

Source: `Knowledge_Base_Part_02.md`

# Knowledge_Base_Part_02
# Candlestick Encyclopedia (Agent Edition)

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

## Inverted Hammer
Context: Downtrend
Requires bullish confirmation.
Stronger with RSI divergence.

---

## Hanging Man
Context: Uptrend
Warning only until bearish confirmation.

---

## Shooting Star
Context: Uptrend
Requirements:
- Long upper wick
- Small body
- Weak close
Confirmation:
- Next candle bearish

---

## Bullish Engulfing
Requirements:
- Existing decline
- Bullish body engulfs previous bearish body
Confidence increases:
- Support
- High volume
- HTF trend exhaustion

---

## Bearish Engulfing
Mirror of bullish engulfing.

---

## Harami
Represents volatility contraction.
Trade only with confirmation.

---

## Piercing Line
Bullish reversal after decline.
Second candle closes above midpoint of previous body.

---

## Dark Cloud Cover
Bearish equivalent of Piercing.

---

## Morning Star
Three-candle bullish reversal.
Best after extended decline.

---

## Evening Star
Three-candle bearish reversal.

---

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

## Dragonfly Doji
Bullish at support.
Needs confirmation.

---

## Gravestone Doji
Bearish at resistance.
Needs confirmation.

---

## Three White Soldiers
Trend continuation/reversal.
Reject if candles are excessively extended.

---

## Three Black Crows
Bearish equivalent.

---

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

# Pattern Priority

1 Market structure
2 Trend
3 Liquidity
4 Pattern
5 Indicators

Pattern never overrides structure.

## knowledge_base_part_03

Source: `Knowledge_Base_Part_03.md`

# Knowledge_Base_Part_03
# Forex Macro Knowledge (Agent Edition)

## Objective
Transform macroeconomic information into machine-readable trading context.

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

# 2. Central Banks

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

## ECB (EUR)

Watch:
- Inflation
- Energy prices
- PMI
- Peripheral bond spreads

---

## Bank of England

Drivers:
- Wage growth
- Inflation
- Housing
- GDP

GBP highly sensitive to surprises.

---

## Bank of Japan

Drivers:
- Yield Curve Control
- Inflation
- Government intervention

JPY strengthens during global risk-off.

---

## SNB

CHF behaves as defensive currency.

---

## RBA

AUD influenced by:
- China
- Iron ore
- Commodities
- Global growth

---

## RBNZ

NZD influenced by:
- Dairy exports
- Commodity cycle
- China

---

## Bank of Canada

CAD strongest drivers:
- Oil
- BoC policy
- US economy

---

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

# 5. Correlations

Positive:
EURUSD ↔ GBPUSD

Negative:
EURUSD ↔ DXY

Oil ↑ -> CAD stronger

Gold ↑ often supports CHF and sometimes AUD.

Correlations are dynamic; validate regularly.

---

# 6. News Engine

Before Tier-1 news:
- Reduce exposure
- Avoid breakout entries

Immediately after:
- Wait for spread normalization
- Confirm direction with price

Never predict the release.

---

# 7. Volatility Regimes

Low ATR:
Favor mean reversion.

High ATR:
Favor trend continuation.

ATR expansion after compression:
Highest opportunity.

---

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

# 9. Agent Rules

IF macro bias aligns with technical bias
AND session is London or NY overlap
AND no imminent Tier-1 release
THEN allow execution.

Else reduce confidence.

## knowledge_base_part_04

Source: `Knowledge_Base_Part_04.md`

# Knowledge_Base_Part_04
# Trade Execution & Risk Management (Agent Edition)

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

# 5. Trade Management

After +1R:
- Consider moving stop to break-even only if structure supports it.

After +2R:
- Partial profit optional (25–50%).

Never:
- Close winners solely due to fear.
- Hold losers hoping for recovery.

---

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

# 11. Post-Trade Review

For every trade:
- Was the setup valid?
- Was execution according to plan?
- Was risk respected?
- Did macro context agree?
- What can be improved?

Store review with the trade record.

---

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

## knowledge_base_part_05

Source: `Knowledge_Base_Part_05.md`

# Knowledge_Base_Part_05
# Quantitative Filters & Multi-Factor Signal Model (Agent Edition)

## Purpose

This module defines quantitative filters that increase or decrease confidence
in a trading setup. Indicators never generate trades by themselves; they
validate or invalidate a setup identified from market structure.

---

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

# 5. RSI

Do not use RSI alone.

Preferred uses:
- Bullish divergence
- Bearish divergence
- Trend pullbacks

Ignore simple overbought/oversold signals in strong trends.

---

# 6. MACD

Valid uses:
- Momentum confirmation
- Trend continuation
- Divergence

Reject:
Blind crossover trades.

---

# 7. VWAP

Above VWAP:
Institutional buying pressure.

Below VWAP:
Institutional selling pressure.

Strongest:
Retest of VWAP after breakout.

---

# 8. Volume Analysis

Volume Expansion
Confirms breakouts.

Volume Contraction
Suggests weak participation.

High volume rejection candle:
Important reversal candidate.

---

# 9. Volume Profile

Key Areas:
- HVN (High Volume Node)
- LVN (Low Volume Node)
- Point of Control (POC)

Agent Rules:
Trade reactions at HVN.
Expect acceleration through LVN.

---

# 10. Cumulative Volume Delta (CVD)

Positive CVD:
Aggressive buyers.

Negative CVD:
Aggressive sellers.

Divergence between price and CVD increases reversal probability.

---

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

## knowledge_base_part_06

Source: `Knowledge_Base_Part_06.md`

# Knowledge_Base_Part_06
# Institutional Market Concepts (Agent Edition)

## Scope

This module describes institutional-style concepts frequently used by discretionary
traders. They should be treated as contextual tools, not universally validated laws.

---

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

# 3. Change of Character (CHoCH)

Definition:
First structural indication that the current trend may be ending.

Agent rule:
Treat as an early warning, not an automatic reversal signal.

---

# 4. Market Structure Shift (MSS)

Requirements:
- CHoCH
- Displacement candle
- Follow-through

Confidence increases if supported by macro and volume.

---

# 5. Liquidity

Types:
- Buy-side liquidity (above highs)
- Sell-side liquidity (below lows)

Common behavior:
Markets often trade through obvious highs/lows before reversing or continuing.

Do not assume every liquidity sweep causes reversal.

---

# 6. Liquidity Sweep

Characteristics:
- Fast move beyond swing
- Rejection or continuation

Confirmation:
Wait for close and subsequent structure.

---

# 7. Equal Highs / Equal Lows

Interpretation:
Potential liquidity pools.

Higher probability when visible on H1 or higher.

---

# 8. Order Blocks

Definition:
Area preceding impulsive displacement.

Requirements:
- Clear imbalance
- Structural break
- Strong follow-through

Treat as potential reaction zones, not guaranteed support/resistance.

---

# 9. Breaker Blocks

Former order block invalidated and later reused.

Use only after confirmed structural change.

---

# 10. Mitigation Blocks

Possible institutional re-entry areas after impulse.

Require:
- Trend alignment
- Confirmation candle

---

# 11. Fair Value Gap (FVG)

Definition:
Three-candle imbalance leaving little traded area.

Agent logic:
Score increases if:
- Trend aligned
- Near structure
- Volume supports impulse

---

# 12. Premium / Discount

Use dealing range.

Upper half:
Premium.

Lower half:
Discount.

Prefer buying in discount and selling in premium when trend agrees.

---

# 13. Kill Zones

Highest activity:
- London Open
- London/New York overlap

Lower reliability:
Late US session
Holiday sessions

---

# 14. Auction Market Theory

Market alternates between:
- Balance
- Imbalance

Strategy:
Trade imbalance continuation.
Trade balance extremes only with confirmation.

---

# 15. Order Flow Concepts

Useful inputs:
- Footprint
- Delta
- CVD
- Absorption

Use as confirmation only.

---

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

## knowledge_base_part_07

Source: `Knowledge_Base_Part_07.md`

# Knowledge_Base_Part_07
# Agent Rule Engine (IF → THEN)

## Purpose
This module converts previous knowledge into deterministic decision rules.

---

# Rule Evaluation Order

1. Safety
2. Macro
3. Higher Timeframe
4. Market Structure
5. Liquidity
6. Setup
7. Confirmation
8. Risk
9. Execution

If any mandatory stage fails → NO_TRADE.

---

# Safety Rules

IF daily_loss >= 2%
THEN NO_TRADE

IF weekly_loss >= 5%
THEN NO_TRADE

IF spread > configured_limit
THEN NO_TRADE

IF market_closed
THEN NO_TRADE

IF liquidity == "very_low"
THEN NO_TRADE

---

# Macro Rules

IF Tier1_news_within <= 15 minutes
THEN NO_TRADE

IF macro_bias == technical_bias
THEN macro_score += 10

IF central_bank_event_active
THEN reduce_position_size = 50%

---

# Trend Rules

IF Weekly == Bullish
AND Daily == Bullish
AND H4 == Bullish

THEN trend_bias = BUY

IF Weekly == Bearish
AND Daily == Bearish
AND H4 == Bearish

THEN trend_bias = SELL

Else trend_bias = NEUTRAL

---

# Structure Rules

IF BOS == TRUE
AND trend_bias == BUY

THEN continuation_probability += 15

IF CHoCH == TRUE
AND displacement == TRUE

THEN reversal_watch = TRUE

---

# Liquidity Rules

IF buy_side_liquidity_swept
AND bearish_confirmation

THEN sell_setup_score += 15

IF sell_side_liquidity_swept
AND bullish_confirmation

THEN buy_setup_score += 15

---

# Pattern Rules

IF Hammer
AND downtrend
AND support
AND volume_above_average

THEN setup_score += 20

IF Bullish_Engulfing
AND HTF_support

THEN setup_score += 20

IF Doji
WITHOUT confirmation

THEN reject_pattern

---

# Quant Filters

IF EMA_alignment
THEN score += 10

IF ADX > 25
THEN trend_strength += 10

IF ATR_expanding
THEN breakout_probability += 5

IF RSI_divergence
THEN reversal_probability += 10

IF VWAP_supports_direction
THEN score += 5

---

# Risk Rules

IF RR < 2
THEN NO_TRADE

IF stop_inside_noise
THEN NO_TRADE

IF risk_percent > 1
THEN NO_TRADE

---

# Execution Rules

IF total_score >= 90
THEN
 quality = ELITE
 risk = 1.0%

IF total_score >= 80
THEN
 quality = HIGH
 risk = 0.75%

IF total_score >= 70
THEN
 quality = MEDIUM
 risk = 0.50%

IF total_score < 70
THEN NO_TRADE

---

# Agent Output

{
 "decision":"BUY|SELL|NO_TRADE",
 "quality":"elite|high|medium|reject",
 "confidence":0,
 "trend":"bullish|bearish|neutral",
 "macro":"bullish|bearish|neutral",
 "pattern":"",
 "risk_percent":0.5,
 "entry":0,
 "stop":0,
 "targets":[],
 "reasons":[],
 "warnings":[]
}

---

# Explainability

For every decision store:
- Passed rules
- Failed rules
- Final score
- Confidence
- Risk
- Timestamp
- Market regime

The agent must always be able to explain why a trade was accepted or rejected.

## knowledge_base_part_08

Source: `Knowledge_Base_Part_08.md`

# Knowledge_Base_Part_08
# Trading Knowledge Graph (Agent Edition)

## Purpose

Represent trading concepts as a graph instead of isolated rules.
Each node contains attributes and weighted relationships.

---

# Node Types

Market
Trend
Structure
Liquidity
Pattern
Indicator
Macro
Risk
Execution
Position
Outcome

---

# Core Graph

Market
 ├── Trend
 │    ├── Bullish
 │    ├── Bearish
 │    └── Range
 │
 ├── Structure
 │    ├── HH
 │    ├── HL
 │    ├── LH
 │    ├── LL
 │    ├── BOS
 │    ├── CHoCH
 │    └── MSS
 │
 ├── Liquidity
 │    ├── Buy Side
 │    ├── Sell Side
 │    ├── Sweep
 │    ├── Equal High
 │    └── Equal Low
 │
 ├── Pattern
 │    ├── Hammer
 │    ├── Engulfing
 │    ├── Morning Star
 │    ├── Doji
 │    └── Shooting Star
 │
 ├── Quant
 │    ├── EMA
 │    ├── ATR
 │    ├── ADX
 │    ├── RSI
 │    ├── MACD
 │    ├── VWAP
 │    ├── Volume
 │    └── Volume Profile
 │
 └── Macro
      ├── Rates
      ├── CPI
      ├── NFP
      ├── GDP
      └── Central Bank

---

# Relationship Types

CONFIRMS
WEAKENS
INVALIDATES
REQUIRES
PRECEDES
FOLLOWS
INCREASES_PROBABILITY
DECREASES_PROBABILITY

---

# Example Edges

Hammer
REQUIRES
Downtrend

Hammer
CONFIRMS
Bullish Reversal

Hammer
INCREASES_PROBABILITY
Only if Support exists

Doji
REQUIRES
Confirmation

BOS
FOLLOWS
Trend

CHoCH
PRECEDES
Possible reversal

Liquidity Sweep
PRECEDES
Either continuation or reversal
depending on confirmation

EMA200
CONFIRMS
Institutional trend

ATR Expansion
CONFIRMS
Breakout quality

VWAP
CONFIRMS
Institutional participation

---

# Confidence Propagation

Primary Context
Weight 1.00

Trend
0.90

Structure
0.85

Liquidity
0.80

Macro
0.75

Volume
0.70

Pattern
0.60

Oscillators
0.40

Never allow a lower-weight node to override a higher-weight node.

---

# Agent Traversal

Input
 ↓
Macro
 ↓
Trend
 ↓
Structure
 ↓
Liquidity
 ↓
Pattern
 ↓
Confirmation
 ↓
Risk
 ↓
Decision

Traversal stops immediately if any mandatory node returns INVALID.

---

# Graph JSON Schema

{
 "node":"",
 "type":"",
 "attributes":{},
 "edges":[
   {
    "target":"",
    "relation":"",
    "weight":0.0
   }
 ]
}

---

# Explainability Graph

Every decision stores:

Root Cause
Supporting Nodes
Rejected Nodes
Confidence Contribution
Final Decision

This enables deterministic reasoning and post-trade audit.

---

# Future Expansion

Additional node families:

Options
Futures
Seasonality
Cross-asset Correlations
Sentiment
Machine Learning Models
Portfolio Risk
Execution Algorithms
Broker Constraints

## knowledge_base_part_09

Source: `Knowledge_Base_Part_09.md`

# Knowledge_Base_Part_09
# Canonical JSON & YAML Objects

## Purpose
Define portable schemas for storage in RAG, vector databases and agent memory.

---

# Pattern Object

```json
{
  "id":"hammer",
  "category":"candlestick",
  "direction":"bullish",
  "context":["downtrend","support"],
  "requirements":[
    "small_body",
    "lower_shadow>=2x_body"
  ],
  "confirmations":[
    "bullish_next_candle",
    "high_volume",
    "ema_alignment"
  ],
  "invalidators":[
    "sideways_market",
    "major_resistance"
  ],
  "entry":"break_high",
  "stop":"below_low",
  "targets":["rr>=2","next_resistance"],
  "base_confidence":0.68
}
```

---

# Indicator Object

```json
{
 "id":"ema200",
 "type":"trend",
 "role":"confirmation",
 "bullish":"price_above",
 "bearish":"price_below",
 "weight":0.90
}
```

---

# Macro Event Object

```json
{
 "event":"FOMC",
 "priority":1,
 "affected":["USD"],
 "before_action":"avoid_new_positions",
 "after_action":"wait_confirmation"
}
```

---

# Trade Setup Object

```json
{
 "instrument":"EURUSD",
 "timeframe":"H1",
 "trend":"bullish",
 "structure":"HH_HL",
 "pattern":"hammer",
 "macro":"bullish",
 "score":88,
 "decision":"BUY"
}
```

---

# Risk Object

```json
{
 "risk_percent":0.5,
 "max_daily_loss":2,
 "max_weekly_loss":5,
 "minimum_rr":2
}
```

---

# Knowledge Node

```yaml
id: hammer
type: pattern
parents:
 - bullish_reversal
requires:
 - downtrend
 - support
confirms:
 - reversal
weight: 0.68
```

---

# Agent Memory Record

```json
{
 "timestamp":"",
 "market_regime":"",
 "decision":"",
 "confidence":0,
 "rules_passed":[],
 "rules_failed":[],
 "outcome":""
}
```

---

# RAG Chunk Metadata

```json
{
 "chunk_id":"",
 "topic":"candlestick",
 "entities":["hammer","support"],
 "keywords":["bullish","reversal"],
 "priority":1
}
```

---

# Portfolio State

```json
{
 "equity":100000,
 "daily_loss":0.4,
 "weekly_loss":1.1,
 "open_risk":1.5,
 "allow_new_trade":true
}
```

---

# Unified Agent Output

```json
{
 "decision":"BUY|SELL|NO_TRADE",
 "confidence":91,
 "quality":"elite",
 "position_size":0.75,
 "entry":0,
 "stop_loss":0,
 "targets":[0,0],
 "risk_reward":2.8,
 "supporting_evidence":[],
 "warnings":[],
 "explanation":""
}
```

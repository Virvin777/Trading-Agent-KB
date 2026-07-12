# Knowledge_Base_Part_05
# Quantitative Filters & Multi-Factor Signal Model (Agent Edition)

> **v2 precedence:** This note remains non-normative background. For reproducible calculations, source/timezone/warm-up rules, and availability handling, use [Indicator Specification v2](indicator_specification.md). The v2 normative specification takes precedence over conflicting defaults, composite scores, sizing, and outputs below; `schemas/*.schema.json` and `rules/v2/*.yaml` remain authoritative.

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

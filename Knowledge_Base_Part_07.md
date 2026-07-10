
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

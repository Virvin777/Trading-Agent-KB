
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

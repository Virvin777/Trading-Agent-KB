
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

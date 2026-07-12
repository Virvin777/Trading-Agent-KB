# Knowledge_Base_Part_06
# Institutional Market Concepts (Agent Edition)

> **v2 precedence:** This note is retained as useful legacy context. For executable definitions, use [Operational Market-Structure Definitions v2](operational_definitions.md). The v2 normative specification takes precedence over every conflicting or ambiguous definition, score, threshold, and output below; `schemas/*.schema.json` and `rules/v2/*.yaml` remain the highest authority.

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

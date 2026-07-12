# Knowledge_Base_Part_03
# Forex Macro Knowledge (Agent Edition)

> **v2 precedence:** This note is preserved as qualitative legacy context. For point-in-time providers, event vintages, surprise/decay, dynamic regimes, currency scores, and pair differentials, use [Live Macro Model v2](live_macro_model.md). The v2 normative specification takes precedence over conflicting heuristics, scores, sessions, and actions below; `schemas/*.schema.json` and `rules/v2/*.yaml` remain authoritative.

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

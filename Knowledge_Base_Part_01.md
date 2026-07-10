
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

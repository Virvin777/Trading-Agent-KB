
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

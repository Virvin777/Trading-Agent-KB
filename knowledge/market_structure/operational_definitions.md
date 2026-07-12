# Operational Market-Structure Definitions (v2)

**Status:** normative. **MUST**, **MUST NOT**, and **SHALL** are requirements. This document operationalizes signals consumed under `rules/v2/causality.yaml`, `data_quality.yaml`, and `scoring.yaml`; those machine-readable rules and the schemas prevail on conflict. Any unavailable mandatory input, unknown tick size, incomplete warm-up, or ambiguity produces `NO_TRADE` rather than an inferred value.

## 1. Common data and closed-bar-only contract

All calculations are per instrument and timeframe on canonical OHLC[V] bars ordered by `(close_time, bar_id)`. A consumed bar MUST have `is_closed == true` and `close_time <= as_of`. This is a **closed-bar-only** policy: no provisional pivot, intrabar break, repainting feature, or later revision may score. Prices are normalized to the instrument `tick_size`; comparisons use unrounded source prices, while thresholds are rounded up to a whole tick.

Default volatility is Wilder `ATR(14)` on the same timeframe, requiring the previous close and 14 true ranges after seed. Define:

- `eps = max(2 * tick_size, 0.10 * ATR(14))` (minimum meaningful break/rejection distance).
- `eq_tol = max(3 * tick_size, 0.10 * ATR(14))`.
- `body = abs(close-open)`, `range = high-low`, and `body_ratio = body/range` (zero if range is zero).
- A **displacement** bar has `range >= 1.50 * ATR(14)`, `body_ratio >= 0.70`, and closes in the upper 20% of its range when bullish or lower 20% when bearish.

Missing ATR, nonpositive tick size, duplicate/irregular ordering, or insufficient bars makes dependent features unavailable. If mandatory to a candidate, action is `NO_TRADE`.

## 2. Causal pivot algorithm

Defaults are **left bars `L=2` and right bars `R=2`**. For candidate index `i`, a pivot high exists when `high[i]` is strictly greater than every high in `i-L..i-1` and greater than or equal to every high in `i+1..i+R`; ties on the right resolve to the earliest candidate. Pivot low is the inverse (`<` left, `<=` right). All `L+R+1` bars MUST be closed.

The pivot's price time is `close_time[i]`, but its **effective_at** is `close_time[i+R]`. It MUST NOT be used for any decision with `as_of < effective_at`. Store pivot type, price, candidate bar ID, all dependency IDs, `L`, `R`, and `effective_at`. Alternating same-type pivots collapse causally: retain the more extreme high/low; ties retain the earlier effective pivot. A higher high/lower low comparison requires separation greater than `eq_tol`; otherwise it is equal, not directional.

## 3. BOS, CHoCH, and MSS

Use the latest effective alternating pivot sequence on one declared timeframe. A break requires a closed bar to close beyond the reference pivot by at least `eps`; wick-only penetration is not a break.

- **Bullish BOS:** established bullish structure (latest classified legs include HL then HH) and `close >= prior effective swing high + eps`. Bearish BOS is symmetric below a prior swing low.
- **Bullish CHoCH:** established bearish structure (LH/LL) and first close `>= latest effective LH + eps`; bearish CHoCH is the inverse below the latest HL. CHoCH is a warning, not by itself a reversal trade.
- **MSS:** a CHoCH whose break bar is displacement and for which the next closed bar follows through: bullish `close_next > close_break`, bearish `close_next < close_break`, without closing back across the broken pivot. Thus MSS `effective_at` is the follow-through bar close.

Each event stores direction, reference pivot/bar, break bar, threshold, ATR, tick size, dependencies, and effective_at. Invalidation occurs if a later closed bar closes beyond the opposite pivot by `eps`; events never rewrite history.

## 4. Liquidity sweep and equal levels

**Equal highs** are at least two effective pivot highs, no more than 20 closed bars apart pairwise, with `max(price)-min(price) <= eq_tol`; equal lows are symmetric. The level is their arithmetic mean rounded to tick size and becomes effective only when the last member pivot is effective. A cluster is invalidated by a qualifying close beyond it.

A bearish **liquidity sweep** of a high/reference level requires one closed bar with `high >= level + eps` and `close <= level - eps`; a bullish sweep of a low requires `low <= level - eps` and `close >= level + eps`. The rejection bar range MUST be at least `0.80 * ATR(14)`. The event is effective at that bar close. A close remaining beyond the level is continuation, not a sweep. Sweep direction describes expected reaction (bearish after highs, bullish after lows); it cannot assert reversal without later structure confirmation.

## 5. Order blocks

A bullish **order block** is the full `[low, high]` of the last bearish closed candle among the three bars immediately before a bullish displacement bar that causes a valid bullish BOS/CHoCH. Bearish is symmetric. If none exists, no block. The block becomes effective with the break event, not at its historical candle.

Record origin and break dependencies. A first revisit is mitigation when price overlaps the zone by at least one tick. Invalidation is a closed bar `close <= low-eps` for bullish or `close >= high+eps` for bearish. After invalidation it cannot score; no hindsight replacement is allowed. An order block is a reaction zone, never guaranteed support/resistance.

## 6. Fair value gap (FVG)

For three consecutive closed bars `(A,B,C)`, a bullish **fair value gap** exists when `low[C] - high[A] >= max(2*tick_size, 0.20*ATR(14)[B])`, B is bullish displacement, and the zone is `[high[A], low[C]]`. Bearish requires `low[A] - high[C]` by the same threshold and bearish B, zone `[high[C], low[A]]`. It is effective at C close.

Track remaining unfilled interval. A wick touching any part is partial fill; full mitigation occurs when price traverses the far boundary. Invalidation/full fill ends scoring. Source bars and ATR dependency MUST remain attached.

## 7. Dealing range, premium, and discount

A **dealing range** is the interval between the latest opposite effective pivots that bound the current impulse, selected only after a BOS: bullish range = last effective swing low before the bullish BOS through the broken swing high; bearish is inverse. Both pivots and break MUST precede `as_of`. `range = high-low` MUST be at least `2.0*ATR(14)` or the range is unavailable.

Equilibrium is `(high+low)/2`; discount is `[low, equilibrium)`, premium is `(equilibrium, high]`, with equilibrium neutral. Invalidation occurs on a confirmed opposite CHoCH or when a newer BOS establishes a replacement range. Location is context only and MUST NOT override v2 risk, calendar, causality, or scoring gates.

## 8. Multi-timeframe and audit precedence

Each feature is computed independently per timeframe; lower-timeframe events never rewrite higher-timeframe state. A signal may claim higher-timeframe alignment only when both feature versions and dependency bars are available as of the decision. Every emitted signal follows `market_snapshot.schema.json`: `observed_at=effective_at`, `source_feed`, algorithm/version provenance, and all `bar_dependencies`. If this specification cannot classify an edge case deterministically, the feature is absent; if required, `NO_TRADE`.

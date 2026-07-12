# Validation and calibration

## Scope and prohibition on performance claims

`trading_agent.backtest` is a small deterministic **offline validation harness** for
checking explicit trade plans. It is not a strategy, optimizer, execution simulator,
or source of live signals. The synthetic prices and outcomes in
`tests/test_backtest.py` are labeled **SYNTHETIC TEST FIXTURES ONLY**. They test
arithmetic and edge cases; they are not observations, evidence of profitability, or
an estimate of future performance.

Do not make a performance, profitability, robustness, or calibration claim from the
synthetic fixtures, the knowledge base, or a successful test run. Such claims require
accepted external historical data, documented methodology, out-of-sample results,
and uncertainty analysis. Target-first OHLC results are sensitivity analysis only and
must never be presented as the primary result.

## Execution contract

The harness accepts strictly increasing, unique, closed OHLC bars and explicit
`TradePlan` records. Every entry time must identify a supplied closed bar and must be
at or after `signal_effective_time`; violations fail closed. BUY plans require
`stop < entry < target`, SELL plans require `target < entry < stop`. Ordered partial
exits must lie strictly between entry and final target, and their fractions must total
less than one.

A plan is entered on its declared closed-bar timestamp. A gap through the intended
entry receives the adverse opening price rather than a stale favorable price. Stops
and targets crossed at an opening gap fill at the open. Because OHLC data gives no
intrabar path, a bar touching both an adverse stop and any favorable exit defaults to
`stop_first`. `target_first` is configurable solely to expose sensitivity to that
unknown path, and reports are marked `sensitivity_only=True`.

Spread is charged as half-spread on each side, slippage is adverse on every fill, and
commission is charged per unit on entry and exit. Partial fills are costed separately.
A remaining position exits at the close of its timeout bar or the final available bar.
Results include fill records, net P&L, net R against nominal initial stop risk, and
price-path MAE/MFE in R. Report summaries include the cumulative net-R equity curve,
expectancy, win rate, profit factor, peak-to-trough maximum drawdown, and trade count.
These metrics are descriptive outputs of the supplied sample, not claims.

## Calibration and walk-forward validation

`brier_score(probabilities, outcomes)` computes mean squared error for binary
outcomes. `calibration_buckets(..., bins=N)` creates equal-width non-empty reliability
buckets and reports each bucket's bounds, mean forecast, observed rate, and sample
count. Both reject unequal lengths, non-binary outcomes, empty samples, non-finite
values, and probabilities outside `[0, 1]`. Always report bucket counts: sparse bins
cannot support a calibration conclusion.

`walk_forward_splits` returns expanding chronological training ranges followed by
non-overlapping test ranges. It enforces positive train/test/step sizes, a minimum
training sample count, and at least one complete split. Fit every threshold or model
only on that split's training range. Freeze it before evaluating the subsequent test
range. Never shuffle time series, select parameters on a test range, or merge test
results while hiding failed folds. If labels have overlapping horizons, add an
appropriate embargo/purge before use; the basic helper does not infer label horizons.

## External historical data acceptance criteria

Before data can support external validation, preserve a read-only raw copy and a
versioned data manifest. At minimum record and verify:

1. vendor, dataset/product, retrieval date, license, timezone, timestamp convention,
   symbol mapping, contract specification, and immutable file hashes;
2. instrument, venue, quote currency, tick size, trading calendar, session boundaries,
   daylight-saving treatment, and bar timeframe;
3. whether prices are bid, ask, midpoint, or trade prices; spread source and units;
   commission, slippage, financing, borrow, rollover, and contract-roll assumptions;
4. chronological uniqueness, monotonic timestamps, OHLC consistency, closed-bar
   status, missing intervals, duplicates, corrections, outliers, zero-volume bars,
   corporate actions, futures rolls, and survivorship/delisting coverage;
5. exact signal effective-time convention and proof that every feature, calendar item,
   revised macro release, and label was available at that time (point-in-time data,
   not the latest revised value);
6. sample start/end, exclusions with reasons, train/validation/test boundaries,
   embargoes, and enough observations and events for every reported subgroup; and
7. reconciliation of a sample against an independent source plus documented handling
   of every failed quality check. Data that fails checks is rejected or quarantined,
   never silently repaired.

## Required reporting

Every result must identify dataset version/hash, code version, all execution costs,
ambiguity policy, split design, sample count, trade count, uncertainty/error bars, and
all attempted variants. Report metrics separately by **instrument**, **timeframe**, and
predefined **market regime** (including the regime definition and sample count), as
well as aggregate results. Include periods of no signals and failed folds. Avoid
post-hoc favorable regime labels and disclose multiple testing and parameter searches.

For multi-instrument or concurrent signals, trade-level summaries are insufficient.
Perform portfolio analysis on synchronized return/risk series: report dynamic and
stress-period correlations, common currency/sector/macro-factor exposures, clustered
and correlated open risk, concentration, liquidity/capacity assumptions, and
portfolio drawdown. Correlation must be estimated only from information available in
the relevant training window and reassessed across regimes; a single full-sample
correlation matrix is not adequate.

## Offline checks

```sh
python3 -m pytest -q tests/test_backtest.py
python3 -m pytest -q
python3 scripts/build_kb.py --check
python3 scripts/validate_kb.py
```

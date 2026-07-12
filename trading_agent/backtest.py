"""Small deterministic, causal and cost-aware offline validation harness.

This module evaluates already-created trade plans.  It deliberately contains no
signal generation, parameter search, market-data download, or performance claim.
OHLC bars cannot reveal the intrabar path; ambiguous bars therefore use the
conservative stop-first policy unless target-first is explicitly requested as a
sensitivity analysis. A limit/stop order reached intrabar receives no exit or
MAE/MFE evaluation until the next bar because the entry-bar path is unknowable.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import inf, isfinite
from typing import Any, Iterable, List, Sequence, Tuple


@dataclass(frozen=True)
class Bar:
    timestamp: Any
    open: float
    high: float
    low: float
    close: float
    closed: bool = True
    close_time: Any = None

    def __post_init__(self) -> None:
        if self.close_time is None:
            object.__setattr__(self, "close_time", self.timestamp)
        if self.close_time < self.timestamp:
            raise ValueError("bar close_time must not precede open_time")
        prices = (self.open, self.high, self.low, self.close)
        if not all(isfinite(value) for value in prices):
            raise ValueError("bar prices must be finite")
        if self.low > min(self.open, self.close) or self.high < max(self.open, self.close) or self.low > self.high:
            raise ValueError("bar OHLC geometry is invalid")

    @property
    def open_time(self) -> Any:
        return self.timestamp


@dataclass(frozen=True)
class PartialExit:
    price: float
    fraction: float

    def __post_init__(self) -> None:
        if not isfinite(self.price) or not isfinite(self.fraction):
            raise ValueError("partial exit values must be finite")
        if not 0 < self.fraction < 1:
            raise ValueError("partial exit fraction must be between 0 and 1")


@dataclass(frozen=True)
class TradePlan:
    direction: str
    signal_effective_time: Any
    entry_time: Any
    entry: float
    stop: float
    target: float
    quantity: float = 1.0
    partial_exits: Tuple[PartialExit, ...] = ()
    timeout_bars: int | None = None
    order_type: str = "market"

    def __post_init__(self) -> None:
        object.__setattr__(self, "direction", self.direction.upper())
        object.__setattr__(self, "partial_exits", tuple(self.partial_exits))
        if self.direction not in {"BUY", "SELL"}:
            raise ValueError("direction must be BUY or SELL")
        if self.order_type not in {"market", "limit", "stop"}:
            raise ValueError("order_type must be market, limit, or stop")
        if not all(isfinite(value) for value in (self.entry, self.stop, self.target, self.quantity)):
            raise ValueError("trade prices and quantity must be finite")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.direction == "BUY" and not self.stop < self.entry < self.target:
            raise ValueError("BUY geometry requires stop < entry < target")
        if self.direction == "SELL" and not self.target < self.entry < self.stop:
            raise ValueError("SELL geometry requires target < entry < stop")
        if self.timeout_bars is not None and self.timeout_bars < 1:
            raise ValueError("timeout_bars must be positive")
        total = sum(item.fraction for item in self.partial_exits)
        if total >= 1:
            raise ValueError("partial exit fractions must total less than 1")
        prices = [item.price for item in self.partial_exits]
        if self.direction == "BUY":
            valid = all(self.entry < price < self.target for price in prices) and prices == sorted(prices)
        else:
            valid = all(self.target < price < self.entry for price in prices) and prices == sorted(prices, reverse=True)
        if not valid:
            raise ValueError("partial exits must be ordered between entry and target")


@dataclass(frozen=True)
class Costs:
    """Execution costs in price units, plus commission per unit per fill side."""

    spread: float = 0.0
    slippage: float = 0.0
    commission_per_unit: float = 0.0

    def __post_init__(self) -> None:
        if not all(isfinite(value) and value >= 0 for value in (self.spread, self.slippage, self.commission_per_unit)):
            raise ValueError("costs must be finite and non-negative")


@dataclass(frozen=True)
class BacktestConfig:
    ambiguity_policy: str = "stop_first"
    costs: Costs = field(default_factory=Costs)

    def __post_init__(self) -> None:
        if self.ambiguity_policy not in {"stop_first", "target_first"}:
            raise ValueError("ambiguity_policy must be stop_first or target_first")


@dataclass(frozen=True)
class ExitFill:
    timestamp: Any
    price: float
    quantity: float
    reason: str


@dataclass(frozen=True)
class TradeResult:
    direction: str
    entry_time: Any
    entry_price: float
    exit_time: Any
    exit_price: float
    exit_reason: str
    quantity: float
    exits: Tuple[ExitFill, ...]
    net_pnl: float
    net_r: float
    mae_r: float
    mfe_r: float


@dataclass(frozen=True)
class BacktestReport:
    trades: Tuple[TradeResult, ...]
    equity_curve: Tuple[float, ...]
    expectancy_r: float
    win_rate: float
    profit_factor: float
    max_drawdown_r: float
    sensitivity_only: bool = False
    unfilled: Tuple["UnfilledOutcome", ...] = ()

    @property
    def trade_count(self) -> int:
        return len(self.trades)

    @property
    def unfilled_count(self) -> int:
        return len(self.unfilled)


@dataclass(frozen=True)
class UnfilledOutcome:
    direction: str
    entry_time: Any
    order_type: str
    reason: str = "order_not_reached"


@dataclass(frozen=True)
class CalibrationBucket:
    lower: float
    upper: float
    count: int
    mean_probability: float
    observed_rate: float


def _validate_bars(bars: Sequence[Bar]) -> None:
    for index, bar in enumerate(bars):
        if not bar.closed:
            raise ValueError("all execution bars must be closed")
        if index and not bars[index - 1].timestamp < bar.timestamp:
            raise ValueError("bar timestamps must be strictly increasing")


def _adverse_fill(price: float, direction: str, entering: bool, costs: Costs) -> float:
    # Half the spread on each side means one full spread per round trip.
    offset = costs.spread / 2 + costs.slippage
    sign = 1 if direction == "BUY" else -1
    return price + sign * offset if entering else price - sign * offset


@dataclass(frozen=True)
class _EntryFill:
    price: float
    at_open: bool


def _entry_fill(plan: TradePlan, bar: Bar) -> _EntryFill | None:
    """Return the available price and whether the fill occurs at bar open."""
    if plan.order_type == "market":
        return _EntryFill(bar.open, True)
    if plan.order_type == "limit":
        if plan.direction == "BUY":
            return _EntryFill(bar.open, True) if bar.open <= plan.entry else (_EntryFill(plan.entry, False) if bar.low <= plan.entry else None)
        return _EntryFill(bar.open, True) if bar.open >= plan.entry else (_EntryFill(plan.entry, False) if bar.high >= plan.entry else None)
    if plan.direction == "BUY":
        return _EntryFill(bar.open, True) if bar.open >= plan.entry else (_EntryFill(plan.entry, False) if bar.high >= plan.entry else None)
    return _EntryFill(bar.open, True) if bar.open <= plan.entry else (_EntryFill(plan.entry, False) if bar.low <= plan.entry else None)


def _level_hit(bar: Bar, level: float) -> bool:
    return bar.low <= level <= bar.high


def _stop_gap(plan: TradePlan, bar: Bar) -> bool:
    return bar.open <= plan.stop if plan.direction == "BUY" else bar.open >= plan.stop


def _target_gap(plan: TradePlan, bar: Bar) -> bool:
    return bar.open >= plan.target if plan.direction == "BUY" else bar.open <= plan.target


def _favorable_gap(plan: TradePlan, bar: Bar, price: float) -> bool:
    return bar.open >= price if plan.direction == "BUY" else bar.open <= price


def _execute_trade(bars: Sequence[Bar], entry_index: int, plan: TradePlan, config: BacktestConfig, fill: _EntryFill) -> TradeResult:
    entry_bar = bars[entry_index]
    entry_price = _adverse_fill(fill.price, plan.direction, True, config.costs)
    initial_risk = abs(plan.entry - plan.stop) * plan.quantity
    remaining = plan.quantity
    pending = list(plan.partial_exits)
    exits: List[ExitFill] = []
    max_favorable = 0.0
    max_adverse = 0.0

    def excursion(bar: Bar) -> None:
        nonlocal max_favorable, max_adverse
        if plan.direction == "BUY":
            max_favorable = max(max_favorable, bar.high - plan.entry)
            max_adverse = min(max_adverse, bar.low - plan.entry)
        else:
            max_favorable = max(max_favorable, plan.entry - bar.low)
            max_adverse = min(max_adverse, plan.entry - bar.high)

    def excursion_to(price: float) -> None:
        """Record only an observed or guaranteed point on a bounded path."""
        nonlocal max_favorable, max_adverse
        if plan.direction == "BUY":
            max_favorable = max(max_favorable, price - plan.entry)
            max_adverse = min(max_adverse, price - plan.entry)
        else:
            max_favorable = max(max_favorable, plan.entry - price)
            max_adverse = min(max_adverse, plan.entry - price)

    def add_exit(bar: Bar, base_price: float, quantity: float, reason: str) -> None:
        exits.append(ExitFill(bar.timestamp, _adverse_fill(base_price, plan.direction, False, config.costs), quantity, reason))

    # An intrabar fill has no knowable before/after path in its entry bar. Open
    # fills do: the opening print is deterministic, followed by the intrabar path.
    evaluation_start = entry_index if fill.at_open else entry_index + 1
    for bar_index in range(evaluation_start, len(bars)):
        bar = bars[bar_index]
        offset = bar_index - entry_index + 1
        excursion_to(bar.open)
        stop_hit = _level_hit(bar, plan.stop)
        target_hit = _level_hit(bar, plan.target)
        favorable_hit = target_hit or any(_level_hit(bar, item.price) for item in pending)

        # Opening gaps are observable first and fill at the opening price.
        if _stop_gap(plan, bar):
            add_exit(bar, bar.open, remaining, "stop_gap")
            remaining = 0
        else:
            # Execute all crossed partials at the available gap price instead of
            # inventing fills at unavailable intermediate prices.
            for item in tuple(pending):
                if _favorable_gap(plan, bar, item.price):
                    quantity = plan.quantity * item.fraction
                    add_exit(bar, bar.open, quantity, "partial_gap")
                    remaining -= quantity
                    pending.remove(item)
            if _target_gap(plan, bar) and remaining > 0:
                add_exit(bar, bar.open, remaining, "target_gap")
                remaining = 0

        # An opening exit necessarily precedes all later bar extremes.
        if remaining <= 1e-12:
            break

        if stop_hit and favorable_hit and config.ambiguity_policy == "stop_first":
            add_exit(bar, plan.stop, remaining, "stop")
            excursion_to(plan.stop)
            remaining = 0
        else:
            for item in tuple(pending):
                if _level_hit(bar, item.price):
                    quantity = plan.quantity * item.fraction
                    add_exit(bar, item.price, quantity, "partial")
                    excursion_to(item.price)
                    remaining -= quantity
                    pending.remove(item)
            if target_hit and remaining > 0:
                add_exit(bar, plan.target, remaining, "target")
                excursion_to(plan.target)
                remaining = 0
            elif stop_hit and remaining > 0:
                add_exit(bar, plan.stop, remaining, "stop")
                excursion_to(plan.stop)
                remaining = 0

        if remaining <= 1e-12:
            break
        # The position survived to close, so both extremes occurred while open.
        excursion(bar)
        if plan.timeout_bars is not None and offset >= plan.timeout_bars:
            add_exit(bar, bar.close, remaining, "timeout")
            remaining = 0
            break

    if remaining > 1e-12:
        add_exit(bars[-1], bars[-1].close, remaining, "end_of_data")

    sign = 1 if plan.direction == "BUY" else -1
    gross = sum(sign * (item.price - entry_price) * item.quantity for item in exits)
    commission = config.costs.commission_per_unit * (plan.quantity + sum(item.quantity for item in exits))
    net_pnl = gross - commission
    net_r = net_pnl / initial_risk
    last = exits[-1]
    return TradeResult(
        direction=plan.direction,
        entry_time=entry_bar.timestamp,
        entry_price=entry_price,
        exit_time=last.timestamp,
        exit_price=last.price,
        exit_reason=last.reason,
        quantity=plan.quantity,
        exits=tuple(exits),
        net_pnl=net_pnl,
        net_r=net_r,
        mae_r=max_adverse / abs(plan.entry - plan.stop),
        mfe_r=max_favorable / abs(plan.entry - plan.stop),
    )


def run_backtest(
    bars: Iterable[Bar],
    plans: Iterable[TradePlan],
    config: BacktestConfig | None = None,
) -> BacktestReport:
    """Evaluate explicit plans against ordered closed bars without lookahead."""
    bars = tuple(bars)
    plans = tuple(plans)
    config = config or BacktestConfig()
    _validate_bars(bars)
    by_time = {bar.timestamp: index for index, bar in enumerate(bars)}
    results = []
    unfilled: List[UnfilledOutcome] = []
    for plan in plans:
        if plan.entry_time <= plan.signal_effective_time:
            raise ValueError("entry is before signal effective time; entry observation must be after signal")
        if plan.entry_time not in by_time:
            raise ValueError("entry_time must identify an available closed bar")
    # Declaration order is the deterministic tie-break for equal entry timestamps.
    for declaration_index, plan in sorted(enumerate(plans), key=lambda pair: (by_time[pair[1].entry_time], pair[0])):
        start = by_time[plan.entry_time]
        if start == 0 or plan.signal_effective_time > bars[start - 1].close_time:
            raise ValueError("signal must be effective before the entry bar observation")
        fill = None
        for index in range(start, len(bars)):
            price = _entry_fill(plan, bars[index])
            if price is not None:
                fill = (index, price)
                break
        if fill is None:
            unfilled.append(UnfilledOutcome(plan.direction, plan.entry_time, plan.order_type))
        else:
            results.append(_execute_trade(bars, fill[0], plan, config, fill[1]))
    # Realized P&L and drawdown are chronological by exit, with deterministic ties.
    results.sort(key=lambda trade: (trade.exit_time, trade.entry_time, trade.direction))

    equity: List[float] = [0.0]
    for trade in results:
        equity.append(equity[-1] + trade.net_r)
    peak = equity[0]
    max_drawdown = 0.0
    for value in equity:
        peak = max(peak, value)
        max_drawdown = max(max_drawdown, peak - value)
    wins = [trade.net_r for trade in results if trade.net_r > 0]
    losses = [trade.net_r for trade in results if trade.net_r < 0]
    gross_profit = sum(wins)
    gross_loss = -sum(losses)
    profit_factor = gross_profit / gross_loss if gross_loss else (inf if gross_profit else 0.0)
    count = len(results)
    return BacktestReport(
        trades=tuple(results),
        equity_curve=tuple(equity),
        expectancy_r=sum(item.net_r for item in results) / count if count else 0.0,
        win_rate=len(wins) / count if count else 0.0,
        profit_factor=profit_factor,
        max_drawdown_r=max_drawdown,
        sensitivity_only=config.ambiguity_policy == "target_first",
        unfilled=tuple(unfilled),
    )


def _validated_forecasts(probabilities: Iterable[float], outcomes: Iterable[int]) -> Tuple[Tuple[float, ...], Tuple[int, ...]]:
    probabilities = tuple(probabilities)
    outcomes = tuple(outcomes)
    if len(probabilities) != len(outcomes):
        raise ValueError("probabilities and outcomes must have the same length")
    if not probabilities:
        raise ValueError("at least one forecast is required")
    if any(not isfinite(value) or not 0 <= value <= 1 for value in probabilities):
        raise ValueError("probabilities must be finite and within [0, 1]")
    if any(value not in (0, 1) for value in outcomes):
        raise ValueError("outcomes must be binary (0 or 1)")
    return probabilities, outcomes


def brier_score(probabilities: Iterable[float], outcomes: Iterable[int]) -> float:
    """Return mean squared probability error for binary outcomes."""
    probabilities, outcomes = _validated_forecasts(probabilities, outcomes)
    return sum((probability - outcome) ** 2 for probability, outcome in zip(probabilities, outcomes)) / len(probabilities)


def calibration_buckets(
    probabilities: Iterable[float], outcomes: Iterable[int], *, bins: int = 10
) -> Tuple[CalibrationBucket, ...]:
    """Return equal-width, non-empty reliability buckets including sample counts."""
    if not isinstance(bins, int) or bins < 1:
        raise ValueError("bins must be a positive integer")
    probabilities, outcomes = _validated_forecasts(probabilities, outcomes)
    grouped: List[List[Tuple[float, int]]] = [[] for _ in range(bins)]
    for probability, outcome in zip(probabilities, outcomes):
        grouped[min(int(probability * bins), bins - 1)].append((probability, outcome))
    result = []
    for index, values in enumerate(grouped):
        if not values:
            continue
        count = len(values)
        result.append(
            CalibrationBucket(
                lower=index / bins,
                upper=(index + 1) / bins,
                count=count,
                mean_probability=sum(value[0] for value in values) / count,
                observed_rate=sum(value[1] for value in values) / count,
            )
        )
    return tuple(result)


def walk_forward_splits(
    n_samples: int,
    *,
    train_size: int,
    test_size: int,
    step: int | None = None,
    min_train_size: int = 1,
    min_test_size: int = 1,
) -> Tuple[Tuple[range, range], ...]:
    """Create expanding chronological train/test index ranges without overlap."""
    step = test_size if step is None else step
    values = (n_samples, train_size, test_size, step, min_train_size, min_test_size)
    if any(not isinstance(value, int) for value in values):
        raise ValueError("split sizes must be integers")
    if (
        n_samples < 1
        or train_size < min_train_size
        or min_train_size < 1
        or test_size < min_test_size
        or min_test_size < 1
        or step < test_size
    ):
        raise ValueError("invalid sample or minimum split size")
    splits = []
    train_stop = train_size
    while train_stop + test_size <= n_samples:
        splits.append((range(0, train_stop), range(train_stop, train_stop + test_size)))
        train_stop += step
    if not splits:
        raise ValueError("not enough samples for one train/test split")
    return tuple(splits)


__all__ = [
    "BacktestConfig", "BacktestReport", "Bar", "CalibrationBucket", "Costs",
    "ExitFill", "PartialExit", "TradePlan", "TradeResult", "brier_score",
    "calibration_buckets", "run_backtest", "walk_forward_splits",
]

"""Tests for the deterministic offline backtest/calibration harness.

All prices and outcomes in this module are SYNTHETIC TEST FIXTURES ONLY. They are
not historical observations and must not be interpreted as performance evidence.
"""
from datetime import datetime, timedelta, timezone

import pytest

from trading_agent.backtest import (
    BacktestConfig,
    Bar,
    Costs,
    PartialExit,
    TradePlan,
    brier_score,
    calibration_buckets,
    run_backtest,
    walk_forward_splits,
)

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def bar(i, o, h, l, c, *, closed=True):
    return Bar(T0 + timedelta(hours=i), o, h, l, c, closed=closed)


def plan(**changes):
    values = dict(
        direction="BUY",
        signal_effective_time=T0,
        entry_time=T0 + timedelta(hours=1),
        entry=100,
        stop=90,
        target=120,
    )
    values.update(changes)
    return TradePlan(**values)


def test_rejects_noncausal_bars_and_entry_before_effective_signal():
    ordered = [bar(0, 100, 101, 99, 100), bar(1, 100, 101, 99, 100)]
    with pytest.raises(ValueError, match="strictly increasing"):
        run_backtest([ordered[1], ordered[0]], [])
    with pytest.raises(ValueError, match="strictly increasing"):
        run_backtest([ordered[0], ordered[0]], [])
    with pytest.raises(ValueError, match="before signal effective"):
        run_backtest(ordered, [plan(signal_effective_time=T0 + timedelta(hours=2))])
    with pytest.raises(ValueError, match="closed"):
        run_backtest([bar(0, 100, 101, 99, 100, closed=False)], [])


def test_geometry_is_directional_and_entry_must_have_a_closed_bar():
    bars = [bar(0, 100, 101, 99, 100), bar(1, 100, 101, 99, 100)]
    with pytest.raises(ValueError, match="BUY geometry"):
        run_backtest(bars, [plan(stop=101)])
    with pytest.raises(ValueError, match="SELL geometry"):
        run_backtest(bars, [plan(direction="SELL", stop=90, target=110)])
    with pytest.raises(ValueError, match="entry_time"):
        run_backtest(bars, [plan(entry_time=T0 + timedelta(minutes=30))])


def test_same_bar_policy_defaults_stop_first_and_target_first_is_sensitivity_only():
    bars = [bar(0, 100, 100, 100, 100), bar(1, 100, 125, 85, 105)]
    conservative = run_backtest(bars, [plan()])
    assert conservative.trades[0].exit_reason == "stop"
    assert conservative.trades[0].net_r == pytest.approx(-1)

    sensitivity = run_backtest(
        bars, [plan()], BacktestConfig(ambiguity_policy="target_first")
    )
    assert sensitivity.trades[0].exit_reason == "target"
    assert sensitivity.trades[0].net_r == pytest.approx(2)
    assert sensitivity.sensitivity_only is True
    with pytest.raises(ValueError, match="ambiguity_policy"):
        BacktestConfig(ambiguity_policy="guess")


def test_sell_gap_stop_uses_adverse_open_without_post_exit_excursion():
    bars = [
        bar(0, 100, 100, 100, 100),
        bar(1, 100, 101, 99, 100),
        bar(2, 116, 118, 112, 114),
    ]
    result = run_backtest(
        bars,
        [plan(direction="SELL", stop=110, target=80, entry=100)],
    ).trades[0]
    assert result.exit_reason == "stop_gap"
    assert result.exit_price == 116
    assert result.net_r == pytest.approx(-1.6)
    assert result.mae_r == pytest.approx(-1.6)
    assert result.mfe_r == pytest.approx(0.1)


@pytest.mark.parametrize("order_type", ["limit", "stop"])
def test_intrabar_entry_defers_exit_and_excursion_until_next_bar(order_type):
    if order_type == "limit":
        entry_bar = bar(1, 110, 125, 85, 105)
    else:
        entry_bar = bar(1, 85, 125, 80, 105)
    bars = [
        bar(0, 100, 100, 100, 100),
        entry_bar,
        bar(2, 105, 110, 101, 108),
    ]
    result = run_backtest(bars, [plan(order_type=order_type)]).trades[0]
    # OHLC cannot order the entry bar's pre-entry open/low and target touch.
    assert result.exit_reason == "end_of_data"
    assert result.exit_price == 108
    assert result.mae_r == pytest.approx(0)
    assert result.mfe_r == pytest.approx(1)


def test_gap_open_exit_does_not_include_later_bar_extremes():
    bars = [
        bar(0, 100, 100, 100, 100),
        bar(1, 85, 130, 70, 100),
    ]
    result = run_backtest(bars, [plan()]).trades[0]
    assert result.exit_reason == "stop_gap"
    assert result.exit_price == 85
    assert result.mae_r == pytest.approx(-1.5)
    assert result.mfe_r == pytest.approx(0)


def test_costs_partial_exit_timeout_and_end_of_data_are_net_of_costs():
    bars = [
        bar(0, 100, 100, 100, 100),
        bar(1, 100, 111, 99, 108),
        bar(2, 108, 109, 105, 106),
        bar(3, 106, 107, 104, 105),
    ]
    cfg = BacktestConfig(costs=Costs(spread=2, slippage=1, commission_per_unit=1))
    partial = plan(
        target=120,
        partial_exits=(PartialExit(price=110, fraction=0.5),),
        timeout_bars=2,
    )
    trade = run_backtest(bars, [partial], cfg).trades[0]
    assert trade.exit_reason == "timeout"
    assert [(fill.reason, fill.quantity) for fill in trade.exits] == [
        ("partial", 0.5),
        ("timeout", 0.5),
    ]
    # Entry fill 102; exits 108 and 104 after adverse half-spread/slippage;
    # gross execution PnL=4, commissions=2, nominal initial risk=10.
    assert trade.net_pnl == pytest.approx(2)
    assert trade.net_r == pytest.approx(0.2)

    eod = run_backtest(bars[:3], [plan(target=130)]).trades[0]
    assert eod.exit_reason == "end_of_data"
    assert eod.exit_price == 106

    gap_bars = [
        bar(0, 100, 100, 100, 100),
        bar(1, 100, 109, 99, 108),
        bar(2, 115, 116, 114, 115),
    ]
    gap_partial = run_backtest(
        gap_bars,
        [plan(target=130, partial_exits=(PartialExit(price=110, fraction=0.5),))],
    ).trades[0]
    assert gap_partial.exits[0].reason == "partial_gap"
    assert gap_partial.exits[0].price == 115


def test_summary_metrics_equity_expectancy_profit_factor_and_drawdown():
    bars = [
        bar(0, 100, 100, 100, 100),
        bar(1, 100, 121, 99, 120),
        bar(2, 100, 101, 89, 90),
        bar(3, 100, 111, 99, 110),
    ]
    plans = [
        plan(entry_time=T0 + timedelta(hours=1)),
        plan(entry_time=T0 + timedelta(hours=2)),
        plan(entry_time=T0 + timedelta(hours=3), target=110),
    ]
    report = run_backtest(bars, plans)
    assert [trade.net_r for trade in report.trades] == pytest.approx([2, -1, 1])
    assert report.trade_count == 3
    assert report.expectancy_r == pytest.approx(2 / 3)
    assert report.win_rate == pytest.approx(2 / 3)
    assert report.profit_factor == pytest.approx(3)
    assert report.equity_curve == pytest.approx((0, 2, 1, 2))
    assert report.max_drawdown_r == pytest.approx(1)


def test_brier_reliability_and_probability_validation():
    assert brier_score([0.0, 0.5, 1.0], [0, 1, 1]) == pytest.approx(1 / 12)
    buckets = calibration_buckets([0.05, 0.2, 0.8, 1.0], [0, 1, 1, 1], bins=2)
    assert [(b.count, b.mean_probability, b.observed_rate) for b in buckets] == pytest.approx(
        [(2, 0.125, 0.5), (2, 0.9, 1.0)]
    )
    for values, outcomes in [([-0.1], [0]), ([1.1], [1]), ([0.5], [2])]:
        with pytest.raises(ValueError):
            brier_score(values, outcomes)
    with pytest.raises(ValueError, match="same length"):
        calibration_buckets([0.5], [], bins=5)


def test_walk_forward_splits_are_chronological_nonoverlapping_and_sized():
    splits = walk_forward_splits(12, train_size=5, test_size=2, step=2, min_train_size=5)
    assert splits == (
        (range(0, 5), range(5, 7)),
        (range(0, 7), range(7, 9)),
        (range(0, 9), range(9, 11)),
    )
    assert all(train.stop <= test.start for train, test in splits)
    with pytest.raises(ValueError):
        walk_forward_splits(5, train_size=2, test_size=2, min_train_size=3)
    with pytest.raises(ValueError):
        walk_forward_splits(5, train_size=3, test_size=0)
    with pytest.raises(ValueError):
        walk_forward_splits(10, train_size=4, test_size=3, step=2)
    with pytest.raises(ValueError):
        walk_forward_splits(10, train_size=4, test_size=2, min_test_size=3)

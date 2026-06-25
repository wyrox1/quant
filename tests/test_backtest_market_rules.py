from __future__ import annotations

import pandas as pd
import pytest

from quant_system.backtest_engine.broker import BacktestBroker
from quant_system.backtest_engine.engine import BacktestEngine


def make_rule_bars() -> pd.DataFrame:
    """Return simple bars with optional market-rule columns."""

    return pd.DataFrame(
        {
            "symbol": ["AAA", "AAA", "AAA"],
            "date": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "open": [10.0, 10.0, 10.0],
            "high": [10.0, 10.0, 10.0],
            "low": [10.0, 10.0, 10.0],
            "close": [10.0, 10.0, 10.0],
            "volume": [1000.0, 1000.0, 1000.0],
            "amount": [10000.0, 10000.0, 10000.0],
            "source": ["mock", "mock", "mock"],
            "paused": [False, False, False],
            "limit_up": [11.0, 11.0, 11.0],
            "limit_down": [9.0, 9.0, 9.0],
        }
    )


def test_backtest_enforce_lot_size_trades_board_lots() -> None:
    """When enabled, backtest share deltas should be rounded to lot multiples."""

    targets = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [0.53],
            "reason": ["LOT_TEST"],
        }
    )
    engine = BacktestEngine(
        initial_cash=10_000.0,
        broker=BacktestBroker(0.0, 0.0),
        enforce_lot_size=True,
        lot_size=100,
    )

    result = engine.run(make_rule_bars(), targets)

    assert result.trades.iloc[0]["shares"] == pytest.approx(500.0)
    assert result.trades.iloc[0]["shares"] % 100 == 0


def test_backtest_skips_paused_execution_day() -> None:
    """Paused symbols should not generate trades when the filter is enabled."""

    bars = make_rule_bars()
    bars.loc[bars["date"] == "2024-01-02", "paused"] = True
    targets = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [0.5],
            "reason": ["PAUSED_TEST"],
        }
    )
    engine = BacktestEngine(initial_cash=10_000.0, broker=BacktestBroker(0.0, 0.0))

    result = engine.run(bars, targets)

    assert result.trades.empty


def test_backtest_skips_limit_up_buy() -> None:
    """A buy at or above limit_up should be skipped when enabled."""

    bars = make_rule_bars()
    bars.loc[bars["date"] == "2024-01-02", ["open", "limit_up"]] = [11.0, 11.0]
    targets = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [0.5],
            "reason": ["LIMIT_UP_TEST"],
        }
    )
    engine = BacktestEngine(initial_cash=10_000.0, broker=BacktestBroker(0.0, 0.0))

    result = engine.run(bars, targets)

    assert result.trades.empty


def test_backtest_skips_limit_down_sell() -> None:
    """A sell at or below limit_down should be skipped when enabled."""

    bars = make_rule_bars()
    bars.loc[bars["date"] == "2024-01-03", ["open", "limit_down"]] = [9.0, 9.0]
    targets = pd.DataFrame(
        {
            "symbol": ["AAA", "AAA"],
            "date": ["2024-01-01", "2024-01-02"],
            "target_weight": [0.5, 0.0],
            "reason": ["BUY", "SELL_LIMIT_DOWN"],
        }
    )
    engine = BacktestEngine(initial_cash=10_000.0, broker=BacktestBroker(0.0, 0.0))

    result = engine.run(bars, targets)

    assert result.trades["side"].tolist() == ["BUY"]

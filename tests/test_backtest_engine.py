from __future__ import annotations

import pandas as pd
import pytest

from quant_system.backtest_engine.broker import BacktestBroker
from quant_system.backtest_engine.engine import BacktestEngine, BacktestEngineError


def make_bars() -> pd.DataFrame:
    rows = []
    prices = {
        "2024-01-01": {"AAA": (10.0, 10.0), "BBB": (20.0, 20.0)},
        "2024-01-02": {"AAA": (10.0, 12.0), "BBB": (20.0, 20.0)},
        "2024-01-03": {"AAA": (12.0, 12.0), "BBB": (20.0, 22.0)},
        "2024-01-04": {"AAA": (12.0, 12.0), "BBB": (22.0, 22.0)},
    }
    for date, symbols in prices.items():
        for symbol, (open_price, close_price) in symbols.items():
            rows.append(
                {
                    "symbol": symbol,
                    "date": date,
                    "open": open_price,
                    "high": max(open_price, close_price),
                    "low": min(open_price, close_price),
                    "close": close_price,
                    "volume": 1000.0,
                    "amount": 10000.0,
                    "source": "mock",
                }
            )
    return pd.DataFrame(rows)


def test_backtest_executes_target_on_next_open_and_records_outputs() -> None:
    targets = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [0.5],
            "reason": ["TEST_TARGET"],
        }
    )
    engine = BacktestEngine(initial_cash=1000.0, broker=BacktestBroker(0.0, 0.0))

    result = engine.run(make_bars(), targets)

    assert result.trades["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02"]
    assert result.trades.iloc[0]["side"] == "BUY"
    assert result.trades.iloc[0]["shares"] == pytest.approx(50.0)
    assert len(result.equity_curve) == 4
    assert not result.positions.empty
    jan2 = result.equity_curve[result.equity_curve["date"] == pd.Timestamp("2024-01-02")].iloc[0]
    assert jan2["total_value"] == pytest.approx(1100.0)


def test_backtest_sells_position_when_missing_from_next_target() -> None:
    targets = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-02"],
            "target_weight": [0.5, 0.0],
            "reason": ["BUY_AAA", "EXIT_AAA"],
        }
    )
    engine = BacktestEngine(initial_cash=1000.0, broker=BacktestBroker(0.0, 0.0))

    result = engine.run(make_bars(), targets)

    assert result.trades["side"].tolist() == ["BUY", "SELL"]
    assert result.trades.iloc[1]["symbol"] == "AAA"
    assert result.trades.iloc[1]["date"] == pd.Timestamp("2024-01-03")


def test_backtest_costs_reduce_cash() -> None:
    targets = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [0.5],
            "reason": ["COST_TEST"],
        }
    )
    engine = BacktestEngine(
        initial_cash=1000.0,
        broker=BacktestBroker(commission_rate=0.001, slippage_rate=0.001),
    )

    result = engine.run(make_bars(), targets)

    trade = result.trades.iloc[0]
    assert trade["fee"] > 0
    assert trade["slippage"] > 0
    assert result.equity_curve.iloc[1]["cash"] < 500.0


def test_backtest_empty_targets_stays_in_cash() -> None:
    engine = BacktestEngine(initial_cash=1000.0, broker=BacktestBroker(0.0, 0.0))

    result = engine.run(make_bars(), pd.DataFrame())

    assert result.trades.empty
    assert result.positions.empty
    assert result.equity_curve["total_value"].tolist() == [1000.0, 1000.0, 1000.0, 1000.0]


def test_backtest_missing_execution_price_raises() -> None:
    bars = make_bars()
    bars = bars[~((bars["symbol"] == "AAA") & (bars["date"] == "2024-01-02"))]
    targets = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [0.5],
            "reason": ["MISSING_PRICE"],
        }
    )
    engine = BacktestEngine(initial_cash=1000.0, broker=BacktestBroker(0.0, 0.0))

    with pytest.raises(BacktestEngineError, match="missing open price"):
        engine.run(bars, targets)

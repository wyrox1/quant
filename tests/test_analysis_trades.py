from __future__ import annotations

import pandas as pd
import pytest

from quant_system.analysis.trades import calculate_trade_summary, summarize_trades_by_symbol
from quant_system.backtest_engine.schema import BacktestValidationError


def make_trades() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "symbol": ["AAA", "AAA", "BBB"],
            "side": ["BUY", "SELL", "BUY"],
            "price": [10.0, 11.0, 20.0],
            "shares": [100.0, 50.0, 10.0],
            "notional": [1000.0, 550.0, 200.0],
            "fee": [1.0, 1.0, 0.5],
            "slippage": [0.5, 0.3, 0.1],
            "reason": ["BUY", "SELL", "BUY"],
        }
    )


def test_trade_summary() -> None:
    summary = calculate_trade_summary(make_trades())

    assert summary["trade_count"] == 3
    assert summary["buy_count"] == 2
    assert summary["sell_count"] == 1
    assert summary["total_notional"] == 1750.0
    assert summary["avg_trade_notional"] == pytest.approx(1750 / 3)


def test_summarize_trades_by_symbol() -> None:
    summary = summarize_trades_by_symbol(make_trades())
    aaa = summary[summary["symbol"] == "AAA"].iloc[0]

    assert aaa["trade_count"] == 2
    assert aaa["buy_count"] == 1
    assert aaa["sell_count"] == 1
    assert aaa["total_fee"] == 2.0


def test_empty_trades_do_not_crash() -> None:
    summary = calculate_trade_summary(pd.DataFrame())
    by_symbol = summarize_trades_by_symbol(pd.DataFrame())

    assert summary["trade_count"] == 0
    assert by_symbol.empty


def test_trade_analysis_missing_columns_raises() -> None:
    with pytest.raises(BacktestValidationError, match="missing trade record columns"):
        calculate_trade_summary(pd.DataFrame({"symbol": ["AAA"]}))

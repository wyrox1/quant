from __future__ import annotations

import pandas as pd
import pytest

from quant_system.analysis.equity import (
    calculate_drawdown,
    calculate_equity_summary,
    prepare_drawdown_plot_data,
    prepare_equity_plot_data,
)
from quant_system.backtest_engine.schema import BacktestValidationError


def make_equity_curve() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=4),
            "cash": [100.0, 110.0, 90.0, 120.0],
            "market_value": [0.0, 0.0, 0.0, 0.0],
            "total_value": [100.0, 110.0, 90.0, 120.0],
            "daily_return": [0.0, 0.1, -0.1818181818, 0.3333333333],
        }
    )


def test_calculate_drawdown() -> None:
    drawdown = calculate_drawdown(make_equity_curve())

    assert drawdown["running_max"].tolist() == [100.0, 110.0, 110.0, 120.0]
    assert drawdown["drawdown"].iloc[2] == pytest.approx(90 / 110 - 1)


def test_calculate_equity_summary() -> None:
    summary = calculate_equity_summary(make_equity_curve())

    assert summary["initial_value"] == 100.0
    assert summary["final_value"] == 120.0
    assert summary["total_return"] == pytest.approx(0.2)
    assert summary["positive_days"] == 2
    assert summary["negative_days"] == 1


def test_prepare_plot_data() -> None:
    equity_plot = prepare_equity_plot_data(make_equity_curve())
    drawdown_plot = prepare_drawdown_plot_data(make_equity_curve())

    assert list(equity_plot.columns) == ["date", "total_value"]
    assert list(drawdown_plot.columns) == ["date", "drawdown"]


def test_equity_analysis_missing_columns_raises() -> None:
    with pytest.raises(BacktestValidationError, match="missing equity curve columns"):
        calculate_drawdown(pd.DataFrame({"date": ["2024-01-01"]}))

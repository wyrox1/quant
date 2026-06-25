from __future__ import annotations

import pandas as pd
import pytest

from quant_system.backtest_engine.performance import calculate_performance_metrics


def test_performance_total_return_and_drawdown() -> None:
    equity = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=4),
            "cash": [100.0, 110.0, 90.0, 120.0],
            "market_value": [0.0, 0.0, 0.0, 0.0],
            "total_value": [100.0, 110.0, 90.0, 120.0],
            "daily_return": [0.0, 0.1, -0.1818181818, 0.3333333333],
        }
    )

    metrics = calculate_performance_metrics(equity)

    assert metrics["total_return"] == pytest.approx(0.2)
    assert metrics["max_drawdown"] == pytest.approx(90 / 110 - 1)
    assert "sharpe_ratio" in metrics


def test_performance_empty_equity_curve_returns_zero_metrics() -> None:
    equity = pd.DataFrame(columns=["date", "cash", "market_value", "total_value", "daily_return"])

    metrics = calculate_performance_metrics(equity)

    assert metrics["total_return"] == 0.0
    assert metrics["max_drawdown"] == 0.0

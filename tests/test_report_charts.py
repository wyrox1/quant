from __future__ import annotations

import pandas as pd
import pytest

from quant_system.analysis.positions import calculate_position_counts
from quant_system.analysis.returns import calculate_period_returns
from quant_system.reports.charts import (
    ChartDataError,
    create_drawdown_figure,
    create_equity_curve_figure,
    create_period_returns_figure,
    create_position_count_figure,
)


def make_equity_curve() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=3),
            "cash": [100.0, 110.0, 105.0],
            "market_value": [0.0, 0.0, 0.0],
            "total_value": [100.0, 110.0, 105.0],
            "daily_return": [0.0, 0.1, -105 / 110 + 1],
        }
    )


def make_positions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "symbol": ["AAA", "BBB", "AAA"],
            "shares": [10.0, 20.0, 10.0],
            "close": [10.0, 20.0, 11.0],
            "market_value": [100.0, 400.0, 110.0],
            "weight": [0.1, 0.4, 0.2],
        }
    )


def test_equity_curve_figure_can_generate() -> None:
    fig = create_equity_curve_figure(make_equity_curve())

    assert fig.layout.title.text == "Equity Curve"
    assert len(fig.data) == 1


def test_drawdown_figure_can_generate() -> None:
    fig = create_drawdown_figure(make_equity_curve())

    assert fig.layout.title.text == "Drawdown"
    assert len(fig.data) == 1


def test_period_returns_figure_can_generate() -> None:
    period_returns = calculate_period_returns(make_equity_curve(), freq="ME")

    fig = create_period_returns_figure(period_returns, title="Monthly Returns")

    assert fig.layout.title.text == "Monthly Returns"
    assert len(fig.data) == 1


def test_position_count_figure_can_generate() -> None:
    counts = calculate_position_counts(make_positions())

    fig = create_position_count_figure(counts)

    assert fig.layout.title.text == "Positions and Exposure"
    assert len(fig.data) == 2


def test_chart_missing_columns_raise() -> None:
    with pytest.raises(ChartDataError, match="missing equity curve columns"):
        create_equity_curve_figure(pd.DataFrame({"date": ["2024-01-01"]}))


def test_chart_empty_data_raises() -> None:
    with pytest.raises(ChartDataError, match="cannot be empty"):
        create_period_returns_figure(pd.DataFrame(columns=["period", "return"]), title="Empty")

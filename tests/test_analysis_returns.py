from __future__ import annotations

import pandas as pd
import pytest

from quant_system.analysis.returns import (
    calculate_period_returns,
    calculate_rolling_return,
    calculate_rolling_volatility,
)


def make_equity_curve() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-01-31", "2024-02-01", "2024-12-31"]),
            "cash": [100.0, 110.0, 120.0, 150.0],
            "market_value": [0.0, 0.0, 0.0, 0.0],
            "total_value": [100.0, 110.0, 120.0, 150.0],
            "daily_return": [0.0, 0.1, 120 / 110 - 1, 150 / 120 - 1],
        }
    )


def test_monthly_returns() -> None:
    returns = calculate_period_returns(make_equity_curve(), freq="ME")

    assert returns["period"].tolist() == ["2024-01", "2024-02", "2024-12"]
    assert returns["return"].iloc[0] == pytest.approx(0.1)


def test_yearly_returns() -> None:
    returns = calculate_period_returns(make_equity_curve(), freq="YE")

    assert returns["period"].tolist() == ["2024"]
    assert returns["return"].iloc[0] == pytest.approx(0.5)


def test_rolling_return_and_volatility() -> None:
    rolling_return = calculate_rolling_return(make_equity_curve(), window=2)
    rolling_vol = calculate_rolling_volatility(make_equity_curve(), window=2)

    assert pd.isna(rolling_return["rolling_return"].iloc[1])
    assert rolling_return["rolling_return"].iloc[2] == pytest.approx(0.2)
    assert pd.notna(rolling_vol["rolling_volatility"].iloc[1])

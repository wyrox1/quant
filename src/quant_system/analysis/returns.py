"""Period return analysis."""

from __future__ import annotations

import pandas as pd

from quant_system.backtest_engine.schema import validate_equity_curve


def calculate_period_returns(equity_curve: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Calculate monthly or yearly returns from an equity curve."""

    if freq not in {"ME", "YE"}:
        raise ValueError("freq must be 'ME' for monthly or 'YE' for yearly returns")

    curve = validate_equity_curve(equity_curve)
    if curve.empty:
        return pd.DataFrame(columns=["period", "return"])

    period = curve["date"].dt.to_period("M" if freq == "ME" else "Y")
    frame = curve.assign(period=period.astype(str))
    returns = (
        frame.groupby("period")["total_value"]
        .agg(first_value="first", last_value="last")
        .reset_index()
    )
    returns["return"] = returns["last_value"] / returns["first_value"] - 1
    return returns.loc[:, ["period", "return"]]


def calculate_rolling_return(equity_curve: pd.DataFrame, window: int) -> pd.DataFrame:
    """Calculate rolling total return over a fixed number of rows."""

    if window <= 0:
        raise ValueError("window must be positive")
    curve = validate_equity_curve(equity_curve)
    frame = curve.loc[:, ["date", "total_value"]].copy()
    frame["rolling_return"] = frame["total_value"] / frame["total_value"].shift(window) - 1
    return frame.loc[:, ["date", "rolling_return"]]


def calculate_rolling_volatility(equity_curve: pd.DataFrame, window: int) -> pd.DataFrame:
    """Calculate rolling volatility of daily returns."""

    if window <= 0:
        raise ValueError("window must be positive")
    curve = validate_equity_curve(equity_curve)
    frame = curve.loc[:, ["date", "daily_return"]].copy()
    frame["rolling_volatility"] = frame["daily_return"].rolling(window=window).std()
    return frame.loc[:, ["date", "rolling_volatility"]]

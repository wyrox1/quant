"""Equity-curve analysis helpers."""

from __future__ import annotations

import pandas as pd

from quant_system.backtest_engine.schema import validate_equity_curve


def calculate_drawdown(equity_curve: pd.DataFrame) -> pd.DataFrame:
    """Calculate running max and drawdown from total_value."""

    curve = validate_equity_curve(equity_curve)
    frame = curve.loc[:, ["date", "total_value"]].copy()
    frame["running_max"] = frame["total_value"].cummax()
    frame["drawdown"] = frame["total_value"] / frame["running_max"] - 1
    return frame.loc[:, ["date", "total_value", "running_max", "drawdown"]]


def calculate_equity_summary(equity_curve: pd.DataFrame) -> dict[str, float | int]:
    """Return compact equity-curve summary statistics."""

    curve = validate_equity_curve(equity_curve)
    if curve.empty:
        return {
            "initial_value": 0.0,
            "final_value": 0.0,
            "total_return": 0.0,
            "max_drawdown": 0.0,
            "best_day": 0.0,
            "worst_day": 0.0,
            "positive_days": 0,
            "negative_days": 0,
        }

    drawdown = calculate_drawdown(curve)
    initial_value = float(curve["total_value"].iloc[0])
    final_value = float(curve["total_value"].iloc[-1])
    return {
        "initial_value": initial_value,
        "final_value": final_value,
        "total_return": final_value / initial_value - 1 if initial_value else 0.0,
        "max_drawdown": float(drawdown["drawdown"].min()),
        "best_day": float(curve["daily_return"].max()),
        "worst_day": float(curve["daily_return"].min()),
        "positive_days": int((curve["daily_return"] > 0).sum()),
        "negative_days": int((curve["daily_return"] < 0).sum()),
    }


def prepare_equity_plot_data(equity_curve: pd.DataFrame) -> pd.DataFrame:
    """Return minimal data needed to plot an equity curve."""

    curve = validate_equity_curve(equity_curve)
    return curve.loc[:, ["date", "total_value"]].copy()


def prepare_drawdown_plot_data(equity_curve: pd.DataFrame) -> pd.DataFrame:
    """Return minimal data needed to plot drawdown."""

    return calculate_drawdown(equity_curve).loc[:, ["date", "drawdown"]]

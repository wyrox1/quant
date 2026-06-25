"""Performance metrics for daily equity curves."""

from __future__ import annotations

import math

import pandas as pd

from quant_system.backtest_engine.schema import validate_equity_curve

TRADING_DAYS_PER_YEAR = 252


def calculate_performance_metrics(equity_curve: pd.DataFrame) -> dict[str, float]:
    """Calculate core performance metrics from an equity curve."""

    curve = validate_equity_curve(equity_curve)
    if curve.empty:
        return {
            "total_return": 0.0,
            "annualized_return": 0.0,
            "annualized_volatility": 0.0,
            "sharpe_ratio": 0.0,
            "max_drawdown": 0.0,
            "calmar_ratio": 0.0,
            "win_rate_daily": 0.0,
        }

    total_value = curve["total_value"]
    start_value = float(total_value.iloc[0])
    end_value = float(total_value.iloc[-1])
    total_return = end_value / start_value - 1 if start_value else 0.0

    periods = max(len(curve) - 1, 1)
    annualized_return = (1 + total_return) ** (TRADING_DAYS_PER_YEAR / periods) - 1

    daily_returns = curve["daily_return"].fillna(0.0)
    annualized_volatility = float(daily_returns.std(ddof=1) * math.sqrt(TRADING_DAYS_PER_YEAR))
    sharpe_ratio = (
        float(daily_returns.mean() / daily_returns.std(ddof=1) * math.sqrt(TRADING_DAYS_PER_YEAR))
        if daily_returns.std(ddof=1) and not math.isnan(daily_returns.std(ddof=1))
        else 0.0
    )

    running_max = total_value.cummax()
    drawdown = total_value / running_max - 1
    max_drawdown = float(drawdown.min())
    calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown < 0 else 0.0
    win_rate_daily = float((daily_returns > 0).sum() / len(daily_returns))

    return {
        "total_return": float(total_return),
        "annualized_return": float(annualized_return),
        "annualized_volatility": annualized_volatility,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown,
        "calmar_ratio": float(calmar_ratio),
        "win_rate_daily": win_rate_daily,
    }

"""Plotly chart builders for static backtest reports."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from quant_system.analysis.equity import calculate_drawdown


class ChartDataError(ValueError):
    """Raised when chart input data is missing required fields."""


def _require_columns(df: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required - set(df.columns))
    if missing:
        raise ChartDataError(f"missing {label} columns: {missing}")
    if df.empty:
        raise ChartDataError(f"{label} data cannot be empty")


def create_equity_curve_figure(equity_curve: pd.DataFrame) -> go.Figure:
    """Create an equity-curve line chart."""

    _require_columns(equity_curve, {"date", "total_value"}, "equity curve")
    frame = equity_curve.copy()
    frame["date"] = pd.to_datetime(frame["date"])
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=frame["date"],
            y=frame["total_value"],
            mode="lines",
            name="Total Value",
        )
    )
    fig.update_layout(title="Equity Curve", xaxis_title="Date", yaxis_title="Total Value")
    return fig


def create_drawdown_figure(equity_curve: pd.DataFrame) -> go.Figure:
    """Create a drawdown line chart."""

    drawdown = calculate_drawdown(equity_curve)
    _require_columns(drawdown, {"date", "drawdown"}, "drawdown")
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=drawdown["date"],
            y=drawdown["drawdown"],
            mode="lines",
            name="Drawdown",
            fill="tozeroy",
        )
    )
    fig.update_layout(title="Drawdown", xaxis_title="Date", yaxis_title="Drawdown")
    return fig


def create_period_returns_figure(period_returns: pd.DataFrame, title: str) -> go.Figure:
    """Create a period-return bar chart."""

    _require_columns(period_returns, {"period", "return"}, "period returns")
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=period_returns["period"].astype(str),
            y=period_returns["return"],
            name="Return",
        )
    )
    fig.update_layout(title=title, xaxis_title="Period", yaxis_title="Return")
    return fig


def create_position_count_figure(position_counts: pd.DataFrame) -> go.Figure:
    """Create a position-count and exposure chart."""

    _require_columns(position_counts, {"date", "position_count", "exposure"}, "position counts")
    frame = position_counts.copy()
    frame["date"] = pd.to_datetime(frame["date"])
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=frame["date"],
            y=frame["position_count"],
            mode="lines",
            name="Position Count",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=frame["date"],
            y=frame["exposure"],
            mode="lines",
            name="Exposure",
            yaxis="y2",
        )
    )
    fig.update_layout(
        title="Positions and Exposure",
        xaxis_title="Date",
        yaxis=dict(title="Position Count"),
        yaxis2=dict(title="Exposure", overlaying="y", side="right"),
    )
    return fig

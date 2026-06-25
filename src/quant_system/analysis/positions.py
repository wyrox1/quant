"""Position-record analysis helpers."""

from __future__ import annotations

import pandas as pd

from quant_system.backtest_engine.schema import validate_position_records


def calculate_position_counts(positions: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily position count and exposure."""

    if positions.empty:
        return pd.DataFrame(columns=["date", "position_count", "exposure"])

    frame = validate_position_records(positions)
    counts = (
        frame.groupby("date")
        .agg(
            position_count=("symbol", "nunique"),
            exposure=("weight", lambda values: values.abs().sum()),
        )
        .reset_index()
    )
    return counts.loc[:, ["date", "position_count", "exposure"]]


def calculate_position_summary(positions: pd.DataFrame) -> dict[str, float]:
    """Return compact position summary statistics."""

    counts = calculate_position_counts(positions)
    if counts.empty:
        return {
            "avg_position_count": 0.0,
            "max_position_count": 0.0,
            "avg_exposure": 0.0,
            "max_exposure": 0.0,
        }

    return {
        "avg_position_count": float(counts["position_count"].mean()),
        "max_position_count": float(counts["position_count"].max()),
        "avg_exposure": float(counts["exposure"].mean()),
        "max_exposure": float(counts["exposure"].max()),
    }

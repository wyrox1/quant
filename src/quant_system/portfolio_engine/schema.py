"""Target-position schema for portfolio construction."""

from __future__ import annotations

import pandas as pd

TARGET_POSITION_COLUMNS = [
    "symbol",
    "date",
    "target_weight",
    "reason",
]


class PortfolioValidationError(ValueError):
    """Raised when target positions are invalid."""


def validate_target_positions(df: pd.DataFrame, tolerance: float = 1e-8) -> pd.DataFrame:
    """Validate and normalize target positions."""

    missing = sorted(set(TARGET_POSITION_COLUMNS) - set(df.columns))
    if missing:
        raise PortfolioValidationError(f"missing target position columns: {missing}")

    frame = df.loc[:, TARGET_POSITION_COLUMNS].copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["target_weight"] = pd.to_numeric(frame["target_weight"], errors="coerce").astype("float64")
    frame["reason"] = frame["reason"].astype(str)

    if frame["target_weight"].lt(0).any():
        raise PortfolioValidationError("target_weight cannot be negative")

    daily_weight = frame.groupby("date")["target_weight"].sum()
    exceeded = daily_weight[daily_weight > 1.0 + tolerance]
    if not exceeded.empty:
        dates = [str(date.date()) for date in exceeded.index]
        raise PortfolioValidationError(f"target weights exceed 1.0 on dates: {dates}")

    frame = frame.dropna(subset=["date"])
    return frame.sort_values(["date", "symbol"]).reset_index(drop=True)

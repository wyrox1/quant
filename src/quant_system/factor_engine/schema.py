"""Standard factor output schema."""

from __future__ import annotations

import pandas as pd

FACTOR_COLUMNS = [
    "symbol",
    "date",
    "factor_name",
    "factor_value",
]


class FactorValidationError(ValueError):
    """Raised when a factor frame does not match the standard schema."""


def validate_factor_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize a long-form factor DataFrame."""

    missing = sorted(set(FACTOR_COLUMNS) - set(df.columns))
    if missing:
        raise FactorValidationError(f"missing factor columns: {missing}")

    frame = df.loc[:, FACTOR_COLUMNS].copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["factor_name"] = frame["factor_name"].astype(str)
    frame["factor_value"] = pd.to_numeric(frame["factor_value"], errors="coerce").astype("float64")
    frame = frame.dropna(subset=["date"])
    return frame.sort_values(["factor_name", "symbol", "date"]).reset_index(drop=True)

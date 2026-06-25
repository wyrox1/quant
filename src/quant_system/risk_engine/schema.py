"""Risk-check output schema."""

from __future__ import annotations

import pandas as pd

RISK_COLUMNS = [
    "symbol",
    "date",
    "allowed",
    "reason",
    "target_weight",
    "adjusted_weight",
]


class RiskValidationError(ValueError):
    """Raised when risk output is invalid."""


def validate_risk_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize risk-rule output."""

    missing = sorted(set(RISK_COLUMNS) - set(df.columns))
    if missing:
        raise RiskValidationError(f"missing risk columns: {missing}")

    frame = df.loc[:, RISK_COLUMNS].copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["allowed"] = frame["allowed"].astype(bool)
    frame["reason"] = frame["reason"].astype(str)
    frame["target_weight"] = pd.to_numeric(frame["target_weight"], errors="coerce").astype("float64")
    frame["adjusted_weight"] = pd.to_numeric(frame["adjusted_weight"], errors="coerce").astype("float64")
    if frame[["target_weight", "adjusted_weight"]].lt(0).any().any():
        raise RiskValidationError("risk weights cannot be negative")
    return frame.sort_values(["date", "symbol"]).reset_index(drop=True)

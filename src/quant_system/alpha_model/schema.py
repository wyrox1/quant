"""Standard alpha output schema."""

from __future__ import annotations

import pandas as pd

ALPHA_COLUMNS = [
    "symbol",
    "date",
    "score",
    "rank",
    "signal",
]

VALID_SIGNALS = {"BUY", "SELL", "HOLD"}


class AlphaValidationError(ValueError):
    """Raised when alpha output does not match the standard schema."""


def validate_alpha_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize the standard alpha output frame."""

    missing = sorted(set(ALPHA_COLUMNS) - set(df.columns))
    if missing:
        raise AlphaValidationError(f"missing alpha columns: {missing}")

    frame = df.loc[:, ALPHA_COLUMNS].copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["score"] = pd.to_numeric(frame["score"], errors="coerce").astype("float64")
    frame["rank"] = pd.to_numeric(frame["rank"], errors="raise").astype("int64")
    frame["signal"] = frame["signal"].astype(str).str.upper()

    invalid_signals = sorted(set(frame["signal"]) - VALID_SIGNALS)
    if invalid_signals:
        raise AlphaValidationError(f"invalid alpha signals: {invalid_signals}")

    frame = frame.dropna(subset=["date"])
    return frame.sort_values(["date", "rank", "symbol"]).reset_index(drop=True)

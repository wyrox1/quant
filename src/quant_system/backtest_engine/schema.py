"""Output schemas for the daily backtest engine."""

from __future__ import annotations

import pandas as pd

EQUITY_CURVE_COLUMNS = [
    "date",
    "cash",
    "market_value",
    "total_value",
    "daily_return",
]

POSITION_RECORD_COLUMNS = [
    "date",
    "symbol",
    "shares",
    "close",
    "market_value",
    "weight",
]

TRADE_RECORD_COLUMNS = [
    "date",
    "symbol",
    "side",
    "price",
    "shares",
    "notional",
    "fee",
    "slippage",
    "reason",
]

VALID_TRADE_SIDES = {"BUY", "SELL"}


class BacktestValidationError(ValueError):
    """Raised when a backtest output frame does not match its schema."""


def _validate_columns(df: pd.DataFrame, required: list[str], label: str) -> pd.DataFrame:
    missing = sorted(set(required) - set(df.columns))
    if missing:
        raise BacktestValidationError(f"missing {label} columns: {missing}")
    return df.loc[:, required].copy()


def validate_equity_curve(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize equity-curve output."""

    frame = _validate_columns(df, EQUITY_CURVE_COLUMNS, "equity curve")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    for column in ["cash", "market_value", "total_value", "daily_return"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").astype("float64")
    return frame.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)


def validate_position_records(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize daily position records."""

    frame = _validate_columns(df, POSITION_RECORD_COLUMNS, "position record")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["symbol"] = frame["symbol"].astype(str)
    for column in ["shares", "close", "market_value", "weight"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").astype("float64")
    return frame.dropna(subset=["date"]).sort_values(["date", "symbol"]).reset_index(drop=True)


def validate_trade_records(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize trade records."""

    frame = _validate_columns(df, TRADE_RECORD_COLUMNS, "trade record")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["side"] = frame["side"].astype(str).str.upper()
    invalid_sides = sorted(set(frame["side"]) - VALID_TRADE_SIDES)
    if invalid_sides:
        raise BacktestValidationError(f"invalid trade sides: {invalid_sides}")
    for column in ["price", "shares", "notional", "fee", "slippage"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").astype("float64")
    frame["reason"] = frame["reason"].astype(str)
    return frame.dropna(subset=["date"]).sort_values(["date", "symbol", "side"]).reset_index(drop=True)

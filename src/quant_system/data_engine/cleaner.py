"""Normalize provider-native daily bars into the project schema."""

from __future__ import annotations

import pandas as pd

from quant_system.data_engine.schema import (
    DAILY_BAR_COLUMNS,
    NUMERIC_DAILY_BAR_COLUMNS,
    REQUIRED_DAILY_BAR_COLUMNS,
)


class DataValidationError(ValueError):
    """Raised when raw market data cannot be normalized into the standard schema."""


DEFAULT_COLUMN_MAPPING = {
    # AkShare Chinese fields.
    "日期": "date",
    "开盘": "open",
    "最高": "high",
    "最低": "low",
    "收盘": "close",
    "成交量": "volume",
    "成交额": "amount",
    "股票代码": "symbol",
    "代码": "symbol",
    "复权因子": "adj_factor",
    "停牌": "paused",
    "涨停价": "limit_up",
    "跌停价": "limit_down",
    # Tushare fields.
    "ts_code": "symbol",
    "trade_date": "date",
    "vol": "volume",
    # English fields are accepted as-is after stripping whitespace.
    "symbol": "symbol",
    "date": "date",
    "open": "open",
    "high": "high",
    "low": "low",
    "close": "close",
    "volume": "volume",
    "amount": "amount",
    "source": "source",
    "adj_factor": "adj_factor",
    "paused": "paused",
    "limit_up": "limit_up",
    "limit_down": "limit_down",
}


def _rename_columns(
    df: pd.DataFrame,
    column_mapping: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Apply default and caller-provided column aliases."""

    mapping = DEFAULT_COLUMN_MAPPING.copy()
    if column_mapping:
        mapping.update(column_mapping)

    renamed = {column: mapping.get(str(column).strip(), str(column).strip()) for column in df.columns}
    return df.rename(columns=renamed)


def _check_required_columns(df: pd.DataFrame) -> None:
    """Raise a clear error when the raw frame lacks required price/volume fields."""

    raw_required = {"date", "open", "high", "low", "close", "volume", "amount"}
    missing = sorted(raw_required - set(df.columns))
    if missing:
        raise DataValidationError(f"missing required daily bar columns: {missing}")


def normalize_daily_bars(
    df: pd.DataFrame,
    symbol: str,
    source: str,
    column_mapping: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Return a DataFrame that follows the standard daily bar schema."""

    if df.empty:
        return pd.DataFrame(columns=DAILY_BAR_COLUMNS)

    normalized = _rename_columns(df.copy(), column_mapping)
    _check_required_columns(normalized)

    normalized["symbol"] = str(symbol)
    normalized["source"] = str(source)
    normalized["date"] = pd.to_datetime(normalized["date"], errors="coerce").dt.normalize()

    for column in NUMERIC_DAILY_BAR_COLUMNS:
        if column in normalized.columns:
            normalized[column] = pd.to_numeric(normalized[column], errors="coerce").astype("float64")

    if "adj_factor" not in normalized.columns:
        normalized["adj_factor"] = pd.NA
    if "paused" not in normalized.columns:
        normalized["paused"] = pd.NA
    if "limit_up" not in normalized.columns:
        normalized["limit_up"] = pd.NA
    if "limit_down" not in normalized.columns:
        normalized["limit_down"] = pd.NA

    normalized = normalized.dropna(subset=["date"])
    normalized = normalized.drop_duplicates(subset=["symbol", "date"], keep="last")
    normalized = normalized.sort_values("date").reset_index(drop=True)

    missing_after_normalize = sorted(set(REQUIRED_DAILY_BAR_COLUMNS) - set(normalized.columns))
    if missing_after_normalize:
        raise DataValidationError(
            f"normalized daily bars are missing required columns: {missing_after_normalize}"
        )

    return normalized[DAILY_BAR_COLUMNS]

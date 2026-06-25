from __future__ import annotations

import re

import numpy as np
import pandas as pd


DAILY_BAR_COLUMNS = [
    # Stable internal schema consumed by factor and backtest modules.
    "symbol",
    "date",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "adj_factor",
    "paused",
    "limit_up",
    "limit_down",
]

KNOWN_INDEX_SYMBOLS = {
    # Major A-share indices whose exchange cannot be inferred reliably by prefix alone.
    "000001": "000001.SH",
    "000016": "000016.SH",
    "000300": "000300.SH",
    "000905": "000905.SH",
    "000852": "000852.SH",
    "399001": "399001.SZ",
    "399006": "399006.SZ",
    "399300": "399300.SZ",
}

COLUMN_ALIASES = {
    # AkShare often returns Chinese column names; internal modules use English names.
    "日期": "date",
    "交易日期": "date",
    "date": "date",
    "股票代码": "symbol",
    "代码": "symbol",
    "symbol": "symbol",
    "开盘": "open",
    "open": "open",
    "最高": "high",
    "high": "high",
    "最低": "low",
    "low": "low",
    "收盘": "close",
    "close": "close",
    "成交量": "volume",
    "volume": "volume",
    "成交额": "amount",
    "amount": "amount",
    "复权因子": "adj_factor",
    "adj_factor": "adj_factor",
    "停牌": "paused",
    "paused": "paused",
    "涨停价": "limit_up",
    "limit_up": "limit_up",
    "跌停价": "limit_down",
    "limit_down": "limit_down",
}


def normalize_symbol(symbol: str) -> str:
    """Normalize stock symbols into the internal 000001.SZ / 600000.SH format."""

    value = str(symbol).strip().upper()
    if re.fullmatch(r"(SH|SZ)\d{6}", value):
        value = f"{value[2:]}.{value[:2]}"
    if re.fullmatch(r"\d{6}\.(SH|SZ)", value):
        return value
    if re.fullmatch(r"\d{6}", value):
        suffix = "SH" if value.startswith(("5", "6", "9")) else "SZ"
        return f"{value}.{suffix}"
    return value


def normalize_index_symbol(symbol: str) -> str:
    """Normalize index symbols, using known index exchange mappings when needed."""

    value = str(symbol).strip().upper()
    if re.fullmatch(r"(SH|SZ)\d{6}", value):
        value = f"{value[2:]}.{value[:2]}"
    if re.fullmatch(r"\d{6}\.(SH|SZ)", value):
        return value
    if re.fullmatch(r"\d{6}", value):
        return KNOWN_INDEX_SYMBOLS.get(value, normalize_symbol(value))
    return value


def _rename_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Translate provider columns to the internal schema where aliases are known."""

    normalized = {column: COLUMN_ALIASES.get(str(column).strip(), column) for column in frame.columns}
    return frame.rename(columns=normalized)


def clean_daily_bars(raw: pd.DataFrame, symbol: str | None = None) -> pd.DataFrame:
    """Convert raw provider bars into the stable daily bar schema."""

    if raw.empty:
        return pd.DataFrame(columns=DAILY_BAR_COLUMNS)

    frame = _rename_columns(raw.copy())
    # Prefer the explicit symbol passed by the caller; provider frames may omit it.
    if symbol is not None:
        frame["symbol"] = normalize_symbol(symbol)
    elif "symbol" in frame.columns:
        frame["symbol"] = frame["symbol"].map(normalize_symbol)
    else:
        raise ValueError("daily bars require a symbol column or an explicit symbol argument")

    required = {"date", "open", "high", "low", "close", "volume"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"missing required daily bar columns: {sorted(missing)}")

    # Force predictable date and numeric dtypes before storage or validation.
    frame["date"] = pd.to_datetime(frame["date"]).dt.normalize()
    for column in ["open", "high", "low", "close", "volume", "amount", "adj_factor"]:
        if column in frame.columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")

    if "amount" not in frame.columns:
        frame["amount"] = np.nan
    if "adj_factor" not in frame.columns:
        frame["adj_factor"] = 1.0
    if "paused" not in frame.columns:
        frame["paused"] = False
    if "limit_up" not in frame.columns:
        frame["limit_up"] = np.nan
    if "limit_down" not in frame.columns:
        frame["limit_down"] = np.nan

    # Drop unusable bars and keep one record per symbol/date to avoid double-counting.
    frame["paused"] = frame["paused"].fillna(False).astype(bool)
    frame = frame.dropna(subset=["date", "open", "high", "low", "close", "volume"])
    frame = frame.drop_duplicates(subset=["symbol", "date"], keep="last")
    frame = frame.sort_values(["symbol", "date"]).reset_index(drop=True)

    return frame[DAILY_BAR_COLUMNS]


def validate_daily_bars(frame: pd.DataFrame) -> list[str]:
    """Return human-readable data quality issues for cleaned daily bars."""

    issues: list[str] = []
    missing = set(DAILY_BAR_COLUMNS) - set(frame.columns)
    if missing:
        issues.append(f"missing columns: {sorted(missing)}")
        return issues

    if frame.empty:
        issues.append("frame is empty")
        return issues

    duplicate_count = frame.duplicated(subset=["symbol", "date"]).sum()
    if duplicate_count:
        issues.append(f"duplicated symbol/date rows: {duplicate_count}")

    invalid_ohlc = frame[
        # high should be no lower than any OHLC value, and low should be no higher.
        (frame["high"] < frame[["open", "close", "low"]].max(axis=1))
        | (frame["low"] > frame[["open", "close", "high"]].min(axis=1))
    ]
    if not invalid_ohlc.empty:
        issues.append(f"invalid OHLC rows: {len(invalid_ohlc)}")

    if frame[["open", "high", "low", "close", "volume"]].isna().any().any():
        issues.append("required numeric fields contain NaN")

    return issues

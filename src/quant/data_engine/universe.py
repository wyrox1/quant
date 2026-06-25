from __future__ import annotations

from pathlib import Path

import pandas as pd

from quant.data_engine.cleaner import normalize_symbol


def normalize_stock_list(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize provider stock-list columns into at least symbol/name columns."""

    columns = {column: str(column).strip() for column in frame.columns}
    normalized = frame.rename(columns=columns).copy()
    if "symbol" not in normalized.columns and "code" in normalized.columns:
        normalized = normalized.rename(columns={"code": "symbol"})
    if "name" not in normalized.columns and "名称" in normalized.columns:
        normalized = normalized.rename(columns={"名称": "name"})
    normalized["symbol"] = normalized["symbol"].map(normalize_symbol)
    # Keep common columns first while preserving any extra provider metadata.
    preferred = [column for column in ["symbol", "name", "market", "list_date"] if column in normalized]
    remaining = [column for column in normalized.columns if column not in preferred]
    return normalized[preferred + remaining].drop_duplicates(subset=["symbol"]).reset_index(drop=True)


def filter_stock_universe(
    frame: pd.DataFrame,
    exclude_st: bool = True,
    min_listed_days: int | None = None,
    as_of_date: str | None = None,
) -> pd.DataFrame:
    """Apply first-stage universe filters used before batch downloads or research."""

    universe = normalize_stock_list(frame)
    if exclude_st and "name" in universe.columns:
        universe = universe.loc[~universe["name"].astype(str).str.contains("ST", case=False, na=False)]

    if min_listed_days is not None and as_of_date is not None and "list_date" in universe.columns:
        list_date = pd.to_datetime(universe["list_date"], errors="coerce")
        age = pd.to_datetime(as_of_date) - list_date
        universe = universe.loc[age.dt.days >= min_listed_days]

    return universe.reset_index(drop=True)


def write_stock_universe(frame: pd.DataFrame, path: str | Path) -> Path:
    """Persist the cleaned stock universe as CSV for reproducible batch runs."""

    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    normalize_stock_list(frame).to_csv(output, index=False)
    return output


def read_stock_universe(path: str | Path) -> pd.DataFrame:
    """Read a previously saved stock universe CSV."""

    return normalize_stock_list(pd.read_csv(path))

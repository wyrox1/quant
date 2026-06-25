"""A-share daily price limit utilities."""

from __future__ import annotations

import pandas as pd

from quant_system.market_rules.china_a import (
    is_beijing_exchange,
    is_chinext,
    is_star_market,
)


def get_price_limit_pct(symbol: str, is_st: bool = False) -> float:
    """Return the first-pass A-share daily price limit percentage."""

    if is_st:
        return 0.05
    if is_beijing_exchange(symbol):
        return 0.30
    if is_chinext(symbol) or is_star_market(symbol):
        return 0.20
    return 0.10


def calculate_limit_prices(prev_close: float, limit_pct: float) -> tuple[float, float]:
    """Calculate rounded limit-up and limit-down prices from previous close."""

    if prev_close <= 0:
        raise ValueError("prev_close must be positive")
    if limit_pct <= 0:
        raise ValueError("limit_pct must be positive")
    return round(prev_close * (1 + limit_pct), 2), round(prev_close * (1 - limit_pct), 2)


def add_price_limit_columns(
    bars: pd.DataFrame,
    is_st_column: str | None = None,
) -> pd.DataFrame:
    """Add prev_close, limit_up, and limit_down columns grouped by symbol."""

    required = {"symbol", "date", "close"}
    missing = sorted(required - set(bars.columns))
    if missing:
        raise ValueError(f"missing columns for price limit calculation: {missing}")

    frame = bars.copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame = frame.sort_values(["symbol", "date"]).reset_index(drop=True)
    frame["prev_close"] = frame.groupby("symbol", dropna=False)["close"].shift(1)

    limit_up: list[float | pd.NA] = []
    limit_down: list[float | pd.NA] = []
    for row in frame.itertuples(index=False):
        prev_close = getattr(row, "prev_close")
        if pd.isna(prev_close) or float(prev_close) <= 0:
            limit_up.append(pd.NA)
            limit_down.append(pd.NA)
            continue

        is_st = False
        if is_st_column and is_st_column in frame.columns:
            is_st = bool(getattr(row, is_st_column))
        up, down = calculate_limit_prices(
            prev_close=float(prev_close),
            limit_pct=get_price_limit_pct(str(row.symbol), is_st=is_st),
        )
        limit_up.append(up)
        limit_down.append(down)

    frame["limit_up"] = limit_up
    frame["limit_down"] = limit_down
    return frame

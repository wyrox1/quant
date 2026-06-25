"""Forward return calculation for factor research."""

from __future__ import annotations

import pandas as pd

from quant_system.factor_research.schema import validate_forward_returns


def _validate_horizons(horizons: list[int]) -> list[int]:
    """Ensure horizons are positive integers."""

    if not horizons:
        raise ValueError("horizons cannot be empty")
    invalid = [horizon for horizon in horizons if not isinstance(horizon, int) or horizon <= 0]
    if invalid:
        raise ValueError(f"horizons must be positive integers: {invalid}")
    return sorted(set(horizons))


def calculate_forward_returns(
    bars: pd.DataFrame,
    horizons: list[int],
    price_col: str = "close",
) -> pd.DataFrame:
    """Calculate close-to-forward-price returns per symbol."""

    clean_horizons = _validate_horizons(horizons)
    required = {"symbol", "date", price_col}
    missing = sorted(required - set(bars.columns))
    if missing:
        raise ValueError(f"missing bar columns for forward returns: {missing}")

    frame = bars.loc[:, ["symbol", "date", price_col]].copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame[price_col] = pd.to_numeric(frame[price_col], errors="coerce").astype("float64")
    frame = frame.dropna(subset=["date"]).sort_values(["symbol", "date"]).reset_index(drop=True)

    rows: list[pd.DataFrame] = []
    for horizon in clean_horizons:
        result = frame.loc[:, ["symbol", "date"]].copy()
        future_price = frame.groupby("symbol", dropna=False)[price_col].shift(-horizon)
        result["horizon"] = horizon
        result["forward_return"] = future_price / frame[price_col] - 1
        rows.append(result)

    return validate_forward_returns(pd.concat(rows, ignore_index=True))

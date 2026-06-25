"""Stop-loss rule helpers."""

from __future__ import annotations

import pandas as pd

from quant_system.risk_engine.schema import validate_risk_frame


def apply_fixed_stop_loss(
    positions: pd.DataFrame,
    latest_prices: pd.DataFrame,
    stop_loss_pct: float,
) -> pd.DataFrame:
    """Apply a fixed stop-loss rule to current positions."""

    if not 0 < stop_loss_pct < 1:
        raise ValueError("stop_loss_pct must be in (0, 1)")

    required_positions = {"symbol", "date", "entry_price", "current_weight"}
    required_prices = {"symbol", "date", "close"}
    missing_positions = sorted(required_positions - set(positions.columns))
    missing_prices = sorted(required_prices - set(latest_prices.columns))
    if missing_positions:
        raise ValueError(f"missing position columns: {missing_positions}")
    if missing_prices:
        raise ValueError(f"missing price columns: {missing_prices}")

    pos = positions.loc[:, ["symbol", "date", "entry_price", "current_weight"]].copy()
    prices = latest_prices.loc[:, ["symbol", "date", "close"]].copy()
    pos["date"] = pd.to_datetime(pos["date"], errors="coerce").dt.normalize()
    prices["date"] = pd.to_datetime(prices["date"], errors="coerce").dt.normalize()
    merged = pos.merge(prices, on=["symbol", "date"], how="left")
    merged["target_weight"] = pd.to_numeric(merged["current_weight"], errors="coerce").fillna(0.0)
    merged["adjusted_weight"] = merged["target_weight"]
    merged["return_since_entry"] = merged["close"] / merged["entry_price"] - 1
    triggered = merged["return_since_entry"] <= -stop_loss_pct
    merged["allowed"] = True
    merged["reason"] = "OK"
    merged.loc[triggered, "allowed"] = False
    merged.loc[triggered, "adjusted_weight"] = 0.0
    merged.loc[triggered, "reason"] = "STOP_LOSS"
    return validate_risk_frame(merged)

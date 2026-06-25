"""Rebalance-difference utilities."""

from __future__ import annotations

import pandas as pd


def _prepare_positions(
    df: pd.DataFrame,
    weight_col: str,
    output_col: str,
) -> pd.DataFrame:
    required = {"symbol", "date", weight_col}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"missing position columns: {missing}")
    frame = df.loc[:, ["symbol", "date", weight_col]].copy()
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame[output_col] = pd.to_numeric(frame[weight_col], errors="coerce").fillna(0.0)
    return frame.loc[:, ["symbol", "date", output_col]]


def calculate_rebalance_orders(
    current_positions: pd.DataFrame,
    target_positions: pd.DataFrame,
    tolerance: float = 1e-12,
) -> pd.DataFrame:
    """Calculate weight deltas between current and target positions."""

    current = _prepare_positions(current_positions, "current_weight", "current_weight")
    target = _prepare_positions(target_positions, "target_weight", "target_weight")
    merged = current.merge(target, on=["symbol", "date"], how="outer").fillna(
        {"current_weight": 0.0, "target_weight": 0.0}
    )
    merged["delta_weight"] = merged["target_weight"] - merged["current_weight"]
    merged["action"] = "HOLD"
    merged.loc[merged["delta_weight"] > tolerance, "action"] = "BUY"
    merged.loc[merged["delta_weight"] < -tolerance, "action"] = "SELL"
    return merged.sort_values(["date", "symbol"]).reset_index(drop=True)

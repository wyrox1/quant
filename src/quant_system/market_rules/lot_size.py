"""Lot-size helpers for A-share style trading constraints."""

from __future__ import annotations

import math


def round_shares_to_lot(
    shares: float,
    lot_size: int = 100,
    side: str = "BUY",
) -> float:
    """Round shares down to a lot multiple while preserving sign."""

    if lot_size <= 0:
        raise ValueError("lot_size must be positive")
    side = side.upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError(f"invalid side: {side}")

    sign = -1.0 if shares < 0 else 1.0
    absolute_shares = abs(float(shares))
    if absolute_shares < lot_size:
        return 0.0
    rounded = math.floor(absolute_shares / lot_size) * lot_size
    return sign * float(rounded)


def is_valid_lot_size(shares: float, lot_size: int = 100) -> bool:
    """Return whether a share quantity is a valid lot multiple."""

    if lot_size <= 0:
        raise ValueError("lot_size must be positive")
    absolute_shares = abs(float(shares))
    return absolute_shares == 0 or absolute_shares % lot_size == 0

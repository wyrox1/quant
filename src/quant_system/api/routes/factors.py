"""Factor metadata routes."""

from __future__ import annotations

from fastapi import APIRouter

from quant_system.api.schemas import FactorInfo


router = APIRouter(prefix="/factors", tags=["factors"])

AVAILABLE_FACTORS = [
    FactorInfo(
        name="ma_20_position",
        provider="custom",
        description="Close price relative to 20-day moving average",
    ),
    FactorInfo(
        name="return_20",
        provider="custom",
        description="20-day close-to-close momentum",
    ),
    FactorInfo(
        name="volatility_20",
        provider="custom",
        description="20-day return volatility",
    ),
    FactorInfo(
        name="volume_ratio_20",
        provider="custom",
        description="Current volume relative to 20-day average volume",
    ),
    FactorInfo(
        name="rsi_14",
        provider="custom",
        description="14-day relative strength index",
    ),
    FactorInfo(
        name="atr_14",
        provider="ta",
        description="14-day average true range",
    ),
]


@router.get("", response_model=list[FactorInfo])
def list_factors() -> list[FactorInfo]:
    """Return currently exposed factor metadata."""

    return AVAILABLE_FACTORS

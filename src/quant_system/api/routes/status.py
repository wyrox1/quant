"""Status routes for the API."""

from __future__ import annotations

from fastapi import APIRouter

from quant_system import __version__
from quant_system.api.schemas import StatusResponse


router = APIRouter(prefix="/status", tags=["status"])

MODULES = [
    "data_source",
    "data_engine",
    "data_quality",
    "market_rules",
    "factor_engine",
    "factor_research",
    "alpha_model",
    "portfolio_engine",
    "risk_engine",
    "backtest_engine",
    "analysis",
    "reports",
]


@router.get("", response_model=StatusResponse)
def get_status() -> StatusResponse:
    """Return a minimal API health check."""

    return StatusResponse(status="ok", version=__version__, modules=MODULES)

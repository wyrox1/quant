"""FastAPI application factory for the quant system API."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from quant_system import __version__
from quant_system.api.routes import backtest, config, data_quality, factors, reports, status


ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]


def create_app() -> FastAPI:
    """Create the FastAPI app without triggering strategy or backtest work."""

    app = FastAPI(title="Quant System API", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(status.router, prefix="/api")
    app.include_router(factors.router, prefix="/api")
    app.include_router(config.router, prefix="/api")
    app.include_router(backtest.router, prefix="/api")
    app.include_router(reports.router, prefix="/api")
    app.include_router(data_quality.router, prefix="/api")
    return app


app = create_app()

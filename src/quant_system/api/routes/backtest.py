"""Mock backtest API routes."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from quant_system.api.schemas import (
    BacktestRunResponse,
    LatestBacktestResponse,
    RunMockBacktestRequest,
    RunRealBacktestRequest,
)
from quant_system.api.state import app_state
from quant_system.config import ConfigLoadError, ConfigValidationError, load_strategy_config
from quant_system.demo.real_data import RealDataDemoError, run_real_data_demo
from quant_system.demo.pipeline import run_e2e_demo


router = APIRouter(prefix="/backtest", tags=["backtest"])


def _validate_relative_path(value: str, *, required_root: str, label: str) -> str:
    """Reject obvious path traversal and enforce a project subdirectory root."""

    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise HTTPException(status_code=400, detail=f"{label} must be a safe relative path")
    root = Path(required_root)
    if path.parts[: len(root.parts)] != root.parts:
        raise HTTPException(status_code=400, detail=f"{label} must be under {required_root}/")
    return str(path)


def _stringify_report_paths(report_paths: dict[str, Path]) -> dict[str, str]:
    """Convert report path values to strings for API responses."""

    return {key: str(path) for key, path in report_paths.items()}


def _float_metrics(metrics: dict[str, float]) -> dict[str, float]:
    """Convert metric values to plain floats."""

    return {key: float(value) for key, value in metrics.items()}


@router.post("/run-mock", response_model=BacktestRunResponse)
def run_mock_backtest(request: RunMockBacktestRequest) -> BacktestRunResponse:
    """Run the existing mock E2E demo and store a small latest-run summary."""

    output_dir = request.output_dir or "reports/backtest/api_mock"
    output_dir = _validate_relative_path(output_dir, required_root="reports", label="output_dir")

    config = None
    if request.config_path:
        config_path = _validate_relative_path(
            request.config_path,
            required_root="configs",
            label="config_path",
        )
        try:
            config = load_strategy_config(config_path)
        except (ConfigLoadError, ConfigValidationError) as exc:
            raise HTTPException(status_code=400, detail=f"invalid config_path: {exc}") from exc

    try:
        result = run_e2e_demo(
            output_dir=output_dir,
            initial_cash=request.initial_cash,
            config=config,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"mock backtest failed: {exc}") from exc

    run_id = str(uuid4())
    report_paths = _stringify_report_paths(result.report_paths)
    metrics = _float_metrics(result.metrics)
    app_state.update(
        run_id=run_id,
        run_type="mock",
        output_dir=output_dir,
        metrics=metrics,
        report_paths=report_paths,
    )
    return BacktestRunResponse(
        run_id=run_id,
        run_type="mock",
        output_dir=output_dir,
        metrics=metrics,
        report_paths=report_paths,
    )


@router.post("/run-real", response_model=BacktestRunResponse)
def run_real_backtest(request: RunRealBacktestRequest) -> BacktestRunResponse:
    """Run the existing real-data demo from local parquet files only."""

    store_dir = request.store_dir
    if request.output_dir is None:
        output_dir = "reports/backtest/api_real"
    else:
        output_dir = _validate_relative_path(
            request.output_dir,
            required_root="reports",
            label="output_dir",
        )

    config = None
    if request.config_path:
        config_path = _validate_relative_path(
            request.config_path,
            required_root="configs",
            label="config_path",
        )
        try:
            config = load_strategy_config(config_path)
        except (ConfigLoadError, ConfigValidationError) as exc:
            raise HTTPException(status_code=400, detail=f"invalid config_path: {exc}") from exc

    try:
        result = run_real_data_demo(
            symbols=request.symbols,
            store_dir=store_dir,
            output_dir=output_dir,
            initial_cash=request.initial_cash,
            config=config,
        )
    except RealDataDemoError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ValueError, ConfigValidationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"real data backtest failed: {exc}") from exc

    run_id = str(uuid4())
    report_paths = _stringify_report_paths(result.report_paths)
    metrics = _float_metrics(result.metrics)
    app_state.update(
        run_id=run_id,
        run_type="real",
        output_dir=output_dir,
        metrics=metrics,
        report_paths=report_paths,
    )
    return BacktestRunResponse(
        run_id=run_id,
        run_type="real",
        output_dir=output_dir,
        metrics=metrics,
        report_paths=report_paths,
    )


@router.get("/latest", response_model=LatestBacktestResponse)
def get_latest_backtest() -> LatestBacktestResponse:
    """Return the latest in-memory mock backtest summary."""

    return LatestBacktestResponse(**app_state.as_dict())

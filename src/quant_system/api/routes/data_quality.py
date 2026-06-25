"""Data quality API routes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException

from quant_system.api.schemas import DataQualityRequest, DataQualityResponse
from quant_system.data_engine.storage import ParquetBarStore
from quant_system.data_quality.checks import run_data_quality_checks
from quant_system.data_quality.report import (
    generate_data_quality_markdown,
    save_data_quality_report,
    summarize_quality_issues,
)
from quant_system.data_quality.schema import DataQualitySchemaError


router = APIRouter(prefix="/data-quality", tags=["data-quality"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
REPORTS_ROOT = PROJECT_ROOT / "reports"


def _resolve_safe_relative_path(path: str, *, label: str) -> Path:
    """Resolve a safe relative project path."""

    candidate = Path(path)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise HTTPException(status_code=400, detail=f"{label} must be a safe relative path")
    return PROJECT_ROOT / candidate


def _resolve_report_output(path: str) -> Path:
    """Resolve and validate a report output path under reports/."""

    resolved = _resolve_safe_relative_path(path, label="output").resolve()
    if not resolved.is_relative_to(REPORTS_ROOT.resolve()):
        raise HTTPException(status_code=400, detail="output must be under reports/")
    return resolved


def _load_local_bars(symbols: list[str], store_dir: str) -> pd.DataFrame:
    """Load parquet bars for symbols without requiring a perfect schema."""

    resolved_store_dir = _resolve_safe_relative_path(store_dir, label="store_dir")
    store = ParquetBarStore(resolved_store_dir)
    frames: list[pd.DataFrame] = []
    missing: list[str] = []
    for symbol in symbols:
        path = store.daily_bar_path(symbol)
        if not path.exists():
            missing.append(symbol)
            continue
        frames.append(pd.read_parquet(path))

    if missing:
        missing_text = ", ".join(missing)
        raise HTTPException(status_code=404, detail=f"local parquet not found for: {missing_text}")
    if not frames:
        raise HTTPException(status_code=400, detail="no parquet files were loaded")

    return pd.concat(frames, ignore_index=True, sort=False)


@router.post("/check", response_model=DataQualityResponse)
def check_data_quality(request: DataQualityRequest) -> DataQualityResponse:
    """Run data quality checks against local parquet files and write reports."""

    output_path = _resolve_report_output(request.output)
    try:
        bars = _load_local_bars(request.symbols, request.store_dir)
        issues = run_data_quality_checks(
            bars,
            max_abs_return=request.max_abs_return,
            max_calendar_gap_days=request.max_calendar_gap_days,
        )
        report = generate_data_quality_markdown(issues)
        saved_report = save_data_quality_report(report, output_path)
        issues_path = saved_report.with_name("issues.csv")
        issues.to_csv(issues_path, index=False)
        summary = summarize_quality_issues(issues)
    except HTTPException:
        raise
    except (DataQualitySchemaError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"data quality check failed: {exc}") from exc

    return DataQualityResponse(
        issue_count=summary["total_issues"],
        error_count=summary["error_count"],
        warning_count=summary["warning_count"],
        report_path=str(saved_report.relative_to(PROJECT_ROOT)),
        issues_path=str(issues_path.relative_to(PROJECT_ROOT)),
    )

"""Reports API routes for latest paths and safe file reads."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query

from quant_system.api.schemas import ReportFileResponse, ReportPathsResponse
from quant_system.api.state import app_state


router = APIRouter(prefix="/reports", tags=["reports"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
REPORTS_ROOT = PROJECT_ROOT / "reports"
MAX_REPORT_FILE_BYTES = 10 * 1024 * 1024


def _content_type_for(path: Path) -> str:
    """Return a simple text content type from a report file extension."""

    suffix = path.suffix.lower()
    if suffix == ".md":
        return "text/markdown"
    if suffix == ".csv":
        return "text/csv"
    if suffix == ".html":
        return "text/html"
    return "text/plain"


def _resolve_report_path(path: str) -> Path:
    """Resolve and validate a reports/ file path."""

    requested = Path(path)
    if requested.is_absolute() or ".." in requested.parts:
        raise HTTPException(status_code=400, detail="path must be a safe relative reports path")

    resolved = (PROJECT_ROOT / requested).resolve()
    reports_root = REPORTS_ROOT.resolve()
    if not resolved.is_relative_to(reports_root):
        raise HTTPException(status_code=400, detail="path must be under reports/")
    return resolved


@router.get("/latest", response_model=ReportPathsResponse)
def get_latest_reports() -> ReportPathsResponse:
    """Return report paths from the latest in-memory backtest run."""

    return ReportPathsResponse(
        has_run=app_state.last_run_id is not None,
        run_id=app_state.last_run_id,
        run_type=app_state.last_run_type,
        report_paths=app_state.report_paths,
    )


@router.get("/file", response_model=ReportFileResponse)
def get_report_file(path: str = Query(..., description="Relative path under reports/")) -> ReportFileResponse:
    """Safely read a text report file from reports/."""

    resolved = _resolve_report_path(path)
    if not resolved.exists() or not resolved.is_file():
        raise HTTPException(status_code=404, detail=f"report file not found: {path}")
    if resolved.stat().st_size > MAX_REPORT_FILE_BYTES:
        raise HTTPException(status_code=413, detail="report file is too large")

    return ReportFileResponse(
        path=path,
        content=resolved.read_text(encoding="utf-8"),
        content_type=_content_type_for(resolved),
    )

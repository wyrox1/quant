"""Pydantic response schemas for the API layer."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class StatusResponse(BaseModel):
    """API health and module inventory response."""

    status: str
    version: str
    modules: list[str]


class FactorInfo(BaseModel):
    """Public metadata for one available factor."""

    name: str
    provider: str
    description: str | None = None


class ConfigResponse(BaseModel):
    """Read-only YAML configuration response."""

    path: str
    data: dict


class RunMockBacktestRequest(BaseModel):
    """Request body for running the local mock backtest demo."""

    output_dir: str | None = None
    initial_cash: float | None = None
    config_path: str | None = None

    @field_validator("initial_cash")
    @classmethod
    def validate_initial_cash(cls, value: float | None) -> float | None:
        """Validate optional initial cash override."""

        if value is not None and value <= 0:
            raise ValueError("initial_cash must be positive")
        return value


class RunRealBacktestRequest(BaseModel):
    """Request body for running a local-parquet real-data backtest demo."""

    symbols: list[str]
    store_dir: str = "data/processed/daily_bars"
    output_dir: str | None = None
    initial_cash: float | None = None
    config_path: str | None = None

    @field_validator("symbols")
    @classmethod
    def validate_symbols(cls, value: list[str]) -> list[str]:
        """Require at least one non-empty symbol."""

        symbols = [symbol.strip() for symbol in value if symbol.strip()]
        if not symbols:
            raise ValueError("symbols cannot be empty")
        return symbols

    @field_validator("store_dir", "output_dir", "config_path")
    @classmethod
    def validate_safe_relative_paths(cls, value: str | None) -> str | None:
        """Reject absolute paths and obvious traversal at schema level."""

        if value is None:
            return None
        from pathlib import Path

        path = Path(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("path must be a safe relative path")
        return value

    @field_validator("output_dir")
    @classmethod
    def validate_output_under_reports(cls, value: str | None) -> str | None:
        """Require output_dir to stay under reports/ when provided."""

        if value is None:
            return None
        from pathlib import Path

        path = Path(value)
        if not path.parts or path.parts[0] != "reports":
            raise ValueError("output_dir must be under reports/")
        return value

    @field_validator("config_path")
    @classmethod
    def validate_config_under_configs(cls, value: str | None) -> str | None:
        """Require config_path to stay under configs/ when provided."""

        if value is None:
            return None
        from pathlib import Path

        path = Path(value)
        if not path.parts or path.parts[0] != "configs":
            raise ValueError("config_path must be under configs/")
        return value

    @field_validator("initial_cash")
    @classmethod
    def validate_initial_cash(cls, value: float | None) -> float | None:
        """Validate optional initial cash override."""

        if value is not None and value <= 0:
            raise ValueError("initial_cash must be positive")
        return value


class BacktestRunResponse(BaseModel):
    """Response returned after a mock backtest run completes."""

    run_id: str
    run_type: str
    output_dir: str
    metrics: dict[str, float]
    report_paths: dict[str, str]


class LatestBacktestResponse(BaseModel):
    """Response for the latest in-memory backtest run summary."""

    has_run: bool
    run_id: str | None = None
    run_type: str | None = None
    output_dir: str | None = None
    metrics: dict[str, float] = Field(default_factory=dict)
    report_paths: dict[str, str] = Field(default_factory=dict)


class ReportPathsResponse(BaseModel):
    """Latest report path summary."""

    has_run: bool
    run_id: str | None = None
    run_type: str | None = None
    report_paths: dict[str, str] = Field(default_factory=dict)


class ReportFileResponse(BaseModel):
    """Text content for a report file under reports/."""

    path: str
    content: str
    content_type: str


class DataQualityRequest(BaseModel):
    """Request body for checking cached local parquet bars."""

    symbols: list[str]
    store_dir: str = "data/processed/daily_bars"
    output: str = "reports/data_quality/report.md"
    max_abs_return: float = 0.25
    max_calendar_gap_days: int = 10

    @field_validator("symbols")
    @classmethod
    def validate_symbols(cls, value: list[str]) -> list[str]:
        """Require at least one non-empty symbol."""

        symbols = [symbol.strip() for symbol in value if symbol.strip()]
        if not symbols:
            raise ValueError("symbols cannot be empty")
        return symbols

    @field_validator("store_dir", "output")
    @classmethod
    def validate_safe_relative_path(cls, value: str) -> str:
        """Reject absolute paths and obvious traversal at schema level."""

        from pathlib import Path

        path = Path(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("path must be a safe relative path")
        return value

    @field_validator("output")
    @classmethod
    def validate_output_under_reports(cls, value: str) -> str:
        """Require output reports to stay under reports/."""

        from pathlib import Path

        path = Path(value)
        if not path.parts or path.parts[0] != "reports":
            raise ValueError("output must be under reports/")
        return value

    @field_validator("max_abs_return")
    @classmethod
    def validate_max_abs_return(cls, value: float) -> float:
        """Validate return threshold."""

        if value <= 0:
            raise ValueError("max_abs_return must be positive")
        return value

    @field_validator("max_calendar_gap_days")
    @classmethod
    def validate_max_calendar_gap_days(cls, value: int) -> int:
        """Validate calendar gap threshold."""

        if value <= 0:
            raise ValueError("max_calendar_gap_days must be positive")
        return value


class DataQualityResponse(BaseModel):
    """Summary of a data quality API run."""

    issue_count: int
    error_count: int
    warning_count: int
    report_path: str
    issues_path: str

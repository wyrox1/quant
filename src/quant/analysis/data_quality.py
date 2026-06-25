from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from quant.data_engine.cleaner import validate_daily_bars


@dataclass(frozen=True)
class DailyBarQualityReport:
    """Compact summary of whether cleaned daily bars are usable."""

    rows: int
    start_date: str | None
    end_date: str | None
    missing_values: dict[str, int]
    duplicate_rows: int
    issues: list[str]


def inspect_daily_bars(frame: pd.DataFrame) -> DailyBarQualityReport:
    """Build a quality report for one cleaned daily-bar frame."""

    dates = pd.to_datetime(frame["date"]) if "date" in frame.columns and not frame.empty else None
    # Duplicate symbol/date rows would break factor calculation and backtest accounting.
    duplicate_rows = (
        int(frame.duplicated(subset=["symbol", "date"]).sum())
        if {"symbol", "date"}.issubset(frame.columns)
        else 0
    )
    return DailyBarQualityReport(
        rows=len(frame),
        start_date=None if dates is None else str(dates.min().date()),
        end_date=None if dates is None else str(dates.max().date()),
        missing_values={column: int(count) for column, count in frame.isna().sum().items()},
        duplicate_rows=duplicate_rows,
        issues=validate_daily_bars(frame),
    )

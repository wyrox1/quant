"""Data quality checks for standardized daily bars."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd

from quant_system.data_engine.schema import REQUIRED_DAILY_BAR_COLUMNS
from quant_system.data_quality.schema import (
    QUALITY_ISSUE_COLUMNS,
    empty_quality_issues,
    validate_quality_issues,
)


def _issue(
    *,
    symbol: Any,
    date: Any,
    check_name: str,
    severity: str,
    message: str,
    value: Any = None,
) -> dict[str, Any]:
    """Build one quality issue row."""

    return {
        "symbol": symbol,
        "date": date,
        "check_name": check_name,
        "severity": severity,
        "message": message,
        "value": value,
    }


def _issue_frame(rows: Iterable[dict[str, Any]]) -> pd.DataFrame:
    """Return validated issues from dictionaries."""

    issue_rows = list(rows)
    if not issue_rows:
        return empty_quality_issues()
    return validate_quality_issues(pd.DataFrame(issue_rows, columns=QUALITY_ISSUE_COLUMNS))


def _has_columns(bars: pd.DataFrame, columns: set[str]) -> bool:
    """Return whether a check has the columns it needs."""

    return columns.issubset(bars.columns)


def check_required_columns(bars: pd.DataFrame) -> pd.DataFrame:
    """Check whether daily bars contain all required schema columns."""

    missing = sorted(set(REQUIRED_DAILY_BAR_COLUMNS) - set(bars.columns))
    return _issue_frame(
        _issue(
            symbol=None,
            date=None,
            check_name="required_columns",
            severity="ERROR",
            message=f"missing required column: {column}",
            value=column,
        )
        for column in missing
    )


def check_duplicate_dates(bars: pd.DataFrame) -> pd.DataFrame:
    """Check duplicate rows by symbol and date."""

    required = {"symbol", "date"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    normalized = bars.loc[:, ["symbol", "date"]].copy()
    normalized["date"] = pd.to_datetime(normalized["date"], errors="coerce").dt.normalize()
    duplicated = (
        normalized.dropna(subset=["date"])
        .groupby(["symbol", "date"], dropna=False)
        .size()
        .reset_index(name="count")
    )
    duplicated = duplicated[duplicated["count"] > 1]

    return _issue_frame(
        _issue(
            symbol=row.symbol,
            date=row.date,
            check_name="duplicate_dates",
            severity="ERROR",
            message="duplicate symbol/date rows",
            value=int(row.count),
        )
        for row in duplicated.itertuples(index=False)
    )


def check_ohlc_consistency(bars: pd.DataFrame) -> pd.DataFrame:
    """Check OHLC relationships and non-positive prices."""

    required = {"symbol", "date", "open", "high", "low", "close"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    rows: list[dict[str, Any]] = []
    frame = bars.loc[:, sorted(required)].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    for column in ["open", "high", "low", "close"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    for row in frame.itertuples(index=False):
        checks = [
            (row.high < row.low, "high is lower than low", f"high={row.high}, low={row.low}"),
            (row.open > row.high, "open is above high", f"open={row.open}, high={row.high}"),
            (row.open < row.low, "open is below low", f"open={row.open}, low={row.low}"),
            (row.close > row.high, "close is above high", f"close={row.close}, high={row.high}"),
            (row.close < row.low, "close is below low", f"close={row.close}, low={row.low}"),
            (row.open <= 0, "open is non-positive", row.open),
            (row.high <= 0, "high is non-positive", row.high),
            (row.low <= 0, "low is non-positive", row.low),
            (row.close <= 0, "close is non-positive", row.close),
        ]
        for failed, message, value in checks:
            if failed:
                rows.append(
                    _issue(
                        symbol=row.symbol,
                        date=row.date,
                        check_name="ohlc_consistency",
                        severity="ERROR",
                        message=message,
                        value=value,
                    )
                )

    return _issue_frame(rows)


def check_volume_amount(bars: pd.DataFrame) -> pd.DataFrame:
    """Check negative and zero volume/amount values."""

    required = {"symbol", "date", "volume", "amount"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    rows: list[dict[str, Any]] = []
    frame = bars.loc[:, sorted(required)].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["volume"] = pd.to_numeric(frame["volume"], errors="coerce")
    frame["amount"] = pd.to_numeric(frame["amount"], errors="coerce")

    for row in frame.itertuples(index=False):
        checks = [
            (row.volume < 0, "ERROR", "volume is negative", row.volume),
            (row.amount < 0, "ERROR", "amount is negative", row.amount),
            (row.volume == 0, "WARNING", "volume is zero", row.volume),
            (row.amount == 0, "WARNING", "amount is zero", row.amount),
        ]
        for failed, severity, message, value in checks:
            if failed:
                rows.append(
                    _issue(
                        symbol=row.symbol,
                        date=row.date,
                        check_name="volume_amount",
                        severity=severity,
                        message=message,
                        value=value,
                    )
                )

    return _issue_frame(rows)


def check_return_outliers(
    bars: pd.DataFrame,
    max_abs_return: float = 0.25,
) -> pd.DataFrame:
    """Check close-to-close returns that exceed a configured threshold."""

    required = {"symbol", "date", "close"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    frame = bars.loc[:, ["symbol", "date", "close"]].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame = frame.dropna(subset=["date"]).sort_values(["symbol", "date"])
    frame["return"] = frame.groupby("symbol", dropna=False)["close"].pct_change()
    outliers = frame[frame["return"].abs() > max_abs_return]

    return _issue_frame(
        _issue(
            symbol=row.symbol,
            date=row.date,
            check_name="return_outlier",
            severity="WARNING",
            message=f"absolute daily return is greater than {max_abs_return:.2%}",
            value=float(row.return_),
        )
        for row in outliers.rename(columns={"return": "return_"}).itertuples(index=False)
    )


def check_date_gaps(
    bars: pd.DataFrame,
    max_calendar_gap_days: int = 10,
) -> pd.DataFrame:
    """Check obvious calendar gaps without requiring a full trading calendar."""

    required = {"symbol", "date"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    frame = bars.loc[:, ["symbol", "date"]].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame = frame.dropna(subset=["date"]).sort_values(["symbol", "date"])
    frame["calendar_gap_days"] = frame.groupby("symbol", dropna=False)["date"].diff().dt.days
    gaps = frame[frame["calendar_gap_days"] > max_calendar_gap_days]

    return _issue_frame(
        _issue(
            symbol=row.symbol,
            date=row.date,
            check_name="date_gap",
            severity="WARNING",
            message=f"calendar gap is greater than {max_calendar_gap_days} days",
            value=int(row.calendar_gap_days),
        )
        for row in gaps.itertuples(index=False)
    )


def check_price_limit_fields(bars: pd.DataFrame) -> pd.DataFrame:
    """Check optional limit_up and limit_down fields when they are present."""

    required = {"symbol", "date", "close", "limit_up", "limit_down"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    rows: list[dict[str, Any]] = []
    frame = bars.loc[:, sorted(required)].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    for column in ["close", "limit_up", "limit_down"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    for row in frame.itertuples(index=False):
        if pd.isna(row.limit_up) or pd.isna(row.limit_down):
            continue
        if row.limit_up <= row.limit_down:
            rows.append(
                _issue(
                    symbol=row.symbol,
                    date=row.date,
                    check_name="price_limit_fields",
                    severity="ERROR",
                    message="limit_up is not greater than limit_down",
                    value=f"limit_up={row.limit_up}, limit_down={row.limit_down}",
                )
            )
        if pd.notna(row.close) and row.close > row.limit_up * 1.001:
            rows.append(
                _issue(
                    symbol=row.symbol,
                    date=row.date,
                    check_name="price_limit_fields",
                    severity="WARNING",
                    message="close is above limit_up tolerance",
                    value=f"close={row.close}, limit_up={row.limit_up}",
                )
            )
        if pd.notna(row.close) and row.close < row.limit_down * 0.999:
            rows.append(
                _issue(
                    symbol=row.symbol,
                    date=row.date,
                    check_name="price_limit_fields",
                    severity="WARNING",
                    message="close is below limit_down tolerance",
                    value=f"close={row.close}, limit_down={row.limit_down}",
                )
            )

    return _issue_frame(rows)


def check_paused_field(bars: pd.DataFrame) -> pd.DataFrame:
    """Check optional paused field values and volume consistency."""

    required = {"symbol", "date", "paused", "volume"}
    if not _has_columns(bars, required) or bars.empty:
        return empty_quality_issues()

    rows: list[dict[str, Any]] = []
    frame = bars.loc[:, sorted(required)].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["volume"] = pd.to_numeric(frame["volume"], errors="coerce")

    for row in frame.itertuples(index=False):
        paused = row.paused
        if pd.isna(paused):
            continue

        normalized: bool | None
        if isinstance(paused, bool):
            normalized = paused
        elif isinstance(paused, int | float) and paused in {0, 1, 0.0, 1.0}:
            normalized = bool(paused)
        else:
            normalized = None

        if normalized is None:
            rows.append(
                _issue(
                    symbol=row.symbol,
                    date=row.date,
                    check_name="paused_field",
                    severity="ERROR",
                    message="paused field must be bool or 0/1",
                    value=paused,
                )
            )
            continue

        if normalized and pd.notna(row.volume) and row.volume > 0:
            rows.append(
                _issue(
                    symbol=row.symbol,
                    date=row.date,
                    check_name="paused_field",
                    severity="WARNING",
                    message="paused is true but volume is positive",
                    value=row.volume,
                )
            )

    return _issue_frame(rows)


def run_data_quality_checks(
    bars: pd.DataFrame,
    max_abs_return: float = 0.25,
    max_calendar_gap_days: int = 10,
) -> pd.DataFrame:
    """Run all daily-bar checks and return a unified issue table."""

    issue_frames = [
        check_required_columns(bars),
        check_duplicate_dates(bars),
        check_ohlc_consistency(bars),
        check_volume_amount(bars),
        check_return_outliers(bars, max_abs_return=max_abs_return),
        check_date_gaps(bars, max_calendar_gap_days=max_calendar_gap_days),
        check_price_limit_fields(bars),
        check_paused_field(bars),
    ]
    non_empty = [frame for frame in issue_frames if not frame.empty]
    if not non_empty:
        return empty_quality_issues()
    return validate_quality_issues(pd.concat(non_empty, ignore_index=True))

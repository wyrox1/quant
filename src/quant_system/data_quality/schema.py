"""Schema helpers for structured data quality issues."""

from __future__ import annotations

import pandas as pd


QUALITY_ISSUE_COLUMNS = [
    "symbol",
    "date",
    "check_name",
    "severity",
    "message",
    "value",
]

VALID_SEVERITIES = {"INFO", "WARNING", "ERROR"}


class DataQualitySchemaError(ValueError):
    """Raised when quality issue output does not match the expected schema."""


def empty_quality_issues() -> pd.DataFrame:
    """Return an empty quality issue table with stable columns."""

    return pd.DataFrame(columns=QUALITY_ISSUE_COLUMNS)


def validate_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and order a quality issue DataFrame."""

    missing = sorted(set(QUALITY_ISSUE_COLUMNS) - set(df.columns))
    if missing:
        raise DataQualitySchemaError(f"quality issues are missing columns: {missing}")

    validated = df.loc[:, QUALITY_ISSUE_COLUMNS].copy()

    invalid_severity = sorted(set(validated["severity"].dropna()) - VALID_SEVERITIES)
    if invalid_severity:
        raise DataQualitySchemaError(
            f"quality issue severity must be one of {sorted(VALID_SEVERITIES)}; "
            f"got {invalid_severity}"
        )

    date_values = validated["date"]
    parsed_dates = pd.to_datetime(date_values, errors="coerce")
    invalid_dates = date_values.notna() & parsed_dates.isna()
    if invalid_dates.any():
        examples = date_values.loc[invalid_dates].head(3).astype(str).tolist()
        raise DataQualitySchemaError(f"quality issue date values cannot be parsed: {examples}")

    validated["date"] = parsed_dates
    return validated

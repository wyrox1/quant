from __future__ import annotations

import pandas as pd
import pytest

from quant_system.data_quality.schema import (
    QUALITY_ISSUE_COLUMNS,
    DataQualitySchemaError,
    validate_quality_issues,
)


def test_quality_issue_schema_validation_orders_columns() -> None:
    """Valid issue frames should be returned with stable column order."""

    issues = pd.DataFrame(
        {
            "message": ["bad price"],
            "severity": ["ERROR"],
            "date": ["2024-01-02"],
            "symbol": ["000001.SZ"],
            "value": [0],
            "check_name": ["ohlc_consistency"],
        }
    )

    validated = validate_quality_issues(issues)

    assert list(validated.columns) == QUALITY_ISSUE_COLUMNS
    assert validated["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02"]


def test_quality_issue_schema_rejects_invalid_severity() -> None:
    """Severity values are intentionally constrained."""

    issues = pd.DataFrame(
        {
            "symbol": ["000001.SZ"],
            "date": ["2024-01-02"],
            "check_name": ["demo"],
            "severity": ["CRITICAL"],
            "message": ["bad severity"],
            "value": [None],
        }
    )

    with pytest.raises(DataQualitySchemaError, match="severity"):
        validate_quality_issues(issues)


def test_quality_issue_schema_rejects_missing_columns() -> None:
    """Missing schema fields should fail clearly."""

    with pytest.raises(DataQualitySchemaError, match="missing columns"):
        validate_quality_issues(pd.DataFrame({"severity": ["ERROR"]}))

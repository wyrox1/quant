from __future__ import annotations

import pandas as pd
import pytest

from quant_system.factor_research.schema import (
    FORWARD_RETURN_COLUMNS,
    FactorResearchSchemaError,
    validate_forward_returns,
    validate_ic_results,
)


def test_validate_forward_returns_orders_columns() -> None:
    """Forward return schema should normalize order and date dtype."""

    raw = pd.DataFrame(
        {
            "forward_return": [0.1],
            "horizon": [1],
            "date": ["2024-01-02"],
            "symbol": ["AAA"],
        }
    )

    validated = validate_forward_returns(raw)

    assert list(validated.columns) == FORWARD_RETURN_COLUMNS
    assert validated["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02"]


def test_schema_validation_missing_columns_raises() -> None:
    """Schema validators should fail clearly on missing fields."""

    with pytest.raises(FactorResearchSchemaError, match="missing IC result columns"):
        validate_ic_results(pd.DataFrame({"date": ["2024-01-02"]}))

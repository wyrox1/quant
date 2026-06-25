from __future__ import annotations

import pandas as pd
import pytest

from quant_system.factor_engine.schema import (
    FACTOR_COLUMNS,
    FactorValidationError,
    validate_factor_frame,
)


def test_validate_factor_frame_orders_columns_and_sorts() -> None:
    raw = pd.DataFrame(
        {
            "factor_value": ["1.5", "2.5"],
            "factor_name": ["return_20", "return_20"],
            "date": ["2024-01-03", "2024-01-02"],
            "symbol": ["000001", "000001"],
            "extra": ["ignored", "ignored"],
        }
    )

    validated = validate_factor_frame(raw)

    assert list(validated.columns) == FACTOR_COLUMNS
    assert validated["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]
    assert validated["factor_value"].dtype == "float64"


def test_validate_factor_frame_rejects_missing_columns() -> None:
    with pytest.raises(FactorValidationError, match="missing factor columns"):
        validate_factor_frame(pd.DataFrame({"symbol": ["000001"]}))

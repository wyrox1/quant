from __future__ import annotations

import pandas as pd
import pytest

from quant_system.portfolio_engine.schema import (
    TARGET_POSITION_COLUMNS,
    PortfolioValidationError,
    validate_target_positions,
)


def test_validate_target_positions_orders_columns_and_sorts() -> None:
    raw = pd.DataFrame(
        {
            "reason": ["BUY", "BUY"],
            "target_weight": ["0.2", "0.1"],
            "date": ["2024-01-01", "2024-01-01"],
            "symbol": ["BBB", "AAA"],
            "extra": ["ignored", "ignored"],
        }
    )

    validated = validate_target_positions(raw)

    assert list(validated.columns) == TARGET_POSITION_COLUMNS
    assert validated["symbol"].tolist() == ["AAA", "BBB"]
    assert validated["target_weight"].dtype == "float64"


def test_validate_target_positions_rejects_negative_weight() -> None:
    raw = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "target_weight": [-0.1],
            "reason": ["BAD"],
        }
    )

    with pytest.raises(PortfolioValidationError, match="cannot be negative"):
        validate_target_positions(raw)


def test_validate_target_positions_rejects_daily_weight_over_one() -> None:
    raw = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-01"],
            "target_weight": [0.6, 0.5],
            "reason": ["BUY", "BUY"],
        }
    )

    with pytest.raises(PortfolioValidationError, match="exceed 1.0"):
        validate_target_positions(raw)

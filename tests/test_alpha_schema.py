from __future__ import annotations

import pandas as pd
import pytest

from quant_system.alpha_model.schema import ALPHA_COLUMNS, AlphaValidationError, validate_alpha_frame


def test_validate_alpha_frame_orders_columns_and_sorts() -> None:
    raw = pd.DataFrame(
        {
            "signal": ["HOLD", "BUY"],
            "rank": ["2", "1"],
            "score": ["0.1", "0.9"],
            "date": ["2024-01-01", "2024-01-01"],
            "symbol": ["BBB", "AAA"],
            "extra": ["ignored", "ignored"],
        }
    )

    validated = validate_alpha_frame(raw)

    assert list(validated.columns) == ALPHA_COLUMNS
    assert validated["rank"].tolist() == [1, 2]
    assert validated["score"].dtype == "float64"


def test_validate_alpha_frame_rejects_invalid_signal() -> None:
    raw = pd.DataFrame(
        {
            "symbol": ["AAA"],
            "date": ["2024-01-01"],
            "score": [1.0],
            "rank": [1],
            "signal": ["WAIT"],
        }
    )

    with pytest.raises(AlphaValidationError, match="invalid alpha signals"):
        validate_alpha_frame(raw)


def test_validate_alpha_frame_rejects_missing_columns() -> None:
    with pytest.raises(AlphaValidationError, match="missing alpha columns"):
        validate_alpha_frame(pd.DataFrame({"symbol": ["AAA"]}))

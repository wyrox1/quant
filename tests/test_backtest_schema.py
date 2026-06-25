from __future__ import annotations

import pandas as pd
import pytest

from quant_system.backtest_engine.schema import (
    BacktestValidationError,
    validate_equity_curve,
    validate_trade_records,
)


def test_validate_equity_curve_orders_and_casts() -> None:
    raw = pd.DataFrame(
        {
            "date": ["2024-01-02", "2024-01-01"],
            "cash": ["100.0", "100.0"],
            "market_value": ["10.0", "0.0"],
            "total_value": ["110.0", "100.0"],
            "daily_return": ["0.1", "0.0"],
        }
    )

    curve = validate_equity_curve(raw)

    assert curve["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-01", "2024-01-02"]
    assert curve["total_value"].dtype == "float64"


def test_validate_trade_records_rejects_invalid_side() -> None:
    raw = pd.DataFrame(
        {
            "date": ["2024-01-01"],
            "symbol": ["AAA"],
            "side": ["WAIT"],
            "price": [10.0],
            "shares": [1.0],
            "notional": [10.0],
            "fee": [0.0],
            "slippage": [0.0],
            "reason": ["TEST"],
        }
    )

    with pytest.raises(BacktestValidationError, match="invalid trade sides"):
        validate_trade_records(raw)

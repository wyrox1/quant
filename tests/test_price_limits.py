from __future__ import annotations

import pandas as pd
import pytest

from quant_system.market_rules.price_limits import (
    add_price_limit_columns,
    calculate_limit_prices,
    get_price_limit_pct,
)


def test_get_price_limit_pct_by_board() -> None:
    """A-share boards have different first-pass daily limit percentages."""

    assert get_price_limit_pct("000001.SZ") == pytest.approx(0.10)
    assert get_price_limit_pct("000001.SZ", is_st=True) == pytest.approx(0.05)
    assert get_price_limit_pct("300750.SZ") == pytest.approx(0.20)
    assert get_price_limit_pct("688001.SH") == pytest.approx(0.20)
    assert get_price_limit_pct("830000.BJ") == pytest.approx(0.30)


def test_calculate_limit_prices_rounds_to_two_decimals() -> None:
    """A-share limit prices are rounded to cents in this first version."""

    assert calculate_limit_prices(prev_close=10.03, limit_pct=0.10) == (11.03, 9.03)


def test_calculate_limit_prices_rejects_non_positive_prev_close() -> None:
    """Bad previous close should fail before generating nonsense limits."""

    with pytest.raises(ValueError, match="prev_close"):
        calculate_limit_prices(prev_close=0.0, limit_pct=0.10)


def test_add_price_limit_columns_groups_by_symbol() -> None:
    """prev_close and limits should not leak across symbols."""

    bars = pd.DataFrame(
        {
            "symbol": ["000001.SZ", "000001.SZ", "300750.SZ", "300750.SZ"],
            "date": ["2024-01-01", "2024-01-02", "2024-01-01", "2024-01-02"],
            "close": [10.0, 11.0, 100.0, 110.0],
        }
    )

    enriched = add_price_limit_columns(bars)

    assert pd.isna(enriched.iloc[0]["prev_close"])
    assert enriched.iloc[1]["prev_close"] == pytest.approx(10.0)
    assert enriched.iloc[1]["limit_up"] == pytest.approx(11.0)
    assert pd.isna(enriched.iloc[2]["prev_close"])
    assert enriched.iloc[3]["limit_up"] == pytest.approx(120.0)

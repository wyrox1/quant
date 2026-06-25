from __future__ import annotations

import pandas as pd
import pytest

from quant_system.factor_research.forward_returns import calculate_forward_returns


def make_bars() -> pd.DataFrame:
    """Return a small two-symbol close series."""

    return pd.DataFrame(
        {
            "symbol": ["AAA", "AAA", "AAA", "BBB", "BBB", "BBB"],
            "date": [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
            ],
            "close": [10.0, 11.0, 12.0, 100.0, 90.0, 80.0],
        }
    )


def test_forward_returns_single_stock() -> None:
    """Forward returns should match close.shift(-h) / close - 1."""

    result = calculate_forward_returns(make_bars().query("symbol == 'AAA'"), horizons=[1])

    first = result.iloc[0]
    assert first["forward_return"] == pytest.approx(0.1)


def test_forward_returns_do_not_cross_symbols() -> None:
    """The last row for one symbol should not use the next symbol's price."""

    result = calculate_forward_returns(make_bars(), horizons=[1])
    aaa_last = result[(result["symbol"] == "AAA") & (result["date"] == pd.Timestamp("2024-01-03"))]

    assert pd.isna(aaa_last.iloc[0]["forward_return"])


def test_forward_returns_multiple_horizons() -> None:
    """Multiple horizons should be returned in long format."""

    result = calculate_forward_returns(make_bars(), horizons=[1, 2])

    assert set(result["horizon"]) == {1, 2}
    horizon_2 = result[
        (result["symbol"] == "AAA")
        & (result["date"] == pd.Timestamp("2024-01-01"))
        & (result["horizon"] == 2)
    ].iloc[0]
    assert horizon_2["forward_return"] == pytest.approx(0.2)


def test_forward_returns_invalid_horizon_raises() -> None:
    """Horizons must be positive integers."""

    with pytest.raises(ValueError, match="positive integers"):
        calculate_forward_returns(make_bars(), horizons=[0])

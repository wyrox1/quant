from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from quant_system.factor_engine.providers.base import FactorProviderError
from quant_system.factor_engine.providers.custom_provider import CustomFactorProvider


def make_mock_bars(days: int = 30) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=days, freq="D")
    frames = []
    for symbol, offset in [("AAA", 0), ("BBB", 100)]:
        close = pd.Series(np.arange(1, days + 1, dtype=float) + offset)
        frames.append(
            pd.DataFrame(
                {
                    "symbol": symbol,
                    "date": dates,
                    "open": close,
                    "high": close + 1,
                    "low": close - 1,
                    "close": close,
                    "volume": np.arange(101, 101 + days, dtype=float) + offset,
                    "amount": (np.arange(101, 101 + days, dtype=float) + offset) * close,
                    "source": "mock",
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def test_ma_20_position_matches_formula() -> None:
    bars = make_mock_bars()
    provider = CustomFactorProvider()

    result = provider.compute(bars, ["ma_20_position"])
    aaa = result[(result["symbol"] == "AAA") & (result["factor_name"] == "ma_20_position")]

    expected = 20 / np.mean(np.arange(1, 21, dtype=float)) - 1
    assert aaa.iloc[19]["factor_value"] == pytest.approx(expected)
    assert pd.isna(aaa.iloc[18]["factor_value"])


def test_return_20_matches_formula() -> None:
    bars = make_mock_bars()
    provider = CustomFactorProvider()

    result = provider.compute(bars, ["return_20"])
    aaa = result[(result["symbol"] == "AAA") & (result["factor_name"] == "return_20")]

    assert aaa.iloc[20]["factor_value"] == pytest.approx(21 / 1 - 1)
    assert pd.isna(aaa.iloc[19]["factor_value"])


def test_volume_ratio_20_matches_formula() -> None:
    bars = make_mock_bars()
    provider = CustomFactorProvider()

    result = provider.compute(bars, ["volume_ratio_20"])
    aaa = result[(result["symbol"] == "AAA") & (result["factor_name"] == "volume_ratio_20")]

    expected = 120 / np.mean(np.arange(101, 121, dtype=float))
    assert aaa.iloc[19]["factor_value"] == pytest.approx(expected)


def test_volatility_20_exists_and_does_not_cross_symbols() -> None:
    bars = make_mock_bars(days=45)
    provider = CustomFactorProvider()

    result = provider.compute(bars, ["volatility_20"])
    aaa = result[(result["symbol"] == "AAA") & (result["factor_name"] == "volatility_20")]
    bbb = result[(result["symbol"] == "BBB") & (result["factor_name"] == "volatility_20")]

    assert len(aaa) == 45
    assert len(bbb) == 45
    assert pd.isna(bbb.iloc[19]["factor_value"])
    assert pd.notna(bbb.iloc[20]["factor_value"])


def test_rsi_14_outputs_values() -> None:
    bars = make_mock_bars(days=30)
    provider = CustomFactorProvider()

    result = provider.compute(bars, ["rsi_14"])

    rsi = result[result["factor_name"] == "rsi_14"]
    assert set(rsi["symbol"]) == {"AAA", "BBB"}
    assert rsi["factor_value"].notna().sum() > 0


def test_custom_provider_missing_required_bars_column_raises() -> None:
    bars = make_mock_bars().drop(columns=["close"])
    provider = CustomFactorProvider()

    with pytest.raises(FactorProviderError, match="missing required bar columns"):
        provider.compute(bars, ["return_20"])

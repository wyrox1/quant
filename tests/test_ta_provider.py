from __future__ import annotations

import numpy as np
import pandas as pd

from quant_system.factor_engine.providers.ta_provider import TAFactorProvider


def make_ta_bars(days: int = 30) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=days, freq="D")
    close = pd.Series(np.linspace(10, 20, days))
    return pd.DataFrame(
        {
            "symbol": "AAA",
            "date": dates,
            "open": close,
            "high": close + 1,
            "low": close - 1,
            "close": close,
            "volume": np.linspace(1000, 1200, days),
            "amount": np.linspace(10000, 15000, days),
            "source": "mock",
        }
    )


def test_ta_provider_computes_rsi_and_atr() -> None:
    provider = TAFactorProvider()

    result = provider.compute(make_ta_bars(), ["rsi_14", "atr_14"])

    assert set(result["factor_name"]) == {"rsi_14", "atr_14"}
    assert len(result) == 60
    assert result["factor_value"].notna().sum() > 0

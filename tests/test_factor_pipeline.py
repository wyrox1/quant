from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from quant_system.factor_engine.pipeline import FactorPipeline, FactorPipelineError
from quant_system.factor_engine.providers.custom_provider import CustomFactorProvider
from quant_system.factor_engine.providers.ta_provider import TAFactorProvider
from quant_system.factor_engine.registry import FactorRegistry, create_default_registry
from quant_system.factor_engine.transforms import cross_sectional_rank, cross_sectional_zscore


def make_pipeline_bars(days: int = 35) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=days, freq="D")
    frames = []
    for symbol, offset in [("AAA", 0), ("BBB", 10), ("CCC", 20)]:
        close = pd.Series(np.linspace(10 + offset, 20 + offset, days))
        frames.append(
            pd.DataFrame(
                {
                    "symbol": symbol,
                    "date": dates,
                    "open": close,
                    "high": close + 1,
                    "low": close - 1,
                    "close": close,
                    "volume": np.linspace(1000 + offset, 1200 + offset, days),
                    "amount": np.linspace(10000 + offset, 15000 + offset, days),
                    "source": "mock",
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def test_factor_pipeline_computes_multiple_custom_factors() -> None:
    registry = create_default_registry()
    pipeline = FactorPipeline(registry, providers={"custom": CustomFactorProvider()})

    result = pipeline.compute(make_pipeline_bars(), ["ma_20_position", "return_20"])

    assert set(result["factor_name"]) == {"ma_20_position", "return_20"}
    assert set(result["symbol"]) == {"AAA", "BBB", "CCC"}


def test_factor_pipeline_merges_multiple_providers() -> None:
    registry = FactorRegistry()
    registry.register("return_20", "custom")
    registry.register("atr_14", "ta")
    pipeline = FactorPipeline(
        registry,
        providers={"custom": CustomFactorProvider(), "ta": TAFactorProvider()},
    )

    result = pipeline.compute(make_pipeline_bars(), ["return_20", "atr_14"])

    assert set(result["factor_name"]) == {"return_20", "atr_14"}


def test_factor_pipeline_unknown_provider_raises() -> None:
    registry = FactorRegistry()
    registry.register("return_20", "missing_provider")
    pipeline = FactorPipeline(registry, providers={"custom": CustomFactorProvider()})

    with pytest.raises(FactorPipelineError, match="provider is not available"):
        pipeline.compute(make_pipeline_bars(), ["return_20"])


def test_cross_sectional_transforms_work_by_date_and_factor() -> None:
    factors = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC"],
            "date": pd.to_datetime(["2024-01-01"] * 3),
            "factor_name": ["return_20"] * 3,
            "factor_value": [1.0, 2.0, 3.0],
        }
    )

    zscored = cross_sectional_zscore(factors)
    ranked = cross_sectional_rank(factors)

    assert zscored["factor_value"].round(6).tolist() == [-1.0, 0.0, 1.0]
    assert ranked["factor_value"].tolist() == [1 / 3, 2 / 3, 1.0]

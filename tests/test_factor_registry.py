from __future__ import annotations

import pytest

from quant_system.factor_engine.registry import (
    FactorRegistry,
    FactorRegistryError,
    create_default_registry,
)


def test_factor_registry_register_get_and_list() -> None:
    registry = FactorRegistry()
    registry.register("return_20", "custom", params={"window": 20})

    spec = registry.get("return_20")

    assert spec.factor_name == "return_20"
    assert spec.provider_name == "custom"
    assert spec.params == {"window": 20}
    assert registry.list_factors() == ["return_20"]


def test_factor_registry_duplicate_without_overwrite_raises() -> None:
    registry = FactorRegistry()
    registry.register("return_20", "custom")

    with pytest.raises(FactorRegistryError, match="already registered"):
        registry.register("return_20", "ta", overwrite=False)


def test_factor_registry_missing_factor_raises() -> None:
    registry = FactorRegistry()

    with pytest.raises(FactorRegistryError, match="not registered"):
        registry.get("unknown")


def test_default_registry_contains_stage_three_factors() -> None:
    registry = create_default_registry()

    assert registry.list_factors() == [
        "ma_20_position",
        "return_20",
        "volatility_20",
        "volume_ratio_20",
        "rsi_14",
        "atr_14",
    ]

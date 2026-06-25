"""Batch factor calculation pipeline."""

from __future__ import annotations

from collections import defaultdict

import pandas as pd

from quant_system.factor_engine.providers.base import FactorProvider
from quant_system.factor_engine.registry import FactorRegistry
from quant_system.factor_engine.schema import validate_factor_frame


class FactorPipelineError(ValueError):
    """Raised when a factor pipeline cannot dispatch requested work."""


class FactorPipeline:
    """Coordinate registry lookup, provider dispatch, and result merging."""

    def __init__(
        self,
        registry: FactorRegistry,
        providers: dict[str, FactorProvider],
    ) -> None:
        self.registry = registry
        self.providers = providers

    def compute(
        self,
        bars: pd.DataFrame,
        factor_names: list[str],
    ) -> pd.DataFrame:
        """Compute requested factors across one or more providers."""

        provider_factors: dict[str, list[str]] = defaultdict(list)
        provider_params: dict[str, dict[str, dict]] = defaultdict(dict)

        for factor_name in factor_names:
            spec = self.registry.get(factor_name)
            if spec.provider_name not in self.providers:
                raise FactorPipelineError(
                    f"provider is not available for factor={factor_name}: {spec.provider_name}"
                )
            provider_factors[spec.provider_name].append(factor_name)
            provider_params[spec.provider_name][factor_name] = spec.params

        frames: list[pd.DataFrame] = []
        for provider_name, names in provider_factors.items():
            provider = self.providers[provider_name]
            frames.append(provider.compute(bars, names, params=provider_params[provider_name]))

        if not frames:
            return validate_factor_frame(pd.DataFrame(columns=["symbol", "date", "factor_name", "factor_value"]))
        return validate_factor_frame(pd.concat(frames, ignore_index=True))

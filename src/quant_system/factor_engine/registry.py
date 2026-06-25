"""Factor registration and lookup."""

from __future__ import annotations

from dataclasses import dataclass, field


class FactorRegistryError(KeyError):
    """Raised when factor registration or lookup fails."""


@dataclass(frozen=True)
class FactorSpec:
    """Configuration describing which provider computes one factor."""

    factor_name: str
    provider_name: str
    params: dict = field(default_factory=dict)


class FactorRegistry:
    """In-memory registry that maps factor names to provider specs."""

    def __init__(self) -> None:
        self._factors: dict[str, FactorSpec] = {}

    def register(
        self,
        factor_name: str,
        provider_name: str,
        params: dict | None = None,
        overwrite: bool = True,
    ) -> None:
        """Register a factor and optionally overwrite an existing registration."""

        if factor_name in self._factors and not overwrite:
            raise FactorRegistryError(f"factor is already registered: {factor_name}")
        self._factors[factor_name] = FactorSpec(
            factor_name=factor_name,
            provider_name=provider_name,
            params=params or {},
        )

    def get(self, factor_name: str) -> FactorSpec:
        """Return the registered spec for one factor."""

        try:
            return self._factors[factor_name]
        except KeyError as exc:
            raise FactorRegistryError(f"factor is not registered: {factor_name}") from exc

    def list_factors(self) -> list[str]:
        """List registered factor names in insertion order."""

        return list(self._factors)


def create_default_registry(use_ta_rsi: bool = False) -> FactorRegistry:
    """Create the default stage-3 factor registry."""

    registry = FactorRegistry()
    registry.register("ma_20_position", "custom")
    registry.register("return_20", "custom")
    registry.register("volatility_20", "custom")
    registry.register("volume_ratio_20", "custom")
    registry.register("rsi_14", "ta" if use_ta_rsi else "custom")
    registry.register("atr_14", "ta")
    return registry

"""Configuration objects for multi-factor alpha scoring."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


class AlphaConfigError(ValueError):
    """Raised when alpha configuration is invalid."""


@dataclass(frozen=True)
class FactorWeight:
    """Weight and direction for one factor in the alpha score."""

    name: str
    weight: float
    direction: int = 1

    def __post_init__(self) -> None:
        if not self.name:
            raise AlphaConfigError("factor name cannot be empty")
        if self.direction not in {1, -1}:
            raise AlphaConfigError("factor direction must be 1 or -1")
        if not isfinite(float(self.weight)):
            raise AlphaConfigError("factor weight must be finite")
        if float(self.weight) < 0:
            raise AlphaConfigError("factor weight cannot be negative")


def normalize_factor_weights(
    factor_weights: list[FactorWeight],
    normalize_weights: bool = True,
) -> list[FactorWeight]:
    """Validate factor weights, reject duplicates, and optionally normalize weights."""

    if not factor_weights:
        raise AlphaConfigError("factor weight configuration cannot be empty")

    names = [factor.name for factor in factor_weights]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise AlphaConfigError(f"duplicate factor weights: {duplicates}")

    if not normalize_weights:
        return factor_weights

    total_weight = sum(float(factor.weight) for factor in factor_weights)
    if total_weight <= 0:
        raise AlphaConfigError("sum of factor weights must be positive")

    return [
        FactorWeight(
            name=factor.name,
            weight=float(factor.weight) / total_weight,
            direction=factor.direction,
        )
        for factor in factor_weights
    ]

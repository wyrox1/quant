from __future__ import annotations

import pytest

from quant_system.alpha_model.config import (
    AlphaConfigError,
    FactorWeight,
    normalize_factor_weights,
)


def test_factor_weight_validates_direction() -> None:
    with pytest.raises(AlphaConfigError, match="direction"):
        FactorWeight("return_20", 1.0, direction=0)


def test_normalize_factor_weights() -> None:
    weights = normalize_factor_weights(
        [
            FactorWeight("return_20", 2.0, 1),
            FactorWeight("volatility_20", 1.0, -1),
        ]
    )

    assert [weight.weight for weight in weights] == pytest.approx([2 / 3, 1 / 3])
    assert weights[1].direction == -1


def test_duplicate_factor_weights_raise() -> None:
    with pytest.raises(AlphaConfigError, match="duplicate"):
        normalize_factor_weights(
            [
                FactorWeight("return_20", 1.0),
                FactorWeight("return_20", 1.0),
            ]
        )


def test_empty_factor_weights_raise() -> None:
    with pytest.raises(AlphaConfigError, match="cannot be empty"):
        normalize_factor_weights([])

from __future__ import annotations

import pytest

from quant_system.config import (
    AlphaConfig,
    BacktestConfig,
    ConfigValidationError,
    FactorConfig,
    PortfolioConfig,
)


def test_factor_config_validates_direction() -> None:
    """Factor direction is intentionally limited to long/short signs."""

    with pytest.raises(ConfigValidationError, match="direction"):
        FactorConfig(name="return_20", weight=1.0, direction=0)


def test_factor_config_validates_weight() -> None:
    """Negative factor weights should fail before scoring."""

    with pytest.raises(ConfigValidationError, match="non-negative"):
        FactorConfig(name="return_20", weight=-0.1)


def test_alpha_config_requires_factors() -> None:
    """Alpha config needs at least one factor."""

    with pytest.raises(ConfigValidationError, match="factors"):
        AlphaConfig(factors=[], top_n=3)


def test_alpha_config_requires_selection_rule() -> None:
    """Selection config needs top_n or top_pct."""

    with pytest.raises(ConfigValidationError, match="top_n or top_pct"):
        AlphaConfig(factors=[FactorConfig(name="return_20", weight=1.0)])


def test_portfolio_config_validates_max_positions() -> None:
    """Portfolio must allow at least one position."""

    with pytest.raises(ConfigValidationError, match="max_positions"):
        PortfolioConfig(max_positions=0)


def test_portfolio_config_validates_weight_range() -> None:
    """Per-position weights must be bounded."""

    with pytest.raises(ConfigValidationError, match="max_weight_per_position"):
        PortfolioConfig(max_weight_per_position=1.2)


def test_backtest_config_validates_initial_cash() -> None:
    """Backtest initial cash must be positive."""

    with pytest.raises(ConfigValidationError, match="initial_cash"):
        BacktestConfig(initial_cash=0)

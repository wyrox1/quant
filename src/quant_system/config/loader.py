"""YAML configuration loading for quant_system experiments."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from quant_system.config.models import (
    AlphaConfig,
    BacktestConfig,
    ConfigValidationError,
    FactorConfig,
    MarketRulesConfig,
    PortfolioConfig,
    ReportsConfig,
    RiskConfig,
    StrategyConfig,
)


class ConfigLoadError(ValueError):
    """Raised when a config file cannot be loaded or parsed."""


def load_yaml(path: Path | str) -> dict[str, Any]:
    """Load a YAML file into a dictionary."""

    config_path = Path(path)
    if not config_path.exists():
        raise ConfigLoadError(f"YAML config file not found: {config_path}")

    try:
        loaded = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigLoadError(f"failed to parse YAML config: {config_path}") from exc

    if loaded is None:
        return {}
    if not isinstance(loaded, dict):
        raise ConfigLoadError(f"YAML config root must be a mapping: {config_path}")
    return loaded


def _require_mapping(config: dict[str, Any], key: str) -> dict[str, Any]:
    value = config.get(key)
    if not isinstance(value, dict):
        raise ConfigLoadError(f"strategy config requires mapping section: {key}")
    return value


def _build_alpha_config(raw: dict[str, Any]) -> AlphaConfig:
    factor_items = raw.get("factors")
    if not isinstance(factor_items, list):
        raise ConfigLoadError("alpha.factors must be a list")
    factors = [FactorConfig(**item) for item in factor_items]
    selection = raw.get("selection", {})
    if not isinstance(selection, dict):
        raise ConfigLoadError("alpha.selection must be a mapping")
    return AlphaConfig(
        factors=factors,
        top_n=selection.get("top_n"),
        top_pct=selection.get("top_pct"),
    )


def load_strategy_config(path: Path | str) -> StrategyConfig:
    """Load and validate a StrategyConfig from YAML."""

    raw = load_yaml(path)
    try:
        alpha = _build_alpha_config(_require_mapping(raw, "alpha"))
        portfolio = PortfolioConfig(**_require_mapping(raw, "portfolio"))
        risk = RiskConfig(**_require_mapping(raw, "risk"))
        backtest = BacktestConfig(**_require_mapping(raw, "backtest"))
        market_rules = MarketRulesConfig(**raw.get("market_rules", {}))
        reports = ReportsConfig(**raw.get("reports", {}))
    except TypeError as exc:
        raise ConfigLoadError(f"invalid strategy config shape: {exc}") from exc
    except ConfigValidationError:
        raise

    return StrategyConfig(
        alpha=alpha,
        portfolio=portfolio,
        risk=risk,
        backtest=backtest,
        market_rules=market_rules,
        reports=reports,
    )


def load_data_config(path: Path | str) -> dict[str, Any]:
    """Load data config as a mapping for scripts that need raw settings."""

    return load_yaml(path)

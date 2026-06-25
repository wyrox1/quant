"""Typed configuration models for reproducible strategy experiments."""

from __future__ import annotations

from dataclasses import dataclass, field


class ConfigValidationError(ValueError):
    """Raised when strategy configuration values are invalid."""


def _check_weight_range(name: str, value: float, *, lower_open: bool = False) -> None:
    """Validate portfolio-style weights."""

    if lower_open:
        valid = 0 < value <= 1
        message = f"{name} must be in (0, 1]"
    else:
        valid = 0 <= value <= 1
        message = f"{name} must be in [0, 1]"
    if not valid:
        raise ConfigValidationError(message)


@dataclass(frozen=True)
class FactorConfig:
    """One factor and its alpha scoring settings."""

    name: str
    weight: float
    direction: int = 1
    provider: str | None = None

    def __post_init__(self) -> None:
        if not self.name:
            raise ConfigValidationError("factor name cannot be empty")
        if self.direction not in {1, -1}:
            raise ConfigValidationError("factor direction must be 1 or -1")
        if self.weight < 0:
            raise ConfigValidationError("factor weight must be non-negative")


@dataclass(frozen=True)
class AlphaConfig:
    """Alpha model configuration."""

    factors: list[FactorConfig]
    top_n: int | None = None
    top_pct: float | None = None

    def __post_init__(self) -> None:
        if not self.factors:
            raise ConfigValidationError("alpha factors cannot be empty")
        if self.top_n is None and self.top_pct is None:
            raise ConfigValidationError("alpha selection requires top_n or top_pct")
        if self.top_n is not None and self.top_pct is not None:
            raise ConfigValidationError("alpha selection should provide only one of top_n or top_pct")
        if self.top_n is not None and self.top_n <= 0:
            raise ConfigValidationError("top_n must be positive")
        if self.top_pct is not None and not 0 < self.top_pct <= 1:
            raise ConfigValidationError("top_pct must be in (0, 1]")


@dataclass(frozen=True)
class PortfolioConfig:
    """Target portfolio construction configuration."""

    method: str = "equal_weight"
    max_positions: int = 10
    max_weight_per_position: float = 0.1
    cash_buffer: float = 0.0

    def __post_init__(self) -> None:
        if self.method != "equal_weight":
            raise ConfigValidationError("portfolio method currently supports only 'equal_weight'")
        if self.max_positions <= 0:
            raise ConfigValidationError("max_positions must be positive")
        _check_weight_range("max_weight_per_position", self.max_weight_per_position, lower_open=True)
        if not 0 <= self.cash_buffer < 1:
            raise ConfigValidationError("cash_buffer must be in [0, 1)")


@dataclass(frozen=True)
class RiskConfig:
    """Risk rule configuration for the demo pipeline."""

    max_weight_per_position: float = 0.1
    stop_loss_pct: float = 0.08
    market_filter: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        _check_weight_range("risk max_weight_per_position", self.max_weight_per_position, lower_open=True)
        _check_weight_range("stop_loss_pct", self.stop_loss_pct, lower_open=True)


@dataclass(frozen=True)
class BacktestConfig:
    """Daily backtest configuration."""

    initial_cash: float = 1_000_000
    commission_rate: float = 0.0003
    slippage_rate: float = 0.0005
    min_commission: float = 5.0
    execution_price: str = "next_open"

    def __post_init__(self) -> None:
        if self.initial_cash <= 0:
            raise ConfigValidationError("initial_cash must be positive")
        if self.commission_rate < 0 or self.slippage_rate < 0 or self.min_commission < 0:
            raise ConfigValidationError("backtest cost parameters cannot be negative")
        if self.execution_price != "next_open":
            raise ConfigValidationError("execution_price currently supports only 'next_open'")


@dataclass(frozen=True)
class MarketRulesConfig:
    """Optional market-rule constraints for backtests."""

    market: str = "china_a"
    enforce_lot_size: bool = False
    lot_size: int = 100
    skip_paused: bool = True
    skip_limit_up_buy: bool = True
    skip_limit_down_sell: bool = True

    def __post_init__(self) -> None:
        if self.lot_size <= 0:
            raise ConfigValidationError("lot_size must be positive")


@dataclass(frozen=True)
class ReportsConfig:
    """Report output configuration."""

    output_dir: str = "reports/backtest/demo"
    export_csv: bool = True
    export_markdown: bool = True
    export_html: bool = True


@dataclass(frozen=True)
class StrategyConfig:
    """Full strategy experiment configuration."""

    alpha: AlphaConfig
    portfolio: PortfolioConfig
    risk: RiskConfig
    backtest: BacktestConfig
    market_rules: MarketRulesConfig = field(default_factory=MarketRulesConfig)
    reports: ReportsConfig = field(default_factory=ReportsConfig)

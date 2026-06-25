"""Daily backtest engine for target-position strategies."""

from quant_system.backtest_engine.broker import BacktestBroker
from quant_system.backtest_engine.engine import BacktestEngine, BacktestResult
from quant_system.backtest_engine.performance import calculate_performance_metrics
from quant_system.backtest_engine.portfolio import BacktestPortfolio
from quant_system.backtest_engine.report import summarize_backtest
from quant_system.backtest_engine.schema import (
    EQUITY_CURVE_COLUMNS,
    POSITION_RECORD_COLUMNS,
    TRADE_RECORD_COLUMNS,
    BacktestValidationError,
    validate_equity_curve,
    validate_position_records,
    validate_trade_records,
)

__all__ = [
    "EQUITY_CURVE_COLUMNS",
    "POSITION_RECORD_COLUMNS",
    "TRADE_RECORD_COLUMNS",
    "BacktestBroker",
    "BacktestEngine",
    "BacktestPortfolio",
    "BacktestResult",
    "BacktestValidationError",
    "calculate_performance_metrics",
    "summarize_backtest",
    "validate_equity_curve",
    "validate_position_records",
    "validate_trade_records",
]

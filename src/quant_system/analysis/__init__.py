"""Analysis utilities for backtest outputs."""

from quant_system.analysis.equity import (
    calculate_drawdown,
    calculate_equity_summary,
    prepare_drawdown_plot_data,
    prepare_equity_plot_data,
)
from quant_system.analysis.positions import calculate_position_counts, calculate_position_summary
from quant_system.analysis.returns import calculate_period_returns
from quant_system.analysis.trades import calculate_trade_summary, summarize_trades_by_symbol

__all__ = [
    "calculate_drawdown",
    "calculate_equity_summary",
    "calculate_period_returns",
    "calculate_position_counts",
    "calculate_position_summary",
    "calculate_trade_summary",
    "prepare_drawdown_plot_data",
    "prepare_equity_plot_data",
    "summarize_trades_by_symbol",
]

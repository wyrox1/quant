"""Lightweight text reports for backtest results."""

from __future__ import annotations

from quant_system.backtest_engine.engine import BacktestResult


def summarize_backtest(result: BacktestResult) -> str:
    """Return a compact text summary of a backtest result."""

    equity = result.equity_curve
    initial_value = float(equity["total_value"].iloc[0]) if not equity.empty else 0.0
    final_value = float(equity["total_value"].iloc[-1]) if not equity.empty else 0.0
    metrics = result.metrics
    return "\n".join(
        [
            "Backtest Summary",
            f"Initial value: {initial_value:.2f}",
            f"Final value: {final_value:.2f}",
            f"Total return: {metrics.get('total_return', 0.0):.2%}",
            f"Annualized return: {metrics.get('annualized_return', 0.0):.2%}",
            f"Sharpe ratio: {metrics.get('sharpe_ratio', 0.0):.2f}",
            f"Max drawdown: {metrics.get('max_drawdown', 0.0):.2%}",
            f"Trade count: {len(result.trades)}",
        ]
    )

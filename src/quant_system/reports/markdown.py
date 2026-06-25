"""Markdown report generation for backtest outputs."""

from __future__ import annotations

from pathlib import Path
import math

import pandas as pd

from quant_system.analysis.equity import calculate_equity_summary
from quant_system.analysis.positions import calculate_position_summary
from quant_system.analysis.trades import calculate_trade_summary


def _format_pct(value: float | int | None) -> str:
    number = float(value or 0.0)
    if not math.isfinite(number):
        number = 0.0
    return f"{number:.2%}"


def _format_number(value: float | int | None) -> str:
    number = float(value or 0.0)
    if not math.isfinite(number):
        number = 0.0
    return f"{number:,.2f}"


def generate_markdown_report(
    equity_curve: pd.DataFrame,
    positions: pd.DataFrame,
    trades: pd.DataFrame,
    metrics: dict[str, float] | None = None,
    title: str = "Backtest Report",
) -> str:
    """Generate a compact Markdown report from backtest output tables."""

    metrics = metrics or {}
    equity_summary = calculate_equity_summary(equity_curve)
    trade_summary = calculate_trade_summary(trades)
    position_summary = calculate_position_summary(positions)

    return "\n".join(
        [
            f"# {title}",
            "",
            "## Performance Summary",
            f"- Initial Value: {_format_number(equity_summary['initial_value'])}",
            f"- Final Value: {_format_number(equity_summary['final_value'])}",
            f"- Total Return: {_format_pct(metrics.get('total_return', equity_summary['total_return']))}",
            f"- Annualized Return: {_format_pct(metrics.get('annualized_return', 0.0))}",
            f"- Sharpe Ratio: {_format_number(metrics.get('sharpe_ratio', 0.0))}",
            f"- Max Drawdown: {_format_pct(metrics.get('max_drawdown', equity_summary['max_drawdown']))}",
            "",
            "## Equity Summary",
            f"- Best Day: {_format_pct(equity_summary['best_day'])}",
            f"- Worst Day: {_format_pct(equity_summary['worst_day'])}",
            f"- Positive Days: {equity_summary['positive_days']}",
            f"- Negative Days: {equity_summary['negative_days']}",
            "",
            "## Trade Summary",
            f"- Trade Count: {trade_summary['trade_count']}",
            f"- Buy Count: {trade_summary['buy_count']}",
            f"- Sell Count: {trade_summary['sell_count']}",
            f"- Total Fee: {_format_number(trade_summary['total_fee'])}",
            f"- Total Slippage: {_format_number(trade_summary['total_slippage'])}",
            "",
            "## Position Summary",
            f"- Avg Position Count: {_format_number(position_summary['avg_position_count'])}",
            f"- Max Position Count: {_format_number(position_summary['max_position_count'])}",
            f"- Avg Exposure: {_format_pct(position_summary['avg_exposure'])}",
            f"- Max Exposure: {_format_pct(position_summary['max_exposure'])}",
            "",
            "## Notes",
            "- This report is generated from backtest outputs.",
            "",
        ]
    )


def save_markdown_report(content: str, output_path: Path | str) -> Path:
    """Save Markdown content and return the written path."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path

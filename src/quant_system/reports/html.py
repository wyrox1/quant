"""Static HTML report generation for backtest outputs."""

from __future__ import annotations

import html
import math
from pathlib import Path

import pandas as pd

from quant_system.analysis.positions import calculate_position_counts, calculate_position_summary
from quant_system.analysis.returns import calculate_period_returns
from quant_system.analysis.trades import calculate_trade_summary
from quant_system.reports.charts import (
    create_drawdown_figure,
    create_equity_curve_figure,
    create_period_returns_figure,
    create_position_count_figure,
)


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


def _summary_table(rows: list[tuple[str, str]]) -> str:
    body = "\n".join(
        f"<tr><th>{html.escape(label)}</th><td>{html.escape(value)}</td></tr>" for label, value in rows
    )
    return f"<table>{body}</table>"


def _figure_html(fig, include_plotlyjs: bool | str) -> str:
    return fig.to_html(full_html=False, include_plotlyjs=include_plotlyjs)


def generate_html_report(
    equity_curve: pd.DataFrame,
    positions: pd.DataFrame,
    trades: pd.DataFrame,
    metrics: dict[str, float] | None = None,
    title: str = "Backtest Report",
) -> str:
    """Generate a static HTML report with Plotly charts and summary tables."""

    metrics = metrics or {}
    monthly_returns = calculate_period_returns(equity_curve, freq="ME")
    position_counts = calculate_position_counts(positions)
    trade_summary = calculate_trade_summary(trades)
    position_summary = calculate_position_summary(positions)

    charts = [
        _figure_html(create_equity_curve_figure(equity_curve), include_plotlyjs=True),
        _figure_html(create_drawdown_figure(equity_curve), include_plotlyjs=False),
        _figure_html(
            create_period_returns_figure(monthly_returns, title="Monthly Returns"),
            include_plotlyjs=False,
        ),
        _figure_html(create_position_count_figure(position_counts), include_plotlyjs=False),
    ]

    performance_table = _summary_table(
        [
            ("Total Return", _format_pct(metrics.get("total_return", 0.0))),
            ("Annualized Return", _format_pct(metrics.get("annualized_return", 0.0))),
            ("Sharpe Ratio", _format_number(metrics.get("sharpe_ratio", 0.0))),
            ("Max Drawdown", _format_pct(metrics.get("max_drawdown", 0.0))),
        ]
    )
    trade_table = _summary_table(
        [
            ("Trade Count", str(trade_summary["trade_count"])),
            ("Buy Count", str(trade_summary["buy_count"])),
            ("Sell Count", str(trade_summary["sell_count"])),
            ("Total Fee", _format_number(trade_summary["total_fee"])),
            ("Total Slippage", _format_number(trade_summary["total_slippage"])),
        ]
    )
    position_table = _summary_table(
        [
            ("Avg Position Count", _format_number(position_summary["avg_position_count"])),
            ("Max Position Count", _format_number(position_summary["max_position_count"])),
            ("Avg Exposure", _format_pct(position_summary["avg_exposure"])),
            ("Max Exposure", _format_pct(position_summary["max_exposure"])),
        ]
    )

    safe_title = html.escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{safe_title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 32px; color: #1f2937; }}
    h1, h2 {{ color: #111827; }}
    section {{ margin-bottom: 32px; }}
    table {{ border-collapse: collapse; min-width: 360px; }}
    th, td {{ border: 1px solid #d1d5db; padding: 8px 10px; text-align: left; }}
    th {{ background: #f3f4f6; }}
    .note {{ color: #4b5563; }}
  </style>
</head>
<body>
  <h1>{safe_title}</h1>
  <section>
    <h2>Performance Summary</h2>
    {performance_table}
  </section>
  <section>
    <h2>Equity Curve</h2>
    {charts[0]}
  </section>
  <section>
    <h2>Drawdown</h2>
    {charts[1]}
  </section>
  <section>
    <h2>Monthly Returns</h2>
    {charts[2]}
  </section>
  <section>
    <h2>Position Count / Exposure</h2>
    {charts[3]}
  </section>
  <section>
    <h2>Trade Summary</h2>
    {trade_table}
  </section>
  <section>
    <h2>Position Summary</h2>
    {position_table}
  </section>
  <section>
    <h2>Notes</h2>
    <p class="note">This static HTML report is generated from backtest outputs.</p>
  </section>
</body>
</html>
"""


def save_html_report(content: str, output_path: Path | str) -> Path:
    """Save HTML content and return the written path."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path

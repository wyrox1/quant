from __future__ import annotations

import pandas as pd

from quant_system.reports.markdown import generate_markdown_report, save_markdown_report


def make_equity_curve() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=2),
            "cash": [100.0, 110.0],
            "market_value": [0.0, 0.0],
            "total_value": [100.0, 110.0],
            "daily_return": [0.0, 0.1],
        }
    )


def make_trades() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2024-01-01"],
            "symbol": ["AAA"],
            "side": ["BUY"],
            "price": [10.0],
            "shares": [10.0],
            "notional": [100.0],
            "fee": [1.0],
            "slippage": [0.5],
            "reason": ["BUY"],
        }
    )


def make_positions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2024-01-01"],
            "symbol": ["AAA"],
            "shares": [10.0],
            "close": [10.0],
            "market_value": [100.0],
            "weight": [0.5],
        }
    )


def test_generate_markdown_report_contains_key_sections() -> None:
    report = generate_markdown_report(
        equity_curve=make_equity_curve(),
        positions=make_positions(),
        trades=make_trades(),
        metrics={"total_return": 0.1, "annualized_return": 0.2, "sharpe_ratio": 1.5},
    )

    assert "# Backtest Report" in report
    assert "## Performance Summary" in report
    assert "## Trade Summary" in report
    assert "## Position Summary" in report
    assert "This report is generated from backtest outputs." in report


def test_save_markdown_report(tmp_path) -> None:
    path = save_markdown_report("# Test\n", tmp_path / "nested" / "report.md")

    assert path.exists()
    assert path.read_text(encoding="utf-8") == "# Test\n"

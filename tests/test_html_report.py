from __future__ import annotations

import pandas as pd

from quant_system.demo import run_e2e_demo
from quant_system.reports.html import generate_html_report, save_html_report


def make_equity_curve() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=3),
            "cash": [100.0, 110.0, 105.0],
            "market_value": [0.0, 0.0, 0.0],
            "total_value": [100.0, 110.0, 105.0],
            "daily_return": [0.0, 0.1, -105 / 110 + 1],
        }
    )


def make_positions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "symbol": ["AAA", "BBB", "AAA"],
            "shares": [10.0, 20.0, 10.0],
            "close": [10.0, 20.0, 11.0],
            "market_value": [100.0, 400.0, 110.0],
            "weight": [0.1, 0.4, 0.2],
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


def test_generate_html_report_contains_key_sections() -> None:
    html = generate_html_report(
        equity_curve=make_equity_curve(),
        positions=make_positions(),
        trades=make_trades(),
        metrics={"total_return": 0.05, "max_drawdown": -0.02, "sharpe_ratio": 1.2},
        title="Demo HTML Report",
    )

    assert "Demo HTML Report" in html
    assert "Performance Summary" in html
    assert "Equity Curve" in html
    assert "Drawdown" in html
    assert "Trade Summary" in html


def test_save_html_report(tmp_path) -> None:
    path = save_html_report("<html><body>ok</body></html>", tmp_path / "report.html")

    assert path.exists()
    assert "ok" in path.read_text(encoding="utf-8")


def test_demo_pipeline_outputs_html_report(tmp_path) -> None:
    result = run_e2e_demo(output_dir=tmp_path)

    assert "html_report" in result.report_paths
    assert result.report_paths["html_report"].exists()

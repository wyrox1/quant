"""Run the E2E demo from locally cached real-market parquet bars."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")

from quant_system.config import load_strategy_config
from quant_system.demo import run_real_data_demo
from quant_system.demo.real_data import RealDataDemoError


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for the real-data demo."""

    parser = argparse.ArgumentParser(description="Run real-data E2E demo from local parquet bars.")
    parser.add_argument("--symbols", nargs="+", required=True)
    parser.add_argument("--store-dir", default="data/processed/daily_bars")
    parser.add_argument("--config", help="Optional strategy YAML config")
    parser.add_argument("--output-dir")
    parser.add_argument("--initial-cash", type=float)
    parser.add_argument("--no-html", action="store_true", help="Skip static HTML report generation")
    return parser.parse_args(argv)


def main() -> None:
    """Run real-data demo and print generated artifacts."""

    args = parse_args()
    config = load_strategy_config(args.config) if args.config else None
    try:
        result = run_real_data_demo(
            symbols=args.symbols,
            store_dir=args.store_dir,
            output_dir=args.output_dir,
            initial_cash=args.initial_cash,
            export_html=False if args.no_html else None,
            config=config,
        )
    except RealDataDemoError as exc:
        raise SystemExit(f"{exc}") from exc

    print("Real data demo completed")
    if "markdown" in result.report_paths:
        print(f"Report: {result.report_paths['markdown']}")
    if "html_report" in result.report_paths:
        print(f"HTML report: {result.report_paths['html_report']}")
    if "equity_curve" in result.report_paths:
        print(f"Equity curve: {result.report_paths['equity_curve']}")
    if "trades" in result.report_paths:
        print(f"Trades: {result.report_paths['trades']}")
    if "positions" in result.report_paths:
        print(f"Positions: {result.report_paths['positions']}")


if __name__ == "__main__":
    main()

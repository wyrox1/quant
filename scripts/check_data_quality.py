"""Check local parquet daily bars and generate a data quality report."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")

import pandas as pd

from quant_system.data_engine.storage import ParquetBarStore
from quant_system.data_quality import (
    generate_data_quality_markdown,
    run_data_quality_checks,
    save_data_quality_report,
    summarize_quality_issues,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for local data quality checks."""

    parser = argparse.ArgumentParser(description="Check cached local parquet daily bars.")
    parser.add_argument("--symbols", nargs="+", required=True)
    parser.add_argument("--store-dir", default="data/processed/daily_bars")
    parser.add_argument("--output", default="reports/data_quality/report.md")
    parser.add_argument("--max-abs-return", type=float, default=0.25)
    parser.add_argument("--max-calendar-gap-days", type=int, default=10)
    return parser.parse_args(argv)


def load_local_bars(symbols: list[str], store_dir: Path | str) -> pd.DataFrame:
    """Load local parquet files without requiring a perfect schema first."""

    store = ParquetBarStore(store_dir)
    frames: list[pd.DataFrame] = []
    missing_symbols: list[str] = []
    for symbol in symbols:
        path = store.daily_bar_path(symbol)
        if not path.exists():
            missing_symbols.append(symbol)
            continue
        frames.append(pd.read_parquet(path))

    if missing_symbols:
        missing_text = ", ".join(missing_symbols)
        raise FileNotFoundError(
            f"local parquet not found for {missing_text}; run scripts/fetch_real_bars.py first"
        )
    if not frames:
        raise ValueError("no parquet files were loaded")

    bars = pd.concat(frames, ignore_index=True, sort=False)
    sort_columns = [column for column in ["symbol", "date"] if column in bars.columns]
    if sort_columns:
        bars = bars.sort_values(sort_columns).reset_index(drop=True)
    return bars


def main() -> None:
    """Run data quality checks and write Markdown plus CSV outputs."""

    args = parse_args()
    try:
        bars = load_local_bars(args.symbols, args.store_dir)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc

    issues = run_data_quality_checks(
        bars,
        max_abs_return=args.max_abs_return,
        max_calendar_gap_days=args.max_calendar_gap_days,
    )
    report = generate_data_quality_markdown(issues)
    report_path = save_data_quality_report(report, args.output)

    csv_path = report_path.with_name("issues.csv")
    issues.to_csv(csv_path, index=False)

    summary = summarize_quality_issues(issues)
    print("Data quality check completed")
    print(f"Report: {report_path}")
    print(f"Issues CSV: {csv_path}")
    print(f"Total issues: {summary['total_issues']}")
    print(f"Errors: {summary['error_count']}")
    print(f"Warnings: {summary['warning_count']}")
    print(f"Info: {summary['info_count']}")


if __name__ == "__main__":
    main()

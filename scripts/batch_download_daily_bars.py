"""Batch-download stock daily bars and write a data-quality CSV report."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
# Disable Arrow CPU feature probing in restricted sandboxes where sysctl may be blocked.
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")

import pandas as pd
from loguru import logger

from quant.analysis.data_quality import inspect_daily_bars
from quant.config import load_settings
from quant.data_engine import DailyBarLoader, ParquetDailyBarStore, normalize_symbol
from quant.data_source import AkShareDataSource


def parse_symbol_values(values: list[str] | None) -> list[str]:
    """Parse symbols supplied as spaces, commas, or a mix of both."""

    if not values:
        return []

    symbols: list[str] = []
    for value in values:
        for item in value.split(","):
            symbol = item.strip()
            if symbol:
                symbols.append(normalize_symbol(symbol))
    return symbols


def read_symbol_file(path: str | Path | None) -> list[str]:
    """Read symbols from a text/CSV file, ignoring blank lines and comments."""

    if path is None:
        return []

    symbols: list[str] = []
    with Path(path).open("r", encoding="utf-8") as file:
        for line in file:
            symbol = line.strip()
            if not symbol or symbol.startswith("#"):
                continue
            symbols.append(normalize_symbol(symbol.split(",")[0]))
    return symbols


def unique_symbols(symbols: list[str]) -> list[str]:
    """Deduplicate symbols while preserving user-specified order."""

    seen: set[str] = set()
    unique: list[str] = []
    for symbol in symbols:
        if symbol not in seen:
            unique.append(symbol)
            seen.add(symbol)
    return unique


def parse_args() -> argparse.Namespace:
    """Define the batch downloader command-line interface."""

    parser = argparse.ArgumentParser(
        description="Batch download daily bars and write a data quality report."
    )
    parser.add_argument(
        "--symbols",
        nargs="*",
        help="Symbols separated by spaces or commas, e.g. 000001.SZ 600000.SH",
    )
    parser.add_argument("--symbol-file", help="Text/CSV file with one symbol per line")
    parser.add_argument("--start", required=True, help="Start date, e.g. 2024-01-01")
    parser.add_argument("--end", required=True, help="End date, e.g. 2024-03-31")
    parser.add_argument("--force", action="store_true", help="Redownload even if local data exists")
    parser.add_argument("--limit", type=int, help="Only process the first N symbols")
    parser.add_argument("--stop-on-error", action="store_true", help="Stop when one symbol fails")
    parser.add_argument("--verbose-errors", action="store_true", help="Print full tracebacks for failures")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--report", default="reports/daily/data_quality_report.csv")
    return parser.parse_args()


def build_report_row(
    symbol: str,
    status: str,
    frame: pd.DataFrame,
    message: str = "",
) -> dict[str, str | int]:
    """Convert a successful symbol result into one CSV row."""

    report = inspect_daily_bars(frame)
    return {
        "symbol": symbol,
        "status": status,
        "rows": report.rows,
        "start_date": report.start_date or "",
        "end_date": report.end_date or "",
        "duplicate_rows": report.duplicate_rows,
        "issues": "; ".join(report.issues),
        "missing_values": json.dumps(report.missing_values, ensure_ascii=False),
        "message": message,
    }


def build_error_row(symbol: str, message: str) -> dict[str, str | int]:
    """Convert a failed symbol result into one CSV row."""

    return {
        "symbol": symbol,
        "status": "error",
        "rows": 0,
        "start_date": "",
        "end_date": "",
        "duplicate_rows": 0,
        "issues": "download_or_read_failed",
        "missing_values": "{}",
        "message": message,
    }


def main() -> None:
    """Run the full batch download/check/report workflow."""

    args = parse_args()
    symbols = unique_symbols(parse_symbol_values(args.symbols) + read_symbol_file(args.symbol_file))
    if args.limit is not None:
        symbols = symbols[: args.limit]
    if not symbols:
        raise SystemExit("No symbols provided. Use --symbols or --symbol-file.")

    settings = load_settings(args.config)
    source = AkShareDataSource(adjustment=settings.data_source.adjustment)
    store = ParquetDailyBarStore(settings.data.daily_bar_dir)
    loader = DailyBarLoader(source=source, store=store)

    rows: list[dict[str, str | int]] = []
    for index, symbol in enumerate(symbols, start=1):
        try:
            # Existing local data is trusted by default; use --force to refresh.
            if store.exists(symbol) and not args.force:
                frame = store.read(symbol, start_date=args.start, end_date=args.end)
                status = "skipped_existing"
                message = str(store.path_for(symbol))
            else:
                frame = loader.download_and_store(symbol, args.start, args.end)
                status = "downloaded"
                message = str(store.path_for(symbol))

            rows.append(build_report_row(symbol, status, frame, message))
            logger.info("[{}/{}] {} {} rows={}", index, len(symbols), symbol, status, len(frame))
        except Exception as exc:
            # Batch jobs should continue by default; the CSV captures failures for review.
            rows.append(build_error_row(symbol, str(exc)))
            if args.verbose_errors:
                logger.exception("[{}/{}] {} failed", index, len(symbols), symbol)
            else:
                logger.error("[{}/{}] {} failed: {}", index, len(symbols), symbol, exc)
            if args.stop_on_error:
                break

    output = Path(args.report)
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output, index=False)
    logger.info("wrote report: {}", output)


if __name__ == "__main__":
    main()

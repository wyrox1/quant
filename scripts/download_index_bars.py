"""Download and store daily bars for a single index symbol."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
# Disable Arrow CPU feature probing in restricted sandboxes where sysctl may be blocked.
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")

from loguru import logger

from quant.analysis.data_quality import inspect_daily_bars
from quant.config import load_settings
from quant.data_engine import DailyBarLoader, ParquetIndexBarStore, normalize_index_symbol
from quant.data_source import AkShareDataSource


def parse_args() -> argparse.Namespace:
    """Define CLI arguments for one-symbol index downloading."""

    parser = argparse.ArgumentParser(description="Download and store one index's daily bars.")
    parser.add_argument("symbol", help="Index symbol such as 000300.SH or 399006.SZ")
    parser.add_argument("--start", required=True, help="Start date, e.g. 2024-01-01")
    parser.add_argument("--end", required=True, help="End date, e.g. 2024-03-31")
    parser.add_argument("--config", default="configs/default.yaml")
    return parser.parse_args()


def main() -> None:
    """Fetch one index from AkShare and persist it through the index store."""

    args = parse_args()
    settings = load_settings(args.config)
    symbol = normalize_index_symbol(args.symbol)
    source = AkShareDataSource(adjustment=settings.data_source.adjustment)
    store = ParquetIndexBarStore(settings.data.index_bar_dir)
    loader = DailyBarLoader(source=source, store=store)

    frame = loader.download_index_and_store(symbol, args.start, args.end)
    report = inspect_daily_bars(frame)
    logger.info("stored {} rows at {}", len(frame), store.path_for(symbol))
    logger.info("quality rows={} issues={}", report.rows, report.issues)


if __name__ == "__main__":
    main()

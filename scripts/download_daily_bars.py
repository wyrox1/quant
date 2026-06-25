"""Download and store daily bars for a single stock symbol."""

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

from quant.config import load_settings
from quant.data_engine import DailyBarLoader, ParquetDailyBarStore
from quant.data_source import AkShareDataSource


def parse_args() -> argparse.Namespace:
    """Define CLI arguments for one-symbol stock downloading."""

    parser = argparse.ArgumentParser(description="Download and store one symbol's daily bars.")
    parser.add_argument("symbol", help="Symbol such as 000001.SZ or 600000.SH")
    parser.add_argument("--start", required=True, help="Start date, e.g. 2024-01-01")
    parser.add_argument("--end", required=True, help="End date, e.g. 2024-03-31")
    parser.add_argument("--config", default="configs/default.yaml")
    return parser.parse_args()


def main() -> None:
    """Fetch one stock from AkShare and persist it through the standard store."""

    args = parse_args()
    settings = load_settings(args.config)
    source = AkShareDataSource(adjustment=settings.data_source.adjustment)
    store = ParquetDailyBarStore(settings.data.daily_bar_dir)
    loader = DailyBarLoader(source=source, store=store)

    frame = loader.download_and_store(args.symbol, args.start, args.end)
    logger.info("stored {} rows at {}", len(frame), store.path_for(args.symbol))


if __name__ == "__main__":
    main()

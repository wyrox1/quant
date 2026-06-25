"""Manual script for fetching one symbol through the stage-2 data pipeline.

This script uses the real AkShare network API and is intentionally not called
from tests. Use it only when local network access is available.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")

from quant_system.data_engine import DataLoader, ParquetBarStore
from quant_system.data_source import AkShareDataSource, DataSourceError


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for one manual data fetch."""

    parser = argparse.ArgumentParser(description="Fetch daily bars and store them as parquet.")
    parser.add_argument("--symbol", required=True, help="Stock symbol, e.g. 000001 or 000001.SZ")
    parser.add_argument("--start", required=True, help="Start date, e.g. 20240101 or 2024-01-01")
    parser.add_argument("--end", required=True, help="End date, e.g. 20241231 or 2024-12-31")
    parser.add_argument("--source", default="akshare", choices=["akshare"])
    parser.add_argument("--output-dir", default="data/processed/daily_bars")
    return parser.parse_args()


def main() -> None:
    """Fetch, normalize, store, and report one symbol."""

    args = parse_args()
    source = AkShareDataSource()
    store = ParquetBarStore(args.output_dir)
    loader = DataLoader(source=source, store=store)

    try:
        df = loader.fetch_and_store_daily_bars(args.symbol, args.start, args.end)
    except DataSourceError as exc:
        raise SystemExit(f"data source failed: {exc}") from exc

    path = store.daily_bar_path(args.symbol)
    print(f"stored {len(df)} rows for {args.symbol} at {path}")


if __name__ == "__main__":
    main()

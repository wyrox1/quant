"""Download and cache the A-share stock universe."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from loguru import logger

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from quant.config import load_settings
from quant.data_engine.universe import filter_stock_universe, write_stock_universe
from quant.data_source import AkShareDataSource


def parse_args() -> argparse.Namespace:
    """Define CLI arguments for stock-universe downloading."""

    parser = argparse.ArgumentParser(description="Download and store the A-share stock universe.")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--output", help="Output CSV path. Defaults to config data.universe_file")
    parser.add_argument("--include-st", action="store_true", help="Keep ST stocks in the universe")
    parser.add_argument("--limit", type=int, help="Keep only first N rows, useful for smoke tests")
    return parser.parse_args()


def main() -> None:
    """Fetch the stock universe, apply basic filters, and save it as CSV."""

    args = parse_args()
    settings = load_settings(args.config)
    output = Path(args.output) if args.output else settings.data.universe_file

    source = AkShareDataSource(adjustment=settings.data_source.adjustment)
    raw = source.get_stock_list()
    universe = filter_stock_universe(raw, exclude_st=not args.include_st)
    if args.limit is not None:
        # Limit is useful for smoke tests and demos that should avoid a full universe.
        universe = universe.head(args.limit)

    path = write_stock_universe(universe, output)
    logger.info("stored {} symbols at {}", len(universe), path)


if __name__ == "__main__":
    main()

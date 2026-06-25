"""Fetch real daily bars from a configured provider and cache local parquet files."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")

from quant_system.data_engine import DataLoader, ParquetBarStore
from quant_system.data_source import DataSourceError, create_data_source


def _default_source_from_config(config_path: Path = PROJECT_ROOT / "configs" / "data.yaml") -> str:
    """Read the configured default source, falling back to AkShare."""

    try:
        import yaml
    except ImportError:
        return "akshare"

    if not config_path.exists():
        return "akshare"

    try:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    except Exception:
        return "akshare"

    data_source = config.get("data_source", {})
    return data_source.get("default") or data_source.get("default_provider") or "akshare"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for real bar fetching."""

    parser = argparse.ArgumentParser(description="Fetch real daily bars from AkShare or Tushare.")
    parser.add_argument(
        "--source",
        choices=["akshare", "tushare"],
        default=_default_source_from_config(),
        help="Data provider to use. Defaults to configs/data.yaml.",
    )
    parser.add_argument("--symbols", nargs="+", required=True)
    parser.add_argument("--start", required=True, help="Start date, e.g. 20230101")
    parser.add_argument("--end", required=True, help="End date, e.g. 20251231")
    parser.add_argument("--store-dir", default="data/processed/daily_bars")
    return parser.parse_args(argv)


def main() -> None:
    """Fetch all requested symbols and keep going after individual failures."""

    args = parse_args()
    try:
        source = create_data_source(args.source)
    except (DataSourceError, ValueError) as exc:
        raise SystemExit(f"failed to create data source {args.source!r}: {exc}") from exc

    store = ParquetBarStore(args.store_dir)
    loader = DataLoader(source=source, store=store)

    failed: list[str] = []
    for symbol in args.symbols:
        try:
            bars = loader.fetch_and_store_daily_bars(symbol, args.start, args.end)
        except DataSourceError as exc:
            failed.append(symbol)
            print(f"[ERROR] {symbol}: {exc}", file=sys.stderr)
            continue
        except Exception as exc:
            failed.append(symbol)
            print(f"[ERROR] {symbol}: failed to fetch/store bars: {exc}", file=sys.stderr)
            continue

        print(f"[OK] {symbol}: stored {len(bars)} rows at {store.daily_bar_path(symbol)}")

    if failed:
        raise SystemExit(f"failed symbols: {', '.join(failed)}")


if __name__ == "__main__":
    main()

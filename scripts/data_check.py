"""Inspect one local daily-bar parquet file and plot its close price."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
# Keep runtime caches inside the project so the script works in restricted sandboxes.
os.environ.setdefault("ARROW_USER_SIMD_LEVEL", "NONE")
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".cache" / "matplotlib"))

import matplotlib.pyplot as plt

from quant.analysis.data_quality import inspect_daily_bars
from quant.config import load_settings
from quant.data_engine import ParquetDailyBarStore, normalize_symbol


def parse_args() -> argparse.Namespace:
    """Define CLI arguments for a one-symbol data check."""

    parser = argparse.ArgumentParser(description="Inspect local daily bars and plot close prices.")
    parser.add_argument("symbol")
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--output-dir", default="reports/daily")
    return parser.parse_args()


def main() -> None:
    """Read local bars, print a quality report, and save a close-price chart."""

    args = parse_args()
    settings = load_settings(args.config)
    store = ParquetDailyBarStore(settings.data.daily_bar_dir)
    frame = store.read(args.symbol, start_date=args.start, end_date=args.end)
    report = inspect_daily_bars(frame)

    print(report)

    # A simple close chart is enough for the first visual sanity check.
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    symbol = normalize_symbol(args.symbol)
    output = output_dir / f"{symbol}_close.png"

    ax = frame.plot(x="date", y="close", title=f"{symbol} close", figsize=(10, 4))
    ax.set_xlabel("date")
    ax.set_ylabel("close")
    plt.tight_layout()
    plt.savefig(output, dpi=150)
    print(f"saved plot: {output}")


if __name__ == "__main__":
    main()

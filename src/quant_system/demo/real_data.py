"""Real-data demo helpers backed by local parquet bars."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from quant_system.config import StrategyConfig
from quant_system.data_engine.schema import REQUIRED_DAILY_BAR_COLUMNS
from quant_system.data_engine.storage import ParquetBarStore
from quant_system.demo.pipeline import E2EDemoResult, run_pipeline_from_bars


REAL_DATA_REPORT_NOTE = (
    "This report is generated from local real-market daily bars. "
    "It is for research and demonstration only, not investment advice."
)


class RealDataDemoError(ValueError):
    """Raised when local real-data demo inputs are missing or invalid."""


def load_real_daily_bars_from_store(
    symbols: list[str],
    store_dir: Path | str,
) -> pd.DataFrame:
    """Load standardized daily bars for multiple symbols from local parquet files."""

    if not symbols:
        raise RealDataDemoError("symbols cannot be empty")

    store = ParquetBarStore(store_dir)
    frames: list[pd.DataFrame] = []
    for symbol in symbols:
        path = store.daily_bar_path(symbol)
        if not path.exists():
            raise RealDataDemoError(
                f"local parquet not found for {symbol}; run scripts/fetch_real_bars.py first"
            )

        frame = pd.read_parquet(path)

        missing = sorted(set(REQUIRED_DAILY_BAR_COLUMNS) - set(frame.columns))
        if missing:
            raise RealDataDemoError(f"local bars for {symbol} missing required columns: {missing}")
        frames.append(frame.loc[:, REQUIRED_DAILY_BAR_COLUMNS].copy())

    bars = pd.concat(frames, ignore_index=True)
    bars["date"] = pd.to_datetime(bars["date"], errors="coerce").dt.normalize()
    return bars.sort_values(["symbol", "date"]).reset_index(drop=True)


def run_real_data_demo(
    symbols: list[str],
    store_dir: Path | str = "data/processed/daily_bars",
    output_dir: Path | str | None = None,
    initial_cash: float | None = None,
    export_html: bool | None = None,
    config: StrategyConfig | None = None,
) -> E2EDemoResult:
    """Run the shared demo pipeline from locally cached real-market bars."""

    bars = load_real_daily_bars_from_store(symbols=symbols, store_dir=store_dir)
    if config is None and output_dir is None:
        output_dir = "reports/backtest/real_data_demo"
    return run_pipeline_from_bars(
        bars=bars,
        output_dir=output_dir,
        initial_cash=initial_cash,
        report_title="Real Data Demo Backtest Report",
        report_note=REAL_DATA_REPORT_NOTE,
        export_html=export_html,
        config=config,
    )

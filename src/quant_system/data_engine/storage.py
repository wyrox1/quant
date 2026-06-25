"""Local parquet storage for normalized market data."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from quant_system.data_engine.schema import DAILY_BAR_COLUMNS


def _safe_symbol_filename(symbol: str) -> str:
    """Convert symbols to a conservative filename-safe form."""

    value = str(symbol).strip()
    return re.sub(r"[^0-9A-Za-z_.-]+", "_", value)


class ParquetBarStore:
    """Save and load one parquet file per symbol."""

    def __init__(self, root_dir: Path | str = "data/processed/daily_bars") -> None:
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def daily_bar_path(self, symbol: str) -> Path:
        """Return the parquet path for one symbol."""

        return self.root_dir / f"{_safe_symbol_filename(symbol)}.parquet"

    def save_daily_bars(self, symbol: str, df: pd.DataFrame) -> Path:
        """Save normalized daily bars sorted by date."""

        missing = sorted(set(DAILY_BAR_COLUMNS) - set(df.columns))
        if missing:
            raise ValueError(f"cannot save daily bars with missing columns: {missing}")

        output = self.daily_bar_path(symbol)
        df.loc[:, DAILY_BAR_COLUMNS].sort_values("date").to_parquet(output, index=False)
        return output

    def load_daily_bars(self, symbol: str) -> pd.DataFrame:
        """Load normalized daily bars for one symbol."""

        path = self.daily_bar_path(symbol)
        if not path.exists():
            raise FileNotFoundError(f"daily bars not found for symbol={symbol}: {path}")

        df = pd.read_parquet(path)
        df["date"] = pd.to_datetime(df["date"]).dt.normalize()
        return df.loc[:, DAILY_BAR_COLUMNS].sort_values("date").reset_index(drop=True)

    def exists_daily_bars(self, symbol: str) -> bool:
        """Return whether local parquet data exists for one symbol."""

        return self.daily_bar_path(symbol).exists()

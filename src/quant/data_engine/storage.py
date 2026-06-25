from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from quant.data_engine.cleaner import (
    clean_daily_bars,
    normalize_index_symbol,
    normalize_symbol,
    validate_daily_bars,
)


@dataclass
class ParquetDailyBarStore:
    """Store one cleaned stock daily-bar parquet file per symbol."""

    root_dir: Path | str = Path("data/processed/daily_bars")

    def __post_init__(self) -> None:
        """Create the storage directory lazily when the store is constructed."""

        self.root_dir = Path(self.root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def path_for(self, symbol: str) -> Path:
        """Return the parquet path for a normalized stock symbol."""

        return self.root_dir / f"{normalize_symbol(symbol)}.parquet"

    def write(self, symbol: str, frame: pd.DataFrame) -> Path:
        """Clean, validate, and persist daily bars for one symbol."""

        cleaned = clean_daily_bars(frame, symbol=symbol)
        issues = validate_daily_bars(cleaned)
        if issues:
            raise ValueError(f"daily bar validation failed: {issues}")

        path = self.path_for(symbol)
        cleaned.to_parquet(path, index=False)
        return path

    def read(
        self,
        symbol: str,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> pd.DataFrame:
        """Read one symbol and optionally filter by date range."""

        path = self.path_for(symbol)
        if not path.exists():
            raise FileNotFoundError(f"daily bar parquet not found: {path}")

        frame = pd.read_parquet(path)
        frame["date"] = pd.to_datetime(frame["date"])
        if start_date is not None:
            frame = frame.loc[frame["date"] >= pd.to_datetime(start_date)]
        if end_date is not None:
            frame = frame.loc[frame["date"] <= pd.to_datetime(end_date)]
        return frame.sort_values("date").reset_index(drop=True)

    def exists(self, symbol: str) -> bool:
        """Return whether a local parquet cache already exists."""

        return self.path_for(symbol).exists()


@dataclass
class ParquetIndexBarStore(ParquetDailyBarStore):
    """Same parquet storage behavior as stocks, with index-symbol normalization."""

    root_dir: Path | str = Path("data/processed/index_bars")

    def path_for(self, symbol: str) -> Path:
        """Return the parquet path for a normalized index symbol."""

        return self.root_dir / f"{normalize_index_symbol(symbol)}.parquet"

    def write(self, symbol: str, frame: pd.DataFrame) -> Path:
        """Persist index bars using index symbol conventions."""

        return super().write(normalize_index_symbol(symbol), frame)

    def read(
        self,
        symbol: str,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> pd.DataFrame:
        """Read index bars using index symbol conventions."""

        return super().read(normalize_index_symbol(symbol), start_date, end_date)

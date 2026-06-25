"""Coordinator for source fetching, cleaning, storing, and reading."""

from __future__ import annotations

import pandas as pd

from quant_system.data_engine.cleaner import normalize_daily_bars
from quant_system.data_engine.storage import ParquetBarStore
from quant_system.data_source.base import BaseDataSource


class DataLoader:
    """Thin workflow layer between data sources and local parquet storage."""

    def __init__(self, source: BaseDataSource, store: ParquetBarStore) -> None:
        self.source = source
        self.store = store

    def fetch_and_store_daily_bars(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        """Fetch stock bars, normalize them, save them, and return the frame."""

        raw = self.source.get_daily_bars(symbol, start_date, end_date)
        normalized = normalize_daily_bars(raw, symbol=symbol, source=self.source.name)
        self.store.save_daily_bars(symbol, normalized)
        return normalized

    def fetch_and_store_index_bars(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        """Fetch index bars, normalize them, save them, and return the frame."""

        raw = self.source.get_index_bars(symbol, start_date, end_date)
        normalized = normalize_daily_bars(raw, symbol=symbol, source=self.source.name)
        self.store.save_daily_bars(symbol, normalized)
        return normalized

    def load_daily_bars(self, symbol: str) -> pd.DataFrame:
        """Load local normalized daily bars for one symbol."""

        return self.store.load_daily_bars(symbol)

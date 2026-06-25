from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from quant.data_engine.cleaner import clean_daily_bars
from quant.data_engine.storage import ParquetDailyBarStore
from quant.data_source.base import BaseDataSource


@dataclass
class DailyBarLoader:
    """Coordinate data source fetching, cleaning, and local storage."""

    source: BaseDataSource
    store: ParquetDailyBarStore

    def download(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Download stock bars from the source and normalize them."""

        raw = self.source.get_daily_bars(symbol, start_date, end_date)
        return clean_daily_bars(raw, symbol=symbol)

    def download_index(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Download index bars from the source and normalize them."""

        raw = self.source.get_index_bars(symbol, start_date, end_date)
        return clean_daily_bars(raw, symbol=symbol)

    def download_and_store(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Download stock bars, write them to the configured store, and return them."""

        cleaned = self.download(symbol, start_date, end_date)
        self.store.write(symbol, cleaned)
        return cleaned

    def download_index_and_store(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Download index bars, write them to the configured store, and return them."""

        cleaned = self.download_index(symbol, start_date, end_date)
        self.store.write(symbol, cleaned)
        return cleaned

    def load(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        refresh: bool = False,
    ) -> pd.DataFrame:
        """Read local data when available, otherwise download and cache it."""

        if refresh or not self.store.exists(symbol):
            return self.download_and_store(symbol, start_date, end_date)
        return self.store.read(symbol, start_date=start_date, end_date=end_date)

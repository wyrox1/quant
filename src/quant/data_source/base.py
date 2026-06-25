from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class BaseDataSource(ABC):
    """Unified data source contract for market data providers."""

    @abstractmethod
    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Return provider-native daily bars for one stock symbol."""

    @abstractmethod
    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Return provider-native daily bars for one index symbol."""

    @abstractmethod
    def get_stock_list(self) -> pd.DataFrame:
        """Return the available stock universe in provider-native columns."""

    @abstractmethod
    def get_trade_calendar(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Return trading dates in the requested range."""

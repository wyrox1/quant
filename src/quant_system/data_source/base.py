"""Unified data source contract.

Strategy, factor, and backtest modules should depend on this interface instead
of importing AkShare or Tushare directly.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class DataSourceError(RuntimeError):
    """Raised when an external data provider fails or returns unusable data."""


class BaseDataSource(ABC):
    """Abstract interface implemented by all market data providers."""

    name: str

    @abstractmethod
    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Return provider-native daily bars for one stock symbol."""

    @abstractmethod
    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Return provider-native daily bars for one index symbol."""

    def get_stock_list(self) -> pd.DataFrame:
        """Return a stock universe list when the provider supports it."""

        raise NotImplementedError("get_stock_list is reserved for a later data-module iteration.")

    def get_trade_calendar(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Return trading dates when the provider supports it."""

        raise NotImplementedError("get_trade_calendar is reserved for a later data-module iteration.")

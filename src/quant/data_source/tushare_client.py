from __future__ import annotations

import pandas as pd

from quant.data_source.base import BaseDataSource


class TushareDataSource(BaseDataSource):
    """Placeholder for the next provider implementation.

    Keeping the class in place makes the intended provider boundary explicit,
    while still avoiding half-implemented behavior in the first data MVP.
    """

    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        raise NotImplementedError("TushareDataSource will be implemented after AkShare is stable.")

    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        raise NotImplementedError("TushareDataSource will be implemented after AkShare is stable.")

    def get_stock_list(self) -> pd.DataFrame:
        raise NotImplementedError("TushareDataSource will be implemented after AkShare is stable.")

    def get_trade_calendar(self, start_date: str, end_date: str) -> pd.DataFrame:
        raise NotImplementedError("TushareDataSource will be implemented after AkShare is stable.")

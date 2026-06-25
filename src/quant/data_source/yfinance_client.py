from __future__ import annotations

import pandas as pd

from quant.data_source.base import BaseDataSource


class YFinanceDataSource(BaseDataSource):
    """Placeholder for overseas market support.

    The rest of the system already depends on BaseDataSource, so adding
    overseas data later should not affect factor or backtest code.
    """

    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        raise NotImplementedError("YFinanceDataSource is reserved for overseas symbols.")

    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        raise NotImplementedError("YFinanceDataSource is reserved for overseas symbols.")

    def get_stock_list(self) -> pd.DataFrame:
        raise NotImplementedError("YFinanceDataSource is reserved for overseas symbols.")

    def get_trade_calendar(self, start_date: str, end_date: str) -> pd.DataFrame:
        raise NotImplementedError("YFinanceDataSource is reserved for overseas symbols.")

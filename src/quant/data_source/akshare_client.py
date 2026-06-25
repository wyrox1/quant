from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from quant.data_engine.cleaner import normalize_symbol
from quant.data_source.base import BaseDataSource


def _ak_symbol(symbol: str) -> str:
    """AkShare expects plain six-digit symbols for these A-share endpoints."""

    normalized = normalize_symbol(symbol)
    return normalized.split(".")[0]


def _ak_date(date_value: str) -> str:
    """AkShare date arguments use YYYYMMDD instead of ISO YYYY-MM-DD."""

    return date_value.replace("-", "")


@dataclass
class AkShareDataSource(BaseDataSource):
    """AkShare adapter. Raw provider details should not leak above this layer."""

    adjustment: str = "qfq"

    def _akshare(self):
        """Import lazily so tests that do not hit the network can run without touching AkShare."""

        try:
            import akshare as ak
        except ImportError as exc:
            raise ImportError("akshare is required for AkShareDataSource") from exc
        return ak

    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch A-share daily bars from Eastmoney through AkShare."""

        ak = self._akshare()
        return ak.stock_zh_a_hist(
            symbol=_ak_symbol(symbol),
            period="daily",
            start_date=_ak_date(start_date),
            end_date=_ak_date(end_date),
            adjust=self.adjustment,
        )

    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch mainland China index daily bars through AkShare."""

        ak = self._akshare()
        return ak.index_zh_a_hist(
            symbol=_ak_symbol(symbol),
            period="daily",
            start_date=_ak_date(start_date),
            end_date=_ak_date(end_date),
        )

    def get_stock_list(self) -> pd.DataFrame:
        """Fetch the current A-share stock code/name list."""

        ak = self._akshare()
        frame = ak.stock_info_a_code_name()
        return frame.rename(columns={"code": "symbol", "name": "name"})

    def get_trade_calendar(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch trading dates and trim them to the requested range."""

        ak = self._akshare()
        frame = ak.tool_trade_date_hist_sina()
        frame = frame.rename(columns={"trade_date": "date"})
        frame["date"] = pd.to_datetime(frame["date"])
        mask = frame["date"].between(pd.to_datetime(start_date), pd.to_datetime(end_date))
        return frame.loc[mask, ["date"]].reset_index(drop=True)

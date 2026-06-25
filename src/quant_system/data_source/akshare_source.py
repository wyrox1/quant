"""AkShare data source adapter.

This module is the only place in the new quant_system package that should know
about AkShare's concrete function names and raw provider exceptions.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from quant_system.data_source.base import BaseDataSource, DataSourceError


def _format_akshare_date(value: str) -> str:
    """AkShare historical endpoints expect YYYYMMDD date strings."""

    return str(value).replace("-", "")


def _format_akshare_symbol(symbol: str) -> str:
    """Most AkShare A-share endpoints expect a plain six-digit symbol."""

    value = str(symbol).strip().upper()
    if "." in value:
        return value.split(".")[0]
    if value.startswith(("SH", "SZ")) and len(value) == 8:
        return value[2:]
    return value


@dataclass(frozen=True)
class AkShareDataSource(BaseDataSource):
    """AkShare implementation of the BaseDataSource interface."""

    adjust: str = "qfq"
    name: str = "akshare"

    def _load_akshare(self):
        """Import AkShare lazily so unit tests do not touch the provider."""

        try:
            import akshare as ak
        except ImportError as exc:
            raise DataSourceError("AkShare is not installed. Install dependency 'akshare'.") from exc
        return ak

    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch A-share stock daily bars from AkShare."""

        ak = self._load_akshare()
        try:
            return ak.stock_zh_a_hist(
                symbol=_format_akshare_symbol(symbol),
                period="daily",
                start_date=_format_akshare_date(start_date),
                end_date=_format_akshare_date(end_date),
                adjust=self.adjust,
            )
        except Exception as exc:
            message = (
                "AkShare failed to fetch stock daily bars "
                f"for symbol={symbol}, start={start_date}, end={end_date}: {exc}"
            )
            raise DataSourceError(message) from exc

    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch China index daily bars from AkShare.

        AkShare index endpoints may call Eastmoney mapping APIs before fetching
        history, so manual runs can fail when Eastmoney or local network proxies
        are unstable. Tests should mock this method instead of using the network.
        """

        ak = self._load_akshare()
        try:
            return ak.index_zh_a_hist(
                symbol=_format_akshare_symbol(symbol),
                period="daily",
                start_date=_format_akshare_date(start_date),
                end_date=_format_akshare_date(end_date),
            )
        except Exception as exc:
            message = (
                "AkShare failed to fetch index daily bars "
                f"for symbol={symbol}, start={start_date}, end={end_date}: {exc}"
            )
            raise DataSourceError(message) from exc

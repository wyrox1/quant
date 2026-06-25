"""Tushare data source adapter.

The adapter owns Tushare token resolution and provider calls. Downstream modules
still receive data through the same BaseDataSource and DataLoader path used by
AkShare, so factor and backtest code never needs provider-specific branches.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from quant_system.data_source.base import BaseDataSource, DataSourceError


def _load_env_token(env_path: Path | str = ".env") -> str | None:
    """Read TUSHARE_TOKEN from a local .env file without requiring python-dotenv."""

    path = Path(env_path)
    if not path.exists():
        return None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "TUSHARE_TOKEN":
            token = value.strip().strip('"').strip("'")
            return token or None
    return None


def _resolve_token(token: str | None) -> str:
    """Resolve a Tushare token from constructor, environment, or .env."""

    resolved = token or os.getenv("TUSHARE_TOKEN") or _load_env_token()
    if not resolved:
        raise DataSourceError(
            "TUSHARE_TOKEN is required for TushareDataSource. "
            "Pass token=..., export TUSHARE_TOKEN, or add it to .env."
        )
    return resolved


def _format_tushare_date(value: str) -> str:
    """Tushare expects compact YYYYMMDD date strings."""

    return str(value).replace("-", "")


def _format_tushare_symbol(symbol: str) -> str:
    """Return a Tushare-style symbol such as 000001.SZ or 600000.SH."""

    value = str(symbol).strip().upper()
    if "." in value:
        code, exchange = value.split(".", 1)
        return f"{code.zfill(6)}.{exchange}"
    if value.startswith(("SH", "SZ")) and len(value) == 8:
        return f"{value[2:]}.{value[:2]}"

    code = value.zfill(6)
    exchange = "SH" if code.startswith(("5", "6", "9")) else "SZ"
    return f"{code}.{exchange}"


@dataclass
class TushareDataSource(BaseDataSource):
    """Tushare implementation of the BaseDataSource interface."""

    token: str | None = None
    name: str = "tushare"
    _client: Any | None = field(default=None, init=False, repr=False)

    def __post_init__(self) -> None:
        """Resolve credentials early so configuration errors are explicit."""

        self.token = _resolve_token(self.token)

    def _load_tushare(self):
        """Import Tushare lazily so tests can monkeypatch it before use."""

        try:
            import tushare as ts
        except ImportError as exc:
            raise DataSourceError("Tushare is not installed. Install dependency 'tushare'.") from exc
        return ts

    def _pro(self):
        """Create and cache the Tushare pro client."""

        if self._client is None:
            try:
                self._client = self._load_tushare().pro_api(self.token)
            except Exception as exc:
                raise DataSourceError(f"Tushare failed to initialize pro client: {exc}") from exc
        return self._client

    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch A-share stock daily bars from Tushare."""

        try:
            return self._pro().daily(
                ts_code=_format_tushare_symbol(symbol),
                start_date=_format_tushare_date(start_date),
                end_date=_format_tushare_date(end_date),
            )
        except Exception as exc:
            message = (
                "Tushare failed to fetch stock daily bars "
                f"for symbol={symbol}, start={start_date}, end={end_date}: {exc}"
            )
            raise DataSourceError(message) from exc

    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch China index daily bars from Tushare."""

        try:
            return self._pro().index_daily(
                ts_code=_format_tushare_symbol(symbol),
                start_date=_format_tushare_date(start_date),
                end_date=_format_tushare_date(end_date),
            )
        except Exception as exc:
            message = (
                "Tushare failed to fetch index daily bars "
                f"for symbol={symbol}, start={start_date}, end={end_date}: {exc}"
            )
            raise DataSourceError(message) from exc

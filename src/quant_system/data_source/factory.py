"""Factory for constructing configured market data sources."""

from __future__ import annotations

from quant_system.data_source.akshare_source import AkShareDataSource
from quant_system.data_source.base import BaseDataSource
from quant_system.data_source.tushare_source import TushareDataSource


def create_data_source(name: str, **kwargs) -> BaseDataSource:
    """Create a provider by name using the unified BaseDataSource interface."""

    normalized = str(name).strip().lower()
    if normalized == "akshare":
        return AkShareDataSource()
    if normalized == "tushare":
        return TushareDataSource(token=kwargs.get("token"))

    raise ValueError(f"unknown data source: {name!r}. Supported sources: akshare, tushare")

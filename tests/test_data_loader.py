from __future__ import annotations

import pandas as pd

from quant_system.data_engine.loader import DataLoader
from quant_system.data_engine.storage import ParquetBarStore
from quant_system.data_source.base import BaseDataSource


class FakeDataSource(BaseDataSource):
    """No-network data source used to verify DataLoader orchestration."""

    name = "fake"

    def get_daily_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "日期": ["2024-01-02", "2024-01-03"],
                "开盘": [10.0, 10.1],
                "最高": [10.2, 10.4],
                "最低": [9.8, 10.0],
                "收盘": [10.1, 10.3],
                "成交量": [900, 1000],
                "成交额": [90000, 103000],
            }
        )

    def get_index_bars(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        return self.get_daily_bars(symbol, start_date, end_date)


def test_data_loader_fetch_clean_save_load(tmp_path) -> None:
    """DataLoader should coordinate fake source -> cleaner -> parquet store."""

    store = ParquetBarStore(tmp_path)
    loader = DataLoader(source=FakeDataSource(), store=store)

    fetched = loader.fetch_and_store_daily_bars("000001", "2024-01-01", "2024-01-31")
    loaded = loader.load_daily_bars("000001")

    assert len(fetched) == 2
    assert store.exists_daily_bars("000001")
    assert loaded["symbol"].tolist() == ["000001", "000001"]
    assert loaded["source"].tolist() == ["fake", "fake"]

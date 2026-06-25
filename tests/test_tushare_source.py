from __future__ import annotations

import sys
import types

import pandas as pd
import pytest

from quant_system.data_engine.cleaner import normalize_daily_bars
from quant_system.data_engine.loader import DataLoader
from quant_system.data_engine.storage import ParquetBarStore
from quant_system.data_source import DataSourceError, TushareDataSource


class FakeTusharePro:
    """No-network fake for the two Tushare endpoints used by the adapter."""

    def daily(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        assert ts_code == "000001.SZ"
        assert start_date == "20240101"
        assert end_date == "20240131"
        return pd.DataFrame(
            {
                "ts_code": ["000001.SZ", "000001.SZ"],
                "trade_date": ["20240103", "20240102"],
                "open": [10.2, 10.0],
                "high": [10.5, 10.2],
                "low": [10.1, 9.8],
                "close": [10.4, 10.1],
                "vol": [1200, 900],
                "amount": [120000, 90000],
            }
        )

    def index_daily(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        assert ts_code == "000001.SH"
        assert start_date == "20240101"
        assert end_date == "20240131"
        return pd.DataFrame(
            {
                "ts_code": ["000001.SH", "000001.SH"],
                "trade_date": ["20240103", "20240102"],
                "open": [3000, 2990],
                "high": [3020, 3010],
                "low": [2980, 2970],
                "close": [3010, 3000],
                "vol": [100000, 90000],
                "amount": [1000000, 900000],
            }
        )


def install_fake_tushare(monkeypatch: pytest.MonkeyPatch) -> None:
    """Install a fake tushare module before provider methods are called."""

    fake_module = types.SimpleNamespace(pro_api=lambda token: FakeTusharePro())
    monkeypatch.setitem(sys.modules, "tushare", fake_module)


def test_tushare_source_requires_token(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """Missing constructor/env/.env token should fail clearly."""

    monkeypatch.delenv("TUSHARE_TOKEN", raising=False)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(DataSourceError, match="TUSHARE_TOKEN is required"):
        TushareDataSource()


def test_tushare_source_accepts_constructor_token() -> None:
    """Constructor token has highest priority."""

    source = TushareDataSource(token="constructor-token")

    assert source.token == "constructor-token"


def test_tushare_source_reads_env_token(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """TushareDataSource can read its token from the environment."""

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("TUSHARE_TOKEN", "env-token")

    source = TushareDataSource()

    assert source.token == "env-token"


def test_tushare_stock_daily_fields_normalize_to_standard_schema(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    """Tushare stock bars should travel through DataLoader into standard bars."""

    install_fake_tushare(monkeypatch)
    source = TushareDataSource(token="fake-token")
    loader = DataLoader(source=source, store=ParquetBarStore(tmp_path))

    bars = loader.fetch_and_store_daily_bars("000001.SZ", "2024-01-01", "2024-01-31")

    assert bars["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]
    assert bars["volume"].tolist() == [900.0, 1200.0]
    assert bars["source"].tolist() == ["tushare", "tushare"]


def test_tushare_index_daily_fields_normalize_to_standard_schema(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Tushare index bars should also normalize with the shared mapping."""

    install_fake_tushare(monkeypatch)
    source = TushareDataSource(token="fake-token")

    raw = source.get_index_bars("000001.SH", "2024-01-01", "2024-01-31")
    bars = normalize_daily_bars(raw, symbol="000001.SH", source=source.name)

    assert bars["symbol"].tolist() == ["000001.SH", "000001.SH"]
    assert bars["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]
    assert bars["source"].tolist() == ["tushare", "tushare"]

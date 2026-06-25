from __future__ import annotations

import pytest

from quant_system.data_source import AkShareDataSource, TushareDataSource, create_data_source
from scripts.fetch_real_bars import parse_args


def test_data_source_factory_creates_akshare() -> None:
    """Factory should create AkShare without credentials."""

    source = create_data_source("AkShare")

    assert isinstance(source, AkShareDataSource)
    assert source.name == "akshare"


def test_data_source_factory_creates_tushare() -> None:
    """Factory should pass Tushare credentials through."""

    source = create_data_source("tushare", token="fake-token")

    assert isinstance(source, TushareDataSource)
    assert source.name == "tushare"
    assert source.token == "fake-token"


def test_data_source_factory_rejects_unknown_source() -> None:
    """Unknown providers should fail before scripts reach network code."""

    with pytest.raises(ValueError, match="unknown data source"):
        create_data_source("unknown")


def test_fetch_real_bars_parse_args_accepts_source() -> None:
    """Manual fetch script should expose a provider switch."""

    args = parse_args(
        [
            "--source",
            "tushare",
            "--symbols",
            "000001.SZ",
            "--start",
            "20230101",
            "--end",
            "20251231",
        ]
    )

    assert args.source == "tushare"
    assert args.symbols == ["000001.SZ"]

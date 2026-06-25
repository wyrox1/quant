from __future__ import annotations

import pandas as pd

from quant.data_engine.cleaner import normalize_index_symbol
from quant.data_engine.storage import ParquetIndexBarStore
from quant.data_engine.universe import filter_stock_universe, normalize_stock_list


def test_normalize_index_symbol_handles_major_a_share_indices() -> None:
    """Index symbols need explicit exchange mapping for common A-share indices."""

    assert normalize_index_symbol("000300") == "000300.SH"
    assert normalize_index_symbol("399006") == "399006.SZ"
    assert normalize_index_symbol("sh000905") == "000905.SH"


def test_index_store_uses_index_symbol_normalization(tmp_path) -> None:
    """Index parquet filenames should use index symbol conventions."""

    store = ParquetIndexBarStore(tmp_path)

    assert store.path_for("000300").name == "000300.SH.parquet"


def test_normalize_stock_list_and_filter_st() -> None:
    """The first universe filter removes ST names by default."""

    raw = pd.DataFrame(
        {
            "code": ["000001", "600000", "000002"],
            "name": ["平安银行", "浦发银行", "ST测试"],
        }
    )

    normalized = normalize_stock_list(raw)
    filtered = filter_stock_universe(raw)

    assert normalized["symbol"].tolist() == ["000001.SZ", "600000.SH", "000002.SZ"]
    assert filtered["symbol"].tolist() == ["000001.SZ", "600000.SH"]

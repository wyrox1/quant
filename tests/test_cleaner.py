from __future__ import annotations

import pandas as pd

from quant.data_engine.cleaner import DAILY_BAR_COLUMNS, clean_daily_bars, normalize_symbol


def test_normalize_symbol_adds_exchange_suffix() -> None:
    """Stock symbols are normalized before they become filenames or schema values."""

    assert normalize_symbol("000001") == "000001.SZ"
    assert normalize_symbol("600000") == "600000.SH"
    assert normalize_symbol("sh600000") == "600000.SH"


def test_clean_daily_bars_standardizes_akshare_columns() -> None:
    """AkShare-style Chinese columns are converted to the internal schema."""

    raw = pd.DataFrame(
        {
            "日期": ["2024-01-03", "2024-01-02", "2024-01-02"],
            "开盘": ["10.1", "10.0", "10.0"],
            "最高": ["10.5", "10.2", "10.2"],
            "最低": ["9.9", "9.8", "9.8"],
            "收盘": ["10.4", "10.1", "10.1"],
            "成交量": ["1000", "900", "900"],
            "成交额": ["100000", "90000", "90000"],
        }
    )

    cleaned = clean_daily_bars(raw, symbol="000001")

    # The cleaner should sort by date and remove duplicate symbol/date rows.
    assert list(cleaned.columns) == DAILY_BAR_COLUMNS
    assert cleaned["symbol"].unique().tolist() == ["000001.SZ"]
    assert cleaned["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]
    assert len(cleaned) == 2
    assert cleaned["adj_factor"].tolist() == [1.0, 1.0]

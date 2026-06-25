from __future__ import annotations

import pandas as pd
import pytest

from quant_system.data_engine.cleaner import DataValidationError, normalize_daily_bars
from quant_system.data_engine.schema import DAILY_BAR_COLUMNS


def test_normalize_akshare_chinese_columns() -> None:
    """Mock AkShare Chinese columns should become the standard daily schema."""

    raw = pd.DataFrame(
        {
            "日期": ["2024-01-03", "2024-01-02"],
            "开盘": ["10.1", "10.0"],
            "最高": ["10.5", "10.2"],
            "最低": ["9.9", "9.8"],
            "收盘": ["10.4", "10.1"],
            "成交量": ["1000", "900"],
            "成交额": ["100000", "90000"],
        }
    )

    normalized = normalize_daily_bars(raw, symbol="000001", source="mock_akshare")

    assert list(normalized.columns) == DAILY_BAR_COLUMNS
    assert normalized["symbol"].tolist() == ["000001", "000001"]
    assert normalized["source"].tolist() == ["mock_akshare", "mock_akshare"]
    assert normalized["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]
    assert normalized["open"].dtype == "float64"


def test_normalize_english_columns_deduplicates_and_sorts() -> None:
    """Already-English mock data should also be accepted, sorted, and deduplicated."""

    raw = pd.DataFrame(
        {
            "date": ["2024-01-03", "2024-01-02", "2024-01-02"],
            "open": [10.2, 10.0, 10.1],
            "high": [10.5, 10.2, 10.3],
            "low": [10.1, 9.9, 10.0],
            "close": [10.4, 10.1, 10.2],
            "volume": [1200, 900, 950],
            "amount": [120000, 90000, 96000],
        }
    )

    normalized = normalize_daily_bars(raw, symbol="600000.SH", source="mock")

    assert normalized["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]
    assert normalized["open"].tolist() == [10.1, 10.2]


def test_missing_required_column_raises_clear_error() -> None:
    """Missing required raw fields should fail before bad data reaches storage."""

    raw = pd.DataFrame(
        {
            "date": ["2024-01-02"],
            "open": [10.0],
            "high": [10.2],
            "low": [9.8],
            "close": [10.1],
            "volume": [900],
        }
    )

    with pytest.raises(DataValidationError, match="missing required daily bar columns"):
        normalize_daily_bars(raw, symbol="000001", source="mock")

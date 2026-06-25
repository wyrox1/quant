from __future__ import annotations

import pandas as pd

from quant_system.data_engine.cleaner import normalize_daily_bars
from quant_system.data_engine.storage import ParquetBarStore


def test_parquet_bar_store_round_trip(tmp_path) -> None:
    """Normalized bars should survive a parquet save/load round trip."""

    raw = pd.DataFrame(
        {
            "date": ["2024-01-02", "2024-01-03"],
            "open": [10.0, 10.1],
            "high": [10.2, 10.4],
            "low": [9.8, 10.0],
            "close": [10.1, 10.3],
            "volume": [900, 1000],
            "amount": [90000, 103000],
        }
    )
    bars = normalize_daily_bars(raw, symbol="000001/SZ", source="mock")
    store = ParquetBarStore(tmp_path)

    path = store.save_daily_bars("000001/SZ", bars)
    loaded = store.load_daily_bars("000001/SZ")

    assert path.name == "000001_SZ.parquet"
    assert store.exists_daily_bars("000001/SZ")
    assert loaded["close"].tolist() == [10.1, 10.3]
    assert loaded["date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-02", "2024-01-03"]

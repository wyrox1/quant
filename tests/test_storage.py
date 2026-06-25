from __future__ import annotations

import pandas as pd

from quant.data_engine.storage import ParquetDailyBarStore


def test_parquet_store_round_trip(tmp_path) -> None:
    """Daily bar storage should write clean parquet and support date filtering."""

    store = ParquetDailyBarStore(tmp_path)
    frame = pd.DataFrame(
        {
            "date": ["2024-01-02", "2024-01-03"],
            "open": [10.0, 10.1],
            "high": [10.3, 10.5],
            "low": [9.9, 10.0],
            "close": [10.2, 10.4],
            "volume": [1000, 1200],
            "amount": [100000, 125000],
        }
    )

    path = store.write("000001.SZ", frame)
    loaded = store.read("000001.SZ", start_date="2024-01-03", end_date="2024-01-03")

    assert path.exists()
    assert loaded["symbol"].tolist() == ["000001.SZ"]
    assert loaded["close"].tolist() == [10.4]

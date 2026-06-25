"""Deterministic mock market data for demos and tests."""

from __future__ import annotations

import numpy as np
import pandas as pd


DEFAULT_DEMO_SYMBOLS = [
    "000001.SZ",
    "000002.SZ",
    "000003.SZ",
    "000004.SZ",
    "000005.SZ",
]


def make_mock_daily_bars(
    symbols: list[str] | None = None,
    start_date: str = "2024-01-01",
    periods: int = 120,
    seed: int = 42,
) -> pd.DataFrame:
    """Create reproducible standardized daily bars for multiple symbols."""

    if periods <= 0:
        raise ValueError("periods must be positive")

    symbols = symbols or DEFAULT_DEMO_SYMBOLS
    dates = pd.date_range(start=start_date, periods=periods, freq="B")
    rng = np.random.default_rng(seed)
    rows: list[dict[str, object]] = []

    for index, symbol in enumerate(symbols):
        base_price = 20.0 + index * 8.0
        trend = np.linspace(0, 4 + index, periods)
        seasonal = np.sin(np.linspace(0, 6.0, periods) + index) * (0.8 + index * 0.05)
        noise = rng.normal(loc=0.0, scale=0.25 + index * 0.03, size=periods).cumsum() * 0.08
        close = np.maximum(base_price + trend + seasonal + noise, 1.0)
        overnight_gap = rng.normal(loc=0.0, scale=0.01, size=periods)
        open_price = np.maximum(close * (1 + overnight_gap), 1.0)
        high = np.maximum(open_price, close) * (1 + rng.uniform(0.002, 0.018, size=periods))
        low = np.minimum(open_price, close) * (1 - rng.uniform(0.002, 0.018, size=periods))
        volume = rng.integers(800_000, 2_500_000, size=periods).astype(float) * (1 + index * 0.08)
        amount = volume * close

        for row_index, date in enumerate(dates):
            rows.append(
                {
                    "symbol": symbol,
                    "date": date,
                    "open": float(open_price[row_index]),
                    "high": float(high[row_index]),
                    "low": float(low[row_index]),
                    "close": float(close[row_index]),
                    "volume": float(volume[row_index]),
                    "amount": float(amount[row_index]),
                    "source": "mock",
                }
            )

    return pd.DataFrame(rows).sort_values(["date", "symbol"]).reset_index(drop=True)

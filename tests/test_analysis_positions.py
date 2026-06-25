from __future__ import annotations

import pandas as pd

from quant_system.analysis.positions import calculate_position_counts, calculate_position_summary


def make_positions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "symbol": ["AAA", "BBB", "AAA"],
            "shares": [100.0, 50.0, 100.0],
            "close": [10.0, 20.0, 11.0],
            "market_value": [1000.0, 1000.0, 1100.0],
            "weight": [0.4, 0.4, 0.5],
        }
    )


def test_position_counts() -> None:
    counts = calculate_position_counts(make_positions())

    assert counts["position_count"].tolist() == [2, 1]
    assert counts["exposure"].tolist() == [0.8, 0.5]


def test_position_summary() -> None:
    summary = calculate_position_summary(make_positions())

    assert summary["avg_position_count"] == 1.5
    assert summary["max_position_count"] == 2.0
    assert summary["avg_exposure"] == 0.65
    assert summary["max_exposure"] == 0.8


def test_empty_positions_do_not_crash() -> None:
    counts = calculate_position_counts(pd.DataFrame())
    summary = calculate_position_summary(pd.DataFrame())

    assert counts.empty
    assert summary["avg_position_count"] == 0.0

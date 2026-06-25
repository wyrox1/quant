from __future__ import annotations

import pandas as pd
import pytest

from quant_system.alpha_model.selector import StockSelector, StockSelectorError


def make_scores() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC", "AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3 + ["2024-01-02"] * 3,
            "score": [0.3, 0.2, 0.1, 0.1, 0.4, 0.2],
        }
    )


def test_stock_selector_top_n_by_date() -> None:
    selected = StockSelector(top_n=2).select(make_scores())

    first_date = selected[selected["date"] == pd.Timestamp("2024-01-01")]
    second_date = selected[selected["date"] == pd.Timestamp("2024-01-02")]

    assert first_date["rank"].tolist() == [1, 2, 3]
    assert first_date[first_date["selected"]]["symbol"].tolist() == ["AAA", "BBB"]
    assert second_date[second_date["selected"]]["symbol"].tolist() == ["BBB", "CCC"]


def test_stock_selector_top_pct_by_date() -> None:
    selected = StockSelector(top_pct=0.34).select(make_scores())

    assert selected.groupby("date")["selected"].sum().tolist() == [2, 2]


def test_stock_selector_requires_one_selection_mode() -> None:
    with pytest.raises(StockSelectorError, match="top_n or top_pct"):
        StockSelector()

    with pytest.raises(StockSelectorError, match="only one"):
        StockSelector(top_n=1, top_pct=0.5)

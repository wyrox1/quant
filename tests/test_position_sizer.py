from __future__ import annotations

import pandas as pd
import pytest

from quant_system.portfolio_engine.position_sizer import EqualWeightSizer, PositionSizerError


def make_alpha_signals() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC", "DDD", "AAA", "BBB"],
            "date": ["2024-01-01"] * 4 + ["2024-01-02"] * 2,
            "score": [0.9, 0.8, 0.7, 0.1, 0.6, 0.5],
            "rank": [1, 2, 3, 4, 1, 2],
            "signal": ["BUY", "BUY", "BUY", "HOLD", "HOLD", "HOLD"],
        }
    )


def test_equal_weight_sizer_generates_buy_targets() -> None:
    sizer = EqualWeightSizer(max_positions=3, max_weight_per_position=0.5)

    targets = sizer.size(make_alpha_signals())

    first_date = targets[targets["date"] == pd.Timestamp("2024-01-01")]
    assert first_date["symbol"].tolist() == ["AAA", "BBB", "CCC"]
    assert first_date["target_weight"].tolist() == pytest.approx([1 / 3, 1 / 3, 1 / 3])


def test_equal_weight_sizer_limits_max_positions() -> None:
    sizer = EqualWeightSizer(max_positions=2, max_weight_per_position=0.5)

    targets = sizer.size(make_alpha_signals())

    assert targets["symbol"].tolist() == ["AAA", "BBB"]
    assert targets["target_weight"].tolist() == pytest.approx([0.5, 0.5])


def test_equal_weight_sizer_limits_max_weight_and_cash_buffer() -> None:
    sizer = EqualWeightSizer(max_positions=3, max_weight_per_position=0.2, cash_buffer=0.1)

    targets = sizer.size(make_alpha_signals())

    assert targets["target_weight"].tolist() == pytest.approx([0.2, 0.2, 0.2])
    assert targets["target_weight"].sum() == pytest.approx(0.6)


def test_equal_weight_sizer_no_buy_returns_empty_targets() -> None:
    sizer = EqualWeightSizer(max_positions=3, max_weight_per_position=0.5)
    signals = make_alpha_signals()
    signals["signal"] = "HOLD"

    targets = sizer.size(signals)

    assert targets.empty


def test_equal_weight_sizer_validates_config() -> None:
    with pytest.raises(PositionSizerError, match="max_positions"):
        EqualWeightSizer(max_positions=0, max_weight_per_position=0.1)
    with pytest.raises(PositionSizerError, match="max_weight"):
        EqualWeightSizer(max_positions=1, max_weight_per_position=0)
    with pytest.raises(PositionSizerError, match="cash_buffer"):
        EqualWeightSizer(max_positions=1, max_weight_per_position=0.1, cash_buffer=1.0)

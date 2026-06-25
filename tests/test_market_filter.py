from __future__ import annotations

import pandas as pd

from quant_system.risk_engine.market_filter import MovingAverageMarketFilter, apply_market_filter


def test_moving_average_market_filter_outputs_risk_on_and_off() -> None:
    index_bars = pd.DataFrame(
        {
            "symbol": ["000300.SH"] * 4,
            "date": pd.date_range("2024-01-01", periods=4),
            "open": [1, 2, 3, 1],
            "high": [1, 2, 3, 1],
            "low": [1, 2, 3, 1],
            "close": [1.0, 2.0, 3.0, 1.0],
            "volume": [100] * 4,
            "amount": [100] * 4,
            "source": ["mock"] * 4,
        }
    )

    state = MovingAverageMarketFilter(window=2).evaluate(index_bars)

    assert state["market_regime"].tolist() == ["RISK_OFF", "RISK_ON", "RISK_ON", "RISK_OFF"]


def test_apply_market_filter_reduces_risk_off_weights() -> None:
    targets = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-02"],
            "target_weight": [0.2, 0.3],
        }
    )
    market_state = pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-02"],
            "market_allowed": [False, True],
            "market_regime": ["RISK_OFF", "RISK_ON"],
        }
    )

    result = apply_market_filter(targets, market_state, risk_off_weight=0.5)

    weight_map = dict(zip(result["symbol"], result["adjusted_weight"], strict=True))
    reason_map = dict(zip(result["symbol"], result["reason"], strict=True))
    assert weight_map["AAA"] == 0.1
    assert reason_map["AAA"] == "MARKET_RISK_OFF"
    assert weight_map["BBB"] == 0.3

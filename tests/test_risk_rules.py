from __future__ import annotations

import pandas as pd

from quant_system.risk_engine.rules import MaxPositionsRule, MaxWeightRule


def make_targets() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3,
            "target_weight": [0.4, 0.3, 0.2],
            "reason": ["BUY", "BUY", "BUY"],
            "rank": [1, 2, 3],
        }
    )


def test_max_weight_rule_caps_overweight_positions() -> None:
    result = MaxWeightRule(max_weight=0.25).apply(make_targets())

    weight_map = dict(zip(result["symbol"], result["adjusted_weight"], strict=True))
    reason_map = dict(zip(result["symbol"], result["reason"], strict=True))
    assert weight_map["AAA"] == 0.25
    assert weight_map["BBB"] == 0.25
    assert reason_map["AAA"] == "MAX_WEIGHT_CAP"
    assert reason_map["CCC"] == "OK"


def test_max_positions_rule_uses_rank_when_available() -> None:
    result = MaxPositionsRule(max_positions=2).apply(make_targets())

    weight_map = dict(zip(result["symbol"], result["adjusted_weight"], strict=True))
    allowed_map = dict(zip(result["symbol"], result["allowed"], strict=True))
    assert weight_map["CCC"] == 0.0
    assert allowed_map["CCC"] is False

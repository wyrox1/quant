from __future__ import annotations

import pandas as pd

from quant_system.risk_engine.stop_loss import apply_fixed_stop_loss


def test_fixed_stop_loss_triggers_and_zeroes_weight() -> None:
    positions = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-01"],
            "entry_price": [100.0, 100.0],
            "current_weight": [0.2, 0.3],
        }
    )
    prices = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-01"],
            "close": [91.0, 95.0],
        }
    )

    result = apply_fixed_stop_loss(positions, prices, stop_loss_pct=0.08)

    weight_map = dict(zip(result["symbol"], result["adjusted_weight"], strict=True))
    reason_map = dict(zip(result["symbol"], result["reason"], strict=True))
    assert weight_map["AAA"] == 0.0
    assert reason_map["AAA"] == "STOP_LOSS"
    assert weight_map["BBB"] == 0.3
    assert reason_map["BBB"] == "OK"

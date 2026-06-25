from __future__ import annotations

import pandas as pd

from quant_system.portfolio_engine.rebalance import calculate_rebalance_orders


def test_calculate_rebalance_orders_buy_sell_hold() -> None:
    current = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3,
            "current_weight": [0.1, 0.3, 0.2],
        }
    )
    target = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC", "DDD"],
            "date": ["2024-01-01"] * 4,
            "target_weight": [0.2, 0.1, 0.2, 0.1],
        }
    )

    orders = calculate_rebalance_orders(current, target)

    action_map = dict(zip(orders["symbol"], orders["action"], strict=True))
    assert action_map == {"AAA": "BUY", "BBB": "SELL", "CCC": "HOLD", "DDD": "BUY"}

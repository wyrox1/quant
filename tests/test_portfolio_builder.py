from __future__ import annotations

import pandas as pd

from quant_system.portfolio_engine.portfolio_builder import PortfolioBuilder
from quant_system.portfolio_engine.position_sizer import EqualWeightSizer


def test_portfolio_builder_generates_target_positions() -> None:
    signals = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-01"],
            "score": [1.0, 0.5],
            "rank": [1, 2],
            "signal": ["BUY", "HOLD"],
        }
    )
    builder = PortfolioBuilder(EqualWeightSizer(max_positions=5, max_weight_per_position=0.2))

    targets = builder.build(signals)

    assert targets["symbol"].tolist() == ["AAA"]
    assert targets["target_weight"].tolist() == [0.2]

from __future__ import annotations

import pandas as pd

from quant_system.alpha_model.config import FactorWeight
from quant_system.alpha_model.pipeline import AlphaPipeline
from quant_system.alpha_model.scorer import FactorScorer
from quant_system.alpha_model.selector import StockSelector
from quant_system.alpha_model.signal import SignalGenerator


def test_alpha_pipeline_end_to_end() -> None:
    factors = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3,
            "factor_name": ["return_20"] * 3,
            "factor_value": [3.0, 2.0, 1.0],
        }
    )
    pipeline = AlphaPipeline(
        scorer=FactorScorer([FactorWeight("return_20", 1.0, 1)]),
        selector=StockSelector(top_n=1),
        signal_generator=SignalGenerator(),
    )

    result = pipeline.run(factors)

    assert result["signal"].tolist() == ["BUY", "HOLD", "HOLD"]
    assert result["rank"].tolist() == [1, 2, 3]

"""End-to-end alpha model pipeline."""

from __future__ import annotations

import pandas as pd

from quant_system.alpha_model.scorer import FactorScorer
from quant_system.alpha_model.selector import StockSelector
from quant_system.alpha_model.signal import SignalGenerator


class AlphaPipeline:
    """Run factor scoring, stock selection, and signal generation."""

    def __init__(
        self,
        scorer: FactorScorer,
        selector: StockSelector,
        signal_generator: SignalGenerator,
    ) -> None:
        self.scorer = scorer
        self.selector = selector
        self.signal_generator = signal_generator

    def run(self, factors: pd.DataFrame) -> pd.DataFrame:
        """Return final alpha signals from long-form factor values."""

        scores = self.scorer.score(factors)
        selected = self.selector.select(scores)
        return self.signal_generator.generate(selected)

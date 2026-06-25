"""Portfolio builder that converts alpha signals into target positions."""

from __future__ import annotations

import pandas as pd

from quant_system.portfolio_engine.position_sizer import EqualWeightSizer


class PortfolioBuilder:
    """Build target positions from alpha model output."""

    def __init__(self, position_sizer: EqualWeightSizer) -> None:
        self.position_sizer = position_sizer

    def build(self, alpha_signals: pd.DataFrame) -> pd.DataFrame:
        """Return target positions without creating orders or simulating fills."""

        return self.position_sizer.size(alpha_signals)

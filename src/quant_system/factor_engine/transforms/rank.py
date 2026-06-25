"""Cross-sectional ranking transforms."""

from __future__ import annotations

import pandas as pd


def cross_sectional_rank(df: pd.DataFrame, value_col: str = "factor_value") -> pd.DataFrame:
    """Percentile-rank factor values within each date and factor_name cross-section."""

    frame = df.copy()
    frame[value_col] = frame.groupby(["date", "factor_name"])[value_col].rank(pct=True)
    return frame

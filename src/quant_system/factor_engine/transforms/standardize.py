"""Cross-sectional standardization transforms."""

from __future__ import annotations

import pandas as pd


def cross_sectional_zscore(df: pd.DataFrame, value_col: str = "factor_value") -> pd.DataFrame:
    """Z-score factor values within each date and factor_name cross-section."""

    frame = df.copy()
    grouped = frame.groupby(["date", "factor_name"])[value_col]
    mean = grouped.transform("mean")
    std = grouped.transform("std")
    frame[value_col] = (frame[value_col] - mean) / std.replace(0, pd.NA)
    return frame

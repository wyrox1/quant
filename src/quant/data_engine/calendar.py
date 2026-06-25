from __future__ import annotations

import pandas as pd


def align_to_calendar(frame: pd.DataFrame, calendar: pd.DataFrame) -> pd.DataFrame:
    """Left-align a data frame to a trading calendar by date.

    Missing trading days remain as rows with NaN values, which is useful when
    later modules need to detect suspension or missing-data gaps explicitly.
    """

    dates = pd.DataFrame({"date": pd.to_datetime(calendar["date"]).dt.normalize()})
    aligned = dates.merge(frame, on="date", how="left")
    return aligned.sort_values("date").reset_index(drop=True)

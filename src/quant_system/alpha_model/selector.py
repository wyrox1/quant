"""Stock ranking and selection from alpha scores."""

from __future__ import annotations

from math import ceil

import pandas as pd


class StockSelectorError(ValueError):
    """Raised when stock selection configuration or input is invalid."""


class StockSelector:
    """Rank scores by date and mark the selected symbols."""

    def __init__(self, top_n: int | None = None, top_pct: float | None = None) -> None:
        if top_n is None and top_pct is None:
            raise StockSelectorError("top_n or top_pct must be provided")
        if top_n is not None and top_pct is not None:
            raise StockSelectorError("provide only one of top_n or top_pct")
        if top_n is not None and top_n <= 0:
            raise StockSelectorError("top_n must be positive")
        if top_pct is not None and not 0 < top_pct <= 1:
            raise StockSelectorError("top_pct must be in (0, 1]")
        self.top_n = top_n
        self.top_pct = top_pct

    def select(self, scores: pd.DataFrame) -> pd.DataFrame:
        """Return score rows with per-date rank and selected columns."""

        required = {"symbol", "date", "score"}
        missing = sorted(required - set(scores.columns))
        if missing:
            raise StockSelectorError(f"missing score columns: {missing}")

        frame = scores.loc[:, ["symbol", "date", "score"]].copy()
        frame["symbol"] = frame["symbol"].astype(str)
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
        frame["score"] = pd.to_numeric(frame["score"], errors="coerce").astype("float64")
        frame = frame.dropna(subset=["date"])
        frame = frame.sort_values(["date", "score", "symbol"], ascending=[True, False, True])
        frame["rank"] = frame.groupby("date")["score"].rank(method="first", ascending=False).astype("int64")

        counts = frame.groupby("date")["symbol"].transform("count")
        if self.top_n is not None:
            thresholds = self.top_n
        else:
            thresholds = (counts * float(self.top_pct)).map(ceil)

        frame["selected"] = frame["rank"] <= thresholds
        return frame.reset_index(drop=True)

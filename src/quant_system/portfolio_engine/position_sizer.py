"""Position sizing rules for target portfolio construction."""

from __future__ import annotations

import pandas as pd

from quant_system.portfolio_engine.schema import validate_target_positions


class PositionSizerError(ValueError):
    """Raised when position sizing configuration or input is invalid."""


class EqualWeightSizer:
    """Allocate equal target weights to BUY signals within each date."""

    def __init__(
        self,
        max_positions: int,
        max_weight_per_position: float,
        cash_buffer: float = 0.0,
    ) -> None:
        if max_positions <= 0:
            raise PositionSizerError("max_positions must be positive")
        if not 0 < max_weight_per_position <= 1:
            raise PositionSizerError("max_weight_per_position must be in (0, 1]")
        if not 0 <= cash_buffer < 1:
            raise PositionSizerError("cash_buffer must be in [0, 1)")
        self.max_positions = max_positions
        self.max_weight_per_position = max_weight_per_position
        self.cash_buffer = cash_buffer

    def size(self, selected: pd.DataFrame) -> pd.DataFrame:
        """Create target positions from alpha signals."""

        required = {"symbol", "date", "rank", "signal"}
        missing = sorted(required - set(selected.columns))
        if missing:
            raise PositionSizerError(f"missing alpha signal columns: {missing}")

        frame = selected.copy()
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
        frame["signal"] = frame["signal"].astype(str).str.upper()
        buy = frame[frame["signal"] == "BUY"].copy()
        if buy.empty:
            return pd.DataFrame(columns=["symbol", "date", "target_weight", "reason"])

        rows: list[dict[str, object]] = []
        investable_weight = 1.0 - self.cash_buffer
        for date, group in buy.groupby("date", sort=True):
            candidates = group.sort_values(["rank", "symbol"]).head(self.max_positions)
            count = len(candidates)
            if count == 0:
                continue
            weight = min(investable_weight / count, self.max_weight_per_position)
            for _, row in candidates.iterrows():
                rows.append(
                    {
                        "symbol": row["symbol"],
                        "date": date,
                        "target_weight": weight,
                        "reason": "EQUAL_WEIGHT_BUY",
                    }
                )

        return validate_target_positions(pd.DataFrame(rows))

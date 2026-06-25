"""Basic position-level risk rules."""

from __future__ import annotations

import pandas as pd

from quant_system.risk_engine.schema import validate_risk_frame


class RiskRuleError(ValueError):
    """Raised when a risk rule receives invalid configuration or input."""


def _base_risk_frame(target_positions: pd.DataFrame) -> pd.DataFrame:
    required = {"symbol", "date", "target_weight"}
    missing = sorted(required - set(target_positions.columns))
    if missing:
        raise RiskRuleError(f"missing target position columns: {missing}")
    frame = target_positions.loc[:, ["symbol", "date", "target_weight"]].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["target_weight"] = pd.to_numeric(frame["target_weight"], errors="coerce").astype("float64")
    frame["adjusted_weight"] = frame["target_weight"]
    frame["allowed"] = True
    frame["reason"] = "OK"
    return frame


class MaxWeightRule:
    """Cap each target weight at max_weight."""

    def __init__(self, max_weight: float) -> None:
        if not 0 < max_weight <= 1:
            raise RiskRuleError("max_weight must be in (0, 1]")
        self.max_weight = max_weight

    def apply(self, target_positions: pd.DataFrame) -> pd.DataFrame:
        """Return adjusted weights with oversized positions capped."""

        frame = _base_risk_frame(target_positions)
        capped = frame["adjusted_weight"] > self.max_weight
        frame.loc[capped, "adjusted_weight"] = self.max_weight
        frame.loc[capped, "reason"] = "MAX_WEIGHT_CAP"
        return validate_risk_frame(frame)


class MaxPositionsRule:
    """Keep only the highest-priority positions within each date."""

    def __init__(self, max_positions: int) -> None:
        if max_positions <= 0:
            raise RiskRuleError("max_positions must be positive")
        self.max_positions = max_positions

    def apply(self, target_positions: pd.DataFrame) -> pd.DataFrame:
        """Zero out positions beyond max_positions for each date."""

        frame = _base_risk_frame(target_positions)
        sort_cols = ["date"]
        ascending = [True]
        if "rank" in target_positions.columns:
            frame["rank"] = target_positions["rank"].to_numpy()
            sort_cols.append("rank")
            ascending.append(True)
        else:
            sort_cols.append("target_weight")
            ascending.append(False)
        frame = frame.sort_values(sort_cols + ["symbol"], ascending=ascending + [True])
        frame["position_order"] = frame.groupby("date").cumcount() + 1
        removed = frame["position_order"] > self.max_positions
        frame.loc[removed, "adjusted_weight"] = 0.0
        frame.loc[removed, "allowed"] = False
        frame.loc[removed, "reason"] = "MAX_POSITIONS_EXCEEDED"
        return validate_risk_frame(frame)

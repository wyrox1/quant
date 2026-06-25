"""Multi-factor score calculation."""

from __future__ import annotations

import pandas as pd

from quant_system.alpha_model.config import FactorWeight, normalize_factor_weights
from quant_system.factor_engine.schema import validate_factor_frame


class FactorScorerError(ValueError):
    """Raised when factor scoring cannot be completed."""


class FactorScorer:
    """Convert long-form factor values into one score per symbol/date."""

    def __init__(
        self,
        factor_weights: list[FactorWeight],
        normalize_weights: bool = True,
        missing_factor_policy: str = "raise",
    ) -> None:
        if missing_factor_policy not in {"raise", "fill_zero"}:
            raise FactorScorerError("missing_factor_policy must be 'raise' or 'fill_zero'")
        self.factor_weights = normalize_factor_weights(factor_weights, normalize_weights)
        self.missing_factor_policy = missing_factor_policy

    def score(self, factors: pd.DataFrame) -> pd.DataFrame:
        """Score configured factors using date/factor cross-sectional z-scores."""

        frame = validate_factor_frame(factors)
        configured_names = [factor.name for factor in self.factor_weights]
        available_names = set(frame["factor_name"])
        missing = sorted(set(configured_names) - available_names)
        if missing and self.missing_factor_policy == "raise":
            raise FactorScorerError(f"missing configured factors: {missing}")

        frame = frame[frame["factor_name"].isin(configured_names)].copy()
        if frame.empty:
            raise FactorScorerError("no configured factors are available for scoring")

        weight_map = {factor.name: factor.weight for factor in self.factor_weights}
        direction_map = {factor.name: factor.direction for factor in self.factor_weights}

        grouped = frame.groupby(["date", "factor_name"])["factor_value"]
        mean = grouped.transform("mean")
        std = grouped.transform("std")
        zscore = (frame["factor_value"] - mean) / std.replace(0, pd.NA)
        frame["zscore"] = zscore.fillna(0.0)
        frame["weighted_value"] = (
            frame["zscore"]
            * frame["factor_name"].map(direction_map).astype(float)
            * frame["factor_name"].map(weight_map).astype(float)
        )

        scores = (
            frame.groupby(["symbol", "date"], as_index=False)["weighted_value"]
            .sum()
            .rename(columns={"weighted_value": "score"})
        )

        return scores.sort_values(["date", "score", "symbol"], ascending=[True, False, True]).reset_index(
            drop=True
        )

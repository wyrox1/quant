"""Quantile return analysis for single factors."""

from __future__ import annotations

import pandas as pd

from quant_system.factor_engine.schema import validate_factor_frame
from quant_system.factor_research.schema import (
    validate_forward_returns,
    validate_quantile_returns,
)


QUANTILE_SUMMARY_COLUMNS = [
    "factor_name",
    "horizon",
    "quantile",
    "mean_forward_return",
    "n_periods",
]


def _assign_quantiles(values: pd.Series, n_quantiles: int) -> pd.Series:
    """Assign quantiles, falling back to ranked values when duplicates are heavy."""

    valid_count = values.notna().sum()
    if valid_count < 2:
        return pd.Series(pd.NA, index=values.index, dtype="Int64")

    bins = min(n_quantiles, int(valid_count))
    try:
        labels = pd.qcut(values, q=bins, labels=False, duplicates="drop")
    except ValueError:
        labels = pd.qcut(values.rank(method="first"), q=bins, labels=False, duplicates="drop")
    return (labels + 1).astype("Int64")


def calculate_quantile_returns(
    factors: pd.DataFrame,
    forward_returns: pd.DataFrame,
    n_quantiles: int = 5,
) -> pd.DataFrame:
    """Calculate mean forward returns by factor quantile."""

    if n_quantiles < 2:
        raise ValueError("n_quantiles must be at least 2")

    clean_factors = validate_factor_frame(factors)
    clean_returns = validate_forward_returns(forward_returns)
    merged = clean_factors.merge(clean_returns, on=["symbol", "date"], how="inner")

    rows: list[dict[str, object]] = []
    for keys, group in merged.groupby(["date", "factor_name", "horizon"], sort=True):
        date, factor_name, horizon = keys
        valid = group.dropna(subset=["factor_value", "forward_return"]).copy()
        if valid.empty:
            continue
        valid["quantile"] = _assign_quantiles(valid["factor_value"], n_quantiles)
        valid = valid.dropna(subset=["quantile"])
        for quantile, quantile_group in valid.groupby("quantile", sort=True):
            rows.append(
                {
                    "date": date,
                    "factor_name": factor_name,
                    "horizon": horizon,
                    "quantile": int(quantile),
                    "mean_forward_return": quantile_group["forward_return"].mean(),
                    "n_obs": int(len(quantile_group)),
                }
            )

    return validate_quantile_returns(
        pd.DataFrame(
            rows,
            columns=[
                "date",
                "factor_name",
                "horizon",
                "quantile",
                "mean_forward_return",
                "n_obs",
            ],
        )
    )


def summarize_quantile_returns(quantile_returns: pd.DataFrame) -> pd.DataFrame:
    """Summarize quantile returns across dates."""

    clean = validate_quantile_returns(quantile_returns)
    summary = (
        clean.groupby(["factor_name", "horizon", "quantile"], sort=True)
        .agg(
            mean_forward_return=("mean_forward_return", "mean"),
            n_periods=("date", "count"),
        )
        .reset_index()
    )
    return summary.loc[:, QUANTILE_SUMMARY_COLUMNS]

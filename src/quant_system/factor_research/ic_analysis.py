"""IC and Rank IC analysis."""

from __future__ import annotations

import math

import pandas as pd

from quant_system.factor_engine.schema import validate_factor_frame
from quant_system.factor_research.schema import validate_forward_returns, validate_ic_results


IC_SUMMARY_COLUMNS = [
    "factor_name",
    "horizon",
    "mean_ic",
    "mean_rank_ic",
    "ic_std",
    "rank_ic_std",
    "ic_ir",
    "rank_ic_ir",
    "positive_ic_rate",
    "n_periods",
]


def calculate_ic(
    factors: pd.DataFrame,
    forward_returns: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate daily Pearson IC and Spearman Rank IC by factor and horizon."""

    clean_factors = validate_factor_frame(factors)
    clean_returns = validate_forward_returns(forward_returns)
    merged = clean_factors.merge(clean_returns, on=["symbol", "date"], how="inner")

    rows: list[dict[str, object]] = []
    group_cols = ["date", "factor_name", "horizon"]
    for keys, group in merged.groupby(group_cols, sort=True):
        date, factor_name, horizon = keys
        valid = group.dropna(subset=["factor_value", "forward_return"])
        n_obs = len(valid)
        if n_obs < 2:
            ic = math.nan
            rank_ic = math.nan
        else:
            ic = valid["factor_value"].corr(valid["forward_return"], method="pearson")
            rank_ic = valid["factor_value"].corr(valid["forward_return"], method="spearman")
        rows.append(
            {
                "date": date,
                "factor_name": factor_name,
                "horizon": horizon,
                "ic": ic,
                "rank_ic": rank_ic,
                "n_obs": n_obs,
            }
        )

    return validate_ic_results(pd.DataFrame(rows, columns=["date", "factor_name", "horizon", "ic", "rank_ic", "n_obs"]))


def summarize_ic(ic_results: pd.DataFrame) -> pd.DataFrame:
    """Summarize IC series by factor and horizon."""

    clean = validate_ic_results(ic_results)
    rows: list[dict[str, object]] = []
    for (factor_name, horizon), group in clean.groupby(["factor_name", "horizon"], sort=True):
        ic = group["ic"].dropna()
        rank_ic = group["rank_ic"].dropna()
        mean_ic = ic.mean()
        mean_rank_ic = rank_ic.mean()
        ic_std = ic.std(ddof=1)
        rank_ic_std = rank_ic.std(ddof=1)
        rows.append(
            {
                "factor_name": factor_name,
                "horizon": horizon,
                "mean_ic": mean_ic,
                "mean_rank_ic": mean_rank_ic,
                "ic_std": ic_std,
                "rank_ic_std": rank_ic_std,
                "ic_ir": mean_ic / ic_std if pd.notna(ic_std) and ic_std != 0 else math.nan,
                "rank_ic_ir": (
                    mean_rank_ic / rank_ic_std
                    if pd.notna(rank_ic_std) and rank_ic_std != 0
                    else math.nan
                ),
                "positive_ic_rate": float((ic > 0).mean()) if len(ic) else math.nan,
                "n_periods": int(len(group)),
            }
        )

    return pd.DataFrame(rows, columns=IC_SUMMARY_COLUMNS)

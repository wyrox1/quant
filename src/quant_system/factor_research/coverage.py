"""Factor coverage analysis."""

from __future__ import annotations

import pandas as pd

from quant_system.factor_engine.schema import validate_factor_frame
from quant_system.factor_research.schema import validate_factor_coverage


COVERAGE_SUMMARY_COLUMNS = [
    "factor_name",
    "mean_coverage",
    "min_coverage",
    "max_coverage",
    "n_periods",
]


def calculate_factor_coverage(
    factors: pd.DataFrame,
    universe: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Calculate valid factor coverage by date and factor."""

    clean_factors = validate_factor_frame(factors)
    rows: list[dict[str, object]] = []

    if universe is None:
        for (date, factor_name), group in clean_factors.groupby(["date", "factor_name"], sort=True):
            n_total = group["symbol"].nunique()
            n_valid = group.dropna(subset=["factor_value"])["symbol"].nunique()
            rows.append(
                {
                    "date": date,
                    "factor_name": factor_name,
                    "coverage": n_valid / n_total if n_total else 0.0,
                    "n_total": n_total,
                    "n_valid": n_valid,
                }
            )
    else:
        required = {"symbol", "date"}
        missing = sorted(required - set(universe.columns))
        if missing:
            raise ValueError(f"missing universe columns: {missing}")
        clean_universe = universe.loc[:, ["symbol", "date"]].copy()
        clean_universe["symbol"] = clean_universe["symbol"].astype(str)
        clean_universe["date"] = pd.to_datetime(
            clean_universe["date"], errors="coerce"
        ).dt.normalize()
        clean_universe = clean_universe.dropna(subset=["date"]).drop_duplicates()

        for (date, factor_name), group in clean_factors.groupby(["date", "factor_name"], sort=True):
            universe_for_date = clean_universe[clean_universe["date"] == date]
            n_total = universe_for_date["symbol"].nunique()
            valid_symbols = set(group.dropna(subset=["factor_value"])["symbol"])
            n_valid = len(valid_symbols & set(universe_for_date["symbol"]))
            rows.append(
                {
                    "date": date,
                    "factor_name": factor_name,
                    "coverage": n_valid / n_total if n_total else 0.0,
                    "n_total": n_total,
                    "n_valid": n_valid,
                }
            )

    return validate_factor_coverage(pd.DataFrame(rows, columns=["date", "factor_name", "coverage", "n_total", "n_valid"]))


def summarize_factor_coverage(coverage: pd.DataFrame) -> pd.DataFrame:
    """Summarize coverage by factor."""

    clean = validate_factor_coverage(coverage)
    summary = (
        clean.groupby("factor_name", sort=True)
        .agg(
            mean_coverage=("coverage", "mean"),
            min_coverage=("coverage", "min"),
            max_coverage=("coverage", "max"),
            n_periods=("date", "count"),
        )
        .reset_index()
    )
    return summary.loc[:, COVERAGE_SUMMARY_COLUMNS]

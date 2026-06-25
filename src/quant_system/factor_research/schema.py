"""Schemas for factor research outputs."""

from __future__ import annotations

import pandas as pd


FORWARD_RETURN_COLUMNS = ["symbol", "date", "horizon", "forward_return"]
IC_RESULT_COLUMNS = ["date", "factor_name", "horizon", "ic", "rank_ic", "n_obs"]
QUANTILE_RETURN_COLUMNS = [
    "date",
    "factor_name",
    "horizon",
    "quantile",
    "mean_forward_return",
    "n_obs",
]
COVERAGE_COLUMNS = ["date", "factor_name", "coverage", "n_total", "n_valid"]


class FactorResearchSchemaError(ValueError):
    """Raised when factor research output does not match its schema."""


def _validate_columns(df: pd.DataFrame, columns: list[str], label: str) -> pd.DataFrame:
    missing = sorted(set(columns) - set(df.columns))
    if missing:
        raise FactorResearchSchemaError(f"missing {label} columns: {missing}")
    return df.loc[:, columns].copy()


def validate_forward_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Validate forward-return output."""

    frame = _validate_columns(df, FORWARD_RETURN_COLUMNS, "forward return")
    frame["symbol"] = frame["symbol"].astype(str)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["horizon"] = pd.to_numeric(frame["horizon"], errors="coerce").astype("Int64")
    frame["forward_return"] = pd.to_numeric(frame["forward_return"], errors="coerce").astype(
        "float64"
    )
    return frame.dropna(subset=["date"]).sort_values(["symbol", "date", "horizon"]).reset_index(
        drop=True
    )


def validate_ic_results(df: pd.DataFrame) -> pd.DataFrame:
    """Validate IC and Rank IC output."""

    frame = _validate_columns(df, IC_RESULT_COLUMNS, "IC result")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["factor_name"] = frame["factor_name"].astype(str)
    frame["horizon"] = pd.to_numeric(frame["horizon"], errors="coerce").astype("Int64")
    frame["ic"] = pd.to_numeric(frame["ic"], errors="coerce").astype("float64")
    frame["rank_ic"] = pd.to_numeric(frame["rank_ic"], errors="coerce").astype("float64")
    frame["n_obs"] = pd.to_numeric(frame["n_obs"], errors="coerce").astype("Int64")
    return frame.dropna(subset=["date"]).sort_values(["factor_name", "horizon", "date"]).reset_index(
        drop=True
    )


def validate_quantile_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Validate quantile forward-return output."""

    frame = _validate_columns(df, QUANTILE_RETURN_COLUMNS, "quantile return")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["factor_name"] = frame["factor_name"].astype(str)
    for column in ["horizon", "quantile", "n_obs"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce").astype("Int64")
    frame["mean_forward_return"] = pd.to_numeric(
        frame["mean_forward_return"], errors="coerce"
    ).astype("float64")
    return frame.dropna(subset=["date"]).sort_values(
        ["factor_name", "horizon", "date", "quantile"]
    ).reset_index(drop=True)


def validate_factor_coverage(df: pd.DataFrame) -> pd.DataFrame:
    """Validate factor coverage output."""

    frame = _validate_columns(df, COVERAGE_COLUMNS, "factor coverage")
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
    frame["factor_name"] = frame["factor_name"].astype(str)
    frame["coverage"] = pd.to_numeric(frame["coverage"], errors="coerce").astype("float64")
    frame["n_total"] = pd.to_numeric(frame["n_total"], errors="coerce").astype("Int64")
    frame["n_valid"] = pd.to_numeric(frame["n_valid"], errors="coerce").astype("Int64")
    return frame.dropna(subset=["date"]).sort_values(["factor_name", "date"]).reset_index(
        drop=True
    )

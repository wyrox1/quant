"""Factor correlation analysis."""

from __future__ import annotations

import pandas as pd

from quant_system.factor_engine.schema import validate_factor_frame


HIGH_CORRELATION_COLUMNS = ["factor_a", "factor_b", "correlation"]


def calculate_factor_correlation(
    factors: pd.DataFrame,
    method: str = "spearman",
) -> pd.DataFrame:
    """Calculate a factor-by-factor correlation matrix."""

    method = method.lower()
    if method not in {"pearson", "spearman"}:
        raise ValueError("method must be 'pearson' or 'spearman'")

    clean = validate_factor_frame(factors)
    wide = clean.pivot_table(
        index=["symbol", "date"],
        columns="factor_name",
        values="factor_value",
        aggfunc="mean",
    )
    return wide.corr(method=method)


def find_highly_correlated_factors(
    corr: pd.DataFrame,
    threshold: float = 0.8,
) -> pd.DataFrame:
    """Return unique factor pairs whose absolute correlation exceeds a threshold."""

    rows: list[dict[str, object]] = []
    columns = list(corr.columns)
    for i, factor_a in enumerate(columns):
        for factor_b in columns[i + 1 :]:
            value = corr.loc[factor_a, factor_b]
            if pd.notna(value) and abs(float(value)) >= threshold:
                rows.append(
                    {
                        "factor_a": factor_a,
                        "factor_b": factor_b,
                        "correlation": float(value),
                    }
                )
    return pd.DataFrame(rows, columns=HIGH_CORRELATION_COLUMNS)

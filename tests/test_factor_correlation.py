from __future__ import annotations

import pandas as pd
import pytest

from quant_system.factor_research.correlation import (
    calculate_factor_correlation,
    find_highly_correlated_factors,
)


def make_factors() -> pd.DataFrame:
    """Build correlated factor fixture."""

    rows = []
    for symbol, x, y, z in [("AAA", 1, 2, 3), ("BBB", 2, 4, 2), ("CCC", 3, 6, 1)]:
        for factor_name, value in {"x": x, "y": y, "z": z}.items():
            rows.append(
                {
                    "symbol": symbol,
                    "date": "2024-01-01",
                    "factor_name": factor_name,
                    "factor_value": value,
                }
            )
    return pd.DataFrame(rows)


def test_factor_correlation_pearson_and_spearman() -> None:
    """Correlation matrix should support Pearson and Spearman."""

    pearson = calculate_factor_correlation(make_factors(), method="pearson")
    spearman = calculate_factor_correlation(make_factors(), method="spearman")

    assert pearson.loc["x", "y"] == pytest.approx(1.0)
    assert spearman.loc["x", "z"] == pytest.approx(-1.0)


def test_factor_correlation_unknown_method_raises() -> None:
    """Unknown correlation methods should fail clearly."""

    with pytest.raises(ValueError, match="method"):
        calculate_factor_correlation(make_factors(), method="kendall")


def test_find_highly_correlated_factors() -> None:
    """High-correlation helper should return unique factor pairs."""

    corr = calculate_factor_correlation(make_factors(), method="pearson")
    high = find_highly_correlated_factors(corr, threshold=0.9)

    assert {"x", "y"} == {high.iloc[0]["factor_a"], high.iloc[0]["factor_b"]}

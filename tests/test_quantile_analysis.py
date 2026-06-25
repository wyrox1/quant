from __future__ import annotations

import pandas as pd

from quant_system.factor_research.quantile_analysis import (
    calculate_quantile_returns,
    summarize_quantile_returns,
)


def make_quantile_factors(values: list[float]) -> pd.DataFrame:
    """Build one-date factors for quantile tests."""

    symbols = [f"S{i}" for i in range(len(values))]
    return pd.DataFrame(
        {
            "symbol": symbols,
            "date": ["2024-01-01"] * len(values),
            "factor_name": ["momentum"] * len(values),
            "factor_value": values,
        }
    )


def make_returns(n: int) -> pd.DataFrame:
    """Build aligned forward returns."""

    return pd.DataFrame(
        {
            "symbol": [f"S{i}" for i in range(n)],
            "date": ["2024-01-01"] * n,
            "horizon": [1] * n,
            "forward_return": [i / 100 for i in range(n)],
        }
    )


def test_quantile_returns_groups_factor_values() -> None:
    """Factor values should be split into quantile return buckets."""

    factors = make_quantile_factors([1, 2, 3, 4, 5])
    result = calculate_quantile_returns(factors, make_returns(5), n_quantiles=5)

    assert set(result["quantile"]) == {1, 2, 3, 4, 5}
    assert result[result["quantile"] == 5].iloc[0]["mean_forward_return"] == 0.04


def test_quantile_returns_duplicate_values_do_not_crash() -> None:
    """Heavy duplicate values should not make quantile analysis fail."""

    factors = make_quantile_factors([1, 1, 1, 1, 1])
    result = calculate_quantile_returns(factors, make_returns(5), n_quantiles=5)

    assert list(result.columns) == [
        "date",
        "factor_name",
        "horizon",
        "quantile",
        "mean_forward_return",
        "n_obs",
    ]


def test_summarize_quantile_returns() -> None:
    """Quantile summary should aggregate across dates."""

    factors = make_quantile_factors([1, 2, 3, 4, 5])
    result = calculate_quantile_returns(factors, make_returns(5), n_quantiles=5)
    summary = summarize_quantile_returns(result)

    assert "mean_forward_return" in summary.columns
    assert summary["n_periods"].min() == 1

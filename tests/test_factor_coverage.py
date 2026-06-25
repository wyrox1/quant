from __future__ import annotations

import pandas as pd
import pytest

from quant_system.factor_research.coverage import (
    calculate_factor_coverage,
    summarize_factor_coverage,
)


def make_factors() -> pd.DataFrame:
    """Build factor coverage fixture."""

    return pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3,
            "factor_name": ["value"] * 3,
            "factor_value": [1.0, None, 3.0],
        }
    )


def test_factor_coverage_without_universe() -> None:
    """Without a universe, denominator is symbols with factor rows."""

    coverage = calculate_factor_coverage(make_factors())

    assert coverage.iloc[0]["n_total"] == 3
    assert coverage.iloc[0]["n_valid"] == 2
    assert coverage.iloc[0]["coverage"] == pytest.approx(2 / 3)


def test_factor_coverage_with_universe() -> None:
    """With a universe, denominator should come from universe rows."""

    universe = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC", "DDD"],
            "date": ["2024-01-01"] * 4,
        }
    )
    coverage = calculate_factor_coverage(make_factors(), universe=universe)

    assert coverage.iloc[0]["n_total"] == 4
    assert coverage.iloc[0]["n_valid"] == 2
    assert coverage.iloc[0]["coverage"] == pytest.approx(0.5)


def test_summarize_factor_coverage() -> None:
    """Coverage summary should report mean/min/max coverage."""

    summary = summarize_factor_coverage(calculate_factor_coverage(make_factors()))

    assert summary.iloc[0]["mean_coverage"] == pytest.approx(2 / 3)
    assert summary.iloc[0]["n_periods"] == 1

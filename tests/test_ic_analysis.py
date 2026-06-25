from __future__ import annotations

import math

import pandas as pd
import pytest

from quant_system.factor_research.ic_analysis import calculate_ic, summarize_ic


def make_factors() -> pd.DataFrame:
    """Return two dates of monotonic factor values."""

    return pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC", "AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3 + ["2024-01-02"] * 3,
            "factor_name": ["value"] * 6,
            "factor_value": [1.0, 2.0, 3.0, 3.0, 2.0, 1.0],
        }
    )


def make_forward_returns() -> pd.DataFrame:
    """Return forward returns aligned with factor dates."""

    return pd.DataFrame(
        {
            "symbol": ["AAA", "BBB", "CCC", "AAA", "BBB", "CCC"],
            "date": ["2024-01-01"] * 3 + ["2024-01-02"] * 3,
            "horizon": [1] * 6,
            "forward_return": [0.01, 0.02, 0.03, 0.03, 0.02, 0.01],
        }
    )


def test_calculate_ic_groups_by_date_factor_horizon() -> None:
    """IC should be calculated per date/factor/horizon."""

    ic = calculate_ic(make_factors(), make_forward_returns())

    assert len(ic) == 2
    assert set(ic["date"].dt.strftime("%Y-%m-%d")) == {"2024-01-01", "2024-01-02"}
    assert ic["n_obs"].tolist() == [3, 3]


def test_calculate_rank_ic() -> None:
    """Rank IC should capture monotonic relationships."""

    ic = calculate_ic(make_factors(), make_forward_returns())

    assert ic.iloc[0]["rank_ic"] == pytest.approx(1.0)
    assert ic.iloc[1]["rank_ic"] == pytest.approx(1.0)


def test_calculate_ic_insufficient_samples_returns_nan() -> None:
    """At least two valid samples are required to calculate IC."""

    factors = make_factors().iloc[[0]]
    returns = make_forward_returns().iloc[[0]]

    ic = calculate_ic(factors, returns)

    assert math.isnan(ic.iloc[0]["ic"])
    assert math.isnan(ic.iloc[0]["rank_ic"])
    assert ic.iloc[0]["n_obs"] == 1


def test_summarize_ic_outputs_ir_and_positive_rate() -> None:
    """IC summary should include means, IR, positive rate, and period counts."""

    ic = calculate_ic(make_factors(), make_forward_returns())
    summary = summarize_ic(ic)

    assert summary.iloc[0]["mean_ic"] == pytest.approx(1.0)
    assert summary.iloc[0]["positive_ic_rate"] == pytest.approx(1.0)
    assert summary.iloc[0]["n_periods"] == 2

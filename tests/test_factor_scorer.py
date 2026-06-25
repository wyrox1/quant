from __future__ import annotations

import pandas as pd
import pytest

from quant_system.alpha_model.config import FactorWeight
from quant_system.alpha_model.scorer import FactorScorer, FactorScorerError


def make_factor_frame() -> pd.DataFrame:
    rows = []
    for date in ["2024-01-01", "2024-01-02"]:
        rows.extend(
            [
                {
                    "symbol": "AAA",
                    "date": date,
                    "factor_name": "return_20",
                    "factor_value": 3.0,
                },
                {
                    "symbol": "BBB",
                    "date": date,
                    "factor_name": "return_20",
                    "factor_value": 2.0,
                },
                {
                    "symbol": "CCC",
                    "date": date,
                    "factor_name": "return_20",
                    "factor_value": 1.0,
                },
                {
                    "symbol": "AAA",
                    "date": date,
                    "factor_name": "volatility_20",
                    "factor_value": 3.0,
                },
                {
                    "symbol": "BBB",
                    "date": date,
                    "factor_name": "volatility_20",
                    "factor_value": 2.0,
                },
                {
                    "symbol": "CCC",
                    "date": date,
                    "factor_name": "volatility_20",
                    "factor_value": 1.0,
                },
            ]
        )
    return pd.DataFrame(rows)


def test_factor_scorer_combines_scores_and_direction() -> None:
    scorer = FactorScorer(
        [
            FactorWeight("return_20", 0.5, 1),
            FactorWeight("volatility_20", 0.5, -1),
        ]
    )

    scores = scorer.score(make_factor_frame())
    first_date = scores[scores["date"] == pd.Timestamp("2024-01-01")]

    score_map = dict(zip(first_date["symbol"], first_date["score"], strict=True))
    assert score_map["AAA"] == pytest.approx(0.0)
    assert score_map["BBB"] == pytest.approx(0.0)
    assert score_map["CCC"] == pytest.approx(0.0)


def test_factor_scorer_standardizes_by_date_and_factor_name() -> None:
    factors = make_factor_frame()
    factors.loc[
        (factors["date"] == "2024-01-02") & (factors["factor_name"] == "return_20"),
        "factor_value",
    ] = [30.0, 20.0, 10.0]
    scorer = FactorScorer([FactorWeight("return_20", 1.0, 1)])

    scores = scorer.score(factors)
    first = scores[scores["date"] == pd.Timestamp("2024-01-01")]["score"].tolist()
    second = scores[scores["date"] == pd.Timestamp("2024-01-02")]["score"].tolist()

    assert first == pytest.approx(second)


def test_factor_scorer_handles_nan_as_zero_after_standardization() -> None:
    factors = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-01"],
            "factor_name": ["return_20", "return_20"],
            "factor_value": [1.0, None],
        }
    )
    scorer = FactorScorer([FactorWeight("return_20", 1.0, 1)])

    scores = scorer.score(factors)

    assert scores["score"].fillna(0).tolist() == pytest.approx([0.0, 0.0])


def test_factor_scorer_missing_factor_raises_by_default() -> None:
    scorer = FactorScorer(
        [
            FactorWeight("return_20", 1.0),
            FactorWeight("missing_factor", 1.0),
        ]
    )

    with pytest.raises(FactorScorerError, match="missing configured factors"):
        scorer.score(make_factor_frame())


def test_factor_scorer_missing_factor_can_fill_zero() -> None:
    scorer = FactorScorer(
        [
            FactorWeight("return_20", 1.0),
            FactorWeight("missing_factor", 1.0),
        ],
        missing_factor_policy="fill_zero",
    )

    scores = scorer.score(make_factor_frame())

    assert set(scores["symbol"]) == {"AAA", "BBB", "CCC"}

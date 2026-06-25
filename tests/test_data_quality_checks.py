from __future__ import annotations

import pandas as pd

from quant_system.data_quality.checks import (
    check_date_gaps,
    check_duplicate_dates,
    check_ohlc_consistency,
    check_paused_field,
    check_price_limit_fields,
    check_required_columns,
    check_return_outliers,
    check_volume_amount,
    run_data_quality_checks,
)
from quant_system.data_quality.schema import QUALITY_ISSUE_COLUMNS


def good_bars() -> pd.DataFrame:
    """Return a compact valid daily bars fixture."""

    return pd.DataFrame(
        {
            "symbol": ["000001.SZ", "000001.SZ", "000002.SZ", "000002.SZ"],
            "date": ["2024-01-02", "2024-01-03", "2024-01-02", "2024-01-03"],
            "open": [10.0, 10.1, 20.0, 20.1],
            "high": [10.3, 10.4, 20.3, 20.4],
            "low": [9.8, 9.9, 19.8, 19.9],
            "close": [10.1, 10.2, 20.1, 20.2],
            "volume": [1000.0, 1100.0, 2000.0, 2100.0],
            "amount": [100000.0, 112000.0, 400000.0, 422000.0],
            "source": ["mock", "mock", "mock", "mock"],
        }
    )


def test_required_columns_check_reports_missing_fields() -> None:
    """Missing required standard fields should become ERROR issues."""

    issues = check_required_columns(good_bars().drop(columns=["source", "amount"]))

    assert set(issues["value"]) == {"amount", "source"}
    assert issues["severity"].tolist() == ["ERROR", "ERROR"]


def test_duplicate_dates_check_reports_symbol_date_duplicates() -> None:
    """Duplicate symbol/date rows should be detected per symbol."""

    bars = pd.concat([good_bars(), good_bars().iloc[[0]]], ignore_index=True)
    issues = check_duplicate_dates(bars)

    assert len(issues) == 1
    assert issues.iloc[0]["check_name"] == "duplicate_dates"
    assert issues.iloc[0]["value"] == 2


def test_ohlc_check_reports_high_lower_than_low() -> None:
    """high < low is a hard OHLC consistency error."""

    bars = good_bars().iloc[[0]].copy()
    bars.loc[:, "high"] = 9.0
    bars.loc[:, "low"] = 10.0

    issues = check_ohlc_consistency(bars)

    assert "high is lower than low" in issues["message"].tolist()


def test_ohlc_check_reports_open_close_outside_range() -> None:
    """Open and close prices should sit inside the low/high range."""

    bars = good_bars().iloc[[0, 1]].copy()
    bars.loc[bars.index[0], "open"] = 11.0
    bars.loc[bars.index[1], "close"] = 9.0

    issues = check_ohlc_consistency(bars)

    assert "open is above high" in issues["message"].tolist()
    assert "close is below low" in issues["message"].tolist()


def test_ohlc_check_reports_non_positive_prices() -> None:
    """Non-positive OHLC prices should be ERROR issues."""

    bars = good_bars().iloc[[0]].copy()
    bars.loc[:, "open"] = 0.0

    issues = check_ohlc_consistency(bars)

    assert "open is non-positive" in issues["message"].tolist()
    assert set(issues["severity"]) == {"ERROR"}


def test_volume_amount_check_reports_negative_values_as_errors() -> None:
    """Negative volume and amount are hard errors."""

    bars = good_bars().iloc[[0]].copy()
    bars.loc[:, "volume"] = -1.0
    bars.loc[:, "amount"] = -10.0

    issues = check_volume_amount(bars)

    assert set(issues["message"]) == {"volume is negative", "amount is negative"}
    assert set(issues["severity"]) == {"ERROR"}


def test_volume_amount_check_reports_zero_values_as_warnings() -> None:
    """Zero volume and amount are warnings because suspensions can be valid."""

    bars = good_bars().iloc[[0]].copy()
    bars.loc[:, "volume"] = 0.0
    bars.loc[:, "amount"] = 0.0

    issues = check_volume_amount(bars)

    assert set(issues["message"]) == {"volume is zero", "amount is zero"}
    assert set(issues["severity"]) == {"WARNING"}


def test_return_outlier_check_reports_large_symbol_return() -> None:
    """Large close-to-close moves should be flagged per symbol."""

    bars = good_bars().iloc[[0, 1]].copy()
    bars.loc[bars.index[1], "close"] = 20.0

    issues = check_return_outliers(bars, max_abs_return=0.25)

    assert len(issues) == 1
    assert issues.iloc[0]["check_name"] == "return_outlier"
    assert issues.iloc[0]["severity"] == "WARNING"


def test_return_outlier_check_does_not_cross_symbols() -> None:
    """Return checks should reset at symbol boundaries."""

    bars = pd.DataFrame(
        {
            "symbol": ["000001.SZ", "000002.SZ"],
            "date": ["2024-01-02", "2024-01-03"],
            "close": [10.0, 1000.0],
        }
    )

    issues = check_return_outliers(bars, max_abs_return=0.25)

    assert issues.empty
    assert list(issues.columns) == QUALITY_ISSUE_COLUMNS


def test_date_gap_check_reports_large_calendar_gap() -> None:
    """Large calendar gaps should be warnings until a real calendar is added."""

    bars = good_bars().iloc[[0, 1]].copy()
    bars.loc[bars.index[1], "date"] = "2024-01-20"

    issues = check_date_gaps(bars, max_calendar_gap_days=10)

    assert len(issues) == 1
    assert issues.iloc[0]["value"] == 18
    assert issues.iloc[0]["severity"] == "WARNING"


def test_price_limit_fields_check_reports_invalid_limit_order() -> None:
    """limit_up must be greater than limit_down when both fields exist."""

    bars = good_bars().iloc[[0]].copy()
    bars["limit_up"] = 9.0
    bars["limit_down"] = 10.0

    issues = check_price_limit_fields(bars)

    assert "price_limit_fields" in issues["check_name"].tolist()
    assert "limit_up is not greater than limit_down" in issues["message"].tolist()
    assert "ERROR" in issues["severity"].tolist()


def test_paused_field_check_reports_positive_volume_when_paused() -> None:
    """A paused row should not usually have positive volume."""

    bars = good_bars().iloc[[0]].copy()
    bars["paused"] = True

    issues = check_paused_field(bars)

    assert len(issues) == 1
    assert issues.iloc[0]["check_name"] == "paused_field"
    assert issues.iloc[0]["severity"] == "WARNING"


def test_normal_data_returns_empty_issues_with_schema() -> None:
    """A valid fixture should produce an empty issue table with stable columns."""

    issues = run_data_quality_checks(good_bars())

    assert issues.empty
    assert list(issues.columns) == QUALITY_ISSUE_COLUMNS


def test_run_data_quality_checks_merges_all_checks() -> None:
    """The aggregate runner should concatenate issues from multiple checks."""

    bars = good_bars().iloc[[0, 1]].copy()
    bars.loc[bars.index[0], "open"] = 0.0
    bars.loc[bars.index[1], "volume"] = 0.0
    bars = pd.concat([bars, bars.iloc[[0]]], ignore_index=True)

    issues = run_data_quality_checks(bars)

    assert {"duplicate_dates", "ohlc_consistency", "volume_amount"}.issubset(
        set(issues["check_name"])
    )

from __future__ import annotations

import pandas as pd

from quant_system.data_quality.report import (
    generate_data_quality_markdown,
    save_data_quality_report,
    summarize_quality_issues,
)


def sample_issues() -> pd.DataFrame:
    """Return a compact mixed-severity quality issue fixture."""

    return pd.DataFrame(
        {
            "symbol": ["000001.SZ", "000002.SZ", None],
            "date": ["2024-01-02", "2024-01-03", None],
            "check_name": ["ohlc_consistency", "volume_amount", "required_columns"],
            "severity": ["ERROR", "WARNING", "INFO"],
            "message": ["open is non-positive", "volume is zero", "schema checked"],
            "value": [0.0, 0.0, "source"],
        }
    )


def test_summarize_quality_issues_counts_by_severity() -> None:
    """Quality summary should include total and severity-specific counts."""

    summary = summarize_quality_issues(sample_issues())

    assert summary == {
        "total_issues": 3,
        "info_count": 1,
        "warning_count": 1,
        "error_count": 1,
    }


def test_markdown_report_contains_required_sections() -> None:
    """Markdown report should expose summary and issue samples."""

    report = generate_data_quality_markdown(sample_issues())

    assert "# Data Quality Report" in report
    assert "## Summary" in report
    assert "## Issues by Check" in report
    assert "## Sample Issues" in report
    assert "ohlc_consistency" in report


def test_markdown_report_handles_empty_issues() -> None:
    """No-issue reports should still be explicit."""

    empty = sample_issues().iloc[0:0]

    report = generate_data_quality_markdown(empty)

    assert "Total Issues: 0" in report
    assert "No issues found." in report


def test_save_data_quality_report_writes_file(tmp_path) -> None:
    """Report saving should create parent directories."""

    output = tmp_path / "nested" / "report.md"
    saved = save_data_quality_report("hello", output)

    assert saved == output
    assert output.read_text(encoding="utf-8") == "hello"

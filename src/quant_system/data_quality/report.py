"""Markdown reporting for data quality issues."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from quant_system.data_quality.schema import validate_quality_issues


def summarize_quality_issues(issues: pd.DataFrame) -> dict[str, int]:
    """Summarize issue counts by severity."""

    validated = validate_quality_issues(issues)
    severity_counts = validated["severity"].value_counts()
    return {
        "total_issues": int(len(validated)),
        "info_count": int(severity_counts.get("INFO", 0)),
        "warning_count": int(severity_counts.get("WARNING", 0)),
        "error_count": int(severity_counts.get("ERROR", 0)),
    }


def _format_date(value: object) -> str:
    """Format nullable dates for Markdown tables."""

    if pd.isna(value):
        return ""
    return pd.Timestamp(value).strftime("%Y-%m-%d")


def _escape_markdown_cell(value: object) -> str:
    """Keep table cells from breaking Markdown pipes."""

    if pd.isna(value):
        return ""
    return str(value).replace("|", "\\|")


def _markdown_table(df: pd.DataFrame, columns: list[str]) -> list[str]:
    """Render a small DataFrame as a GitHub-flavored Markdown table."""

    if df.empty:
        return ["No rows."]

    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for row in df.loc[:, columns].itertuples(index=False):
        lines.append("| " + " | ".join(_escape_markdown_cell(value) for value in row) + " |")
    return lines


def generate_data_quality_markdown(
    issues: pd.DataFrame,
    title: str = "Data Quality Report",
) -> str:
    """Generate a Markdown data quality report."""

    validated = validate_quality_issues(issues)
    summary = summarize_quality_issues(validated)

    by_check = (
        validated.groupby(["check_name", "severity"], dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values(["check_name", "severity"])
    )

    sample = validated.head(20).copy()
    if not sample.empty:
        sample["date"] = sample["date"].map(_format_date)

    lines = [
        f"# {title}",
        "",
        "## Summary",
        f"- Total Issues: {summary['total_issues']}",
        f"- Errors: {summary['error_count']}",
        f"- Warnings: {summary['warning_count']}",
        f"- Info: {summary['info_count']}",
        "",
        "## Issues by Check",
    ]
    if validated.empty:
        lines.append("No issues found.")
    else:
        lines.extend(_markdown_table(by_check, ["check_name", "severity", "count"]))

    lines.extend(["", "## Sample Issues"])
    if validated.empty:
        lines.append("No issues found.")
    else:
        lines.extend(
            _markdown_table(
                sample,
                ["symbol", "date", "check_name", "severity", "message", "value"],
            )
        )

    lines.append("")
    return "\n".join(lines)


def save_data_quality_report(content: str, output_path: Path | str) -> Path:
    """Save a data quality Markdown report and return its path."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path

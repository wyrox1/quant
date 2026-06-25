"""Markdown reports for factor research summaries."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def _format_value(value: object) -> str:
    """Format values for compact Markdown tables."""

    if pd.isna(value):
        return ""
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def _markdown_table(df: pd.DataFrame, max_rows: int = 20) -> list[str]:
    """Render a DataFrame as a Markdown table."""

    if df.empty:
        return ["No rows."]
    sample = df.head(max_rows)
    columns = [str(column) for column in sample.columns]
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for row in sample.itertuples(index=False):
        lines.append("| " + " | ".join(_format_value(value) for value in row) + " |")
    return lines


def generate_factor_research_report(
    ic_summary: pd.DataFrame,
    quantile_summary: pd.DataFrame,
    coverage_summary: pd.DataFrame,
    corr: pd.DataFrame | None = None,
    title: str = "Factor Research Report",
) -> str:
    """Generate a Markdown factor research report."""

    lines = [
        f"# {title}",
        "",
        "## IC Summary",
    ]
    lines.extend(_markdown_table(ic_summary))

    lines.extend(["", "## Quantile Return Summary"])
    lines.extend(_markdown_table(quantile_summary))

    lines.extend(["", "## Coverage Summary"])
    lines.extend(_markdown_table(coverage_summary))

    lines.extend(["", "## Factor Correlation"])
    if corr is None:
        lines.append("No correlation matrix provided.")
    else:
        corr_table = corr.reset_index().rename(columns={"index": "factor_name"})
        lines.extend(_markdown_table(corr_table))

    lines.extend(
        [
            "",
            "## Notes",
            "- This report is for factor research and demonstration only, not investment advice.",
            "",
        ]
    )
    return "\n".join(lines)


def save_factor_research_report(content: str, output_path: Path | str) -> Path:
    """Save a factor research report and return the path."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path

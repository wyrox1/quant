from __future__ import annotations

import pandas as pd

from quant_system.factor_research.report import (
    generate_factor_research_report,
    save_factor_research_report,
)


def test_factor_research_markdown_contains_sections() -> None:
    """Factor research report should include the key research sections."""

    report = generate_factor_research_report(
        ic_summary=pd.DataFrame({"factor_name": ["x"], "mean_ic": [0.1]}),
        quantile_summary=pd.DataFrame({"factor_name": ["x"], "quantile": [1]}),
        coverage_summary=pd.DataFrame({"factor_name": ["x"], "mean_coverage": [1.0]}),
        corr=pd.DataFrame([[1.0]], index=["x"], columns=["x"]),
    )

    assert "# Factor Research Report" in report
    assert "## IC Summary" in report
    assert "## Quantile Return Summary" in report
    assert "## Coverage Summary" in report
    assert "## Factor Correlation" in report


def test_save_factor_research_report_writes_file(tmp_path) -> None:
    """Report saver should create parent directories."""

    output = tmp_path / "reports" / "factor.md"
    saved = save_factor_research_report("hello", output)

    assert saved == output
    assert output.read_text(encoding="utf-8") == "hello"

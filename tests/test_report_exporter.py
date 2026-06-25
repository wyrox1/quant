from __future__ import annotations

import pandas as pd
import pytest

from quant_system.backtest_engine.engine import BacktestResult
from quant_system.reports.exporter import ReportExporter, ReportExporterError


def test_report_exporter_exports_dataframe(tmp_path) -> None:
    exporter = ReportExporter(tmp_path)

    path = exporter.export_dataframe(pd.DataFrame({"a": [1]}), "sample.csv")

    assert path.exists()
    assert path.read_text(encoding="utf-8").splitlines()[0] == "a"


def test_report_exporter_rejects_path_traversal(tmp_path) -> None:
    exporter = ReportExporter(tmp_path)

    with pytest.raises(ReportExporterError, match="unsafe"):
        exporter.export_dataframe(pd.DataFrame({"a": [1]}), "../escape.csv")


def test_report_exporter_exports_backtest_result(tmp_path) -> None:
    result = BacktestResult(
        equity_curve=pd.DataFrame({"date": ["2024-01-01"], "total_value": [100.0]}),
        positions=pd.DataFrame({"symbol": ["AAA"]}),
        trades=pd.DataFrame({"symbol": ["AAA"]}),
        metrics={"total_return": 0.0},
    )
    exporter = ReportExporter(tmp_path)

    paths = exporter.export_backtest_result(result)

    assert set(paths) == {"equity_curve", "positions", "trades"}
    assert all(path.exists() for path in paths.values())

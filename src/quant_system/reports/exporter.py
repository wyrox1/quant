"""CSV export helpers for backtest outputs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from quant_system.backtest_engine import BacktestResult


class ReportExporterError(ValueError):
    """Raised when an export path or payload is invalid."""


class ReportExporter:
    """Export backtest result tables into a controlled output directory."""

    def __init__(self, output_dir: Path | str) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, filename: str) -> Path:
        candidate = Path(filename)
        if candidate.is_absolute() or ".." in candidate.parts:
            raise ReportExporterError(f"unsafe export filename: {filename}")
        output = self.output_dir / candidate
        output.parent.mkdir(parents=True, exist_ok=True)
        return output

    def export_dataframe(self, df: pd.DataFrame, filename: str) -> Path:
        """Export one DataFrame as CSV and return the written path."""

        output = self._safe_path(filename)
        df.to_csv(output, index=False)
        return output

    def export_backtest_result(self, result: BacktestResult) -> dict[str, Path]:
        """Export equity curve, positions, and trades as CSV files."""

        return {
            "equity_curve": self.export_dataframe(result.equity_curve, "equity_curve.csv"),
            "positions": self.export_dataframe(result.positions, "positions.csv"),
            "trades": self.export_dataframe(result.trades, "trades.csv"),
        }

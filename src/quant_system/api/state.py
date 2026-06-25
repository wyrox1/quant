"""In-memory API state for lightweight demo runs."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class BacktestRunState:
    """Store only the latest mock backtest summary in memory."""

    last_run_id: str | None = None
    last_run_type: str | None = None
    output_dir: str | None = None
    metrics: dict[str, float] = field(default_factory=dict)
    report_paths: dict[str, str] = field(default_factory=dict)

    def update(
        self,
        *,
        run_id: str,
        run_type: str,
        output_dir: str,
        metrics: dict[str, float],
        report_paths: dict[str, str],
    ) -> None:
        """Replace the latest run summary."""

        self.last_run_id = run_id
        self.last_run_type = run_type
        self.output_dir = output_dir
        self.metrics = dict(metrics)
        self.report_paths = dict(report_paths)

    def as_dict(self) -> dict[str, object]:
        """Return the latest state as a plain dictionary."""

        return {
            "has_run": self.last_run_id is not None,
            "run_id": self.last_run_id,
            "run_type": self.last_run_type,
            "output_dir": self.output_dir,
            "metrics": self.metrics,
            "report_paths": self.report_paths,
        }


app_state = BacktestRunState()

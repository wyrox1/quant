from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi.testclient import TestClient

from quant_system.api.app import create_app
from quant_system.api.routes import backtest as backtest_route
from quant_system.api.state import app_state


@dataclass(frozen=True)
class FakeDemoResult:
    """Small stand-in for E2EDemoResult used by API tests."""

    metrics: dict[str, float]
    report_paths: dict[str, Path]


def reset_state() -> None:
    """Keep API state isolated between tests."""

    app_state.last_run_id = None
    app_state.last_run_type = None
    app_state.output_dir = None
    app_state.metrics = {}
    app_state.report_paths = {}


def fake_run_e2e_demo(**kwargs) -> FakeDemoResult:
    """Return a deterministic fake result without running the real demo."""

    output_dir = Path(kwargs["output_dir"])
    return FakeDemoResult(
        metrics={"total_return": 0.12, "max_drawdown": -0.03},
        report_paths={
            "markdown": output_dir / "report.md",
            "equity_curve": output_dir / "equity_curve.csv",
        },
    )


def test_latest_backtest_initially_empty() -> None:
    """Latest endpoint should be empty before any run."""

    reset_state()
    client = TestClient(create_app())

    response = client.get("/api/backtest/latest")

    assert response.status_code == 200
    data = response.json()
    assert data["has_run"] is False
    assert data["metrics"] == {}
    assert data["report_paths"] == {}


def test_run_mock_backtest_updates_latest(monkeypatch) -> None:
    """POST run-mock should return a run summary and update latest state."""

    reset_state()
    monkeypatch.setattr(backtest_route, "run_e2e_demo", fake_run_e2e_demo)
    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-mock",
        json={"output_dir": "reports/backtest/api_test_mock", "initial_cash": 1_000_000},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["run_type"] == "mock"
    assert data["run_id"]
    assert data["metrics"]["total_return"] == 0.12
    assert "max_drawdown" in data["metrics"]
    assert data["report_paths"]["markdown"].endswith("report.md")

    latest = client.get("/api/backtest/latest").json()
    assert latest["has_run"] is True
    assert latest["run_id"] == data["run_id"]
    assert latest["run_type"] == "mock"
    assert latest["report_paths"] == data["report_paths"]


def test_run_mock_rejects_unsafe_output_dir(monkeypatch) -> None:
    """Path traversal in output_dir should fail before demo execution."""

    reset_state()
    monkeypatch.setattr(backtest_route, "run_e2e_demo", fake_run_e2e_demo)
    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-mock",
        json={"output_dir": "../outside"},
    )

    assert response.status_code == 400
    assert "output_dir" in response.json()["detail"]


def test_run_mock_rejects_unsafe_config_path(monkeypatch) -> None:
    """Path traversal in config_path should fail before config loading."""

    reset_state()
    monkeypatch.setattr(backtest_route, "run_e2e_demo", fake_run_e2e_demo)
    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-mock",
        json={
            "output_dir": "reports/backtest/api_test_mock",
            "config_path": "../secret.yaml",
        },
    )

    assert response.status_code == 400
    assert "config_path" in response.json()["detail"]


def test_run_mock_rejects_non_positive_initial_cash(monkeypatch) -> None:
    """Pydantic validation should reject non-positive initial cash."""

    reset_state()
    monkeypatch.setattr(backtest_route, "run_e2e_demo", fake_run_e2e_demo)
    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-mock",
        json={"output_dir": "reports/backtest/api_test_mock", "initial_cash": 0},
    )

    assert response.status_code == 422

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi.testclient import TestClient

from quant_system.api.app import create_app
from quant_system.api.routes import backtest as backtest_route
from quant_system.api.state import app_state
from quant_system.demo.real_data import RealDataDemoError


@dataclass(frozen=True)
class FakeRealDemoResult:
    """Small stand-in for real-data demo API tests."""

    metrics: dict[str, float]
    report_paths: dict[str, Path]


def reset_state() -> None:
    """Keep app_state isolated across tests."""

    app_state.last_run_id = None
    app_state.last_run_type = None
    app_state.output_dir = None
    app_state.metrics = {}
    app_state.report_paths = {}


def fake_run_real_data_demo(**kwargs) -> FakeRealDemoResult:
    """Return deterministic fake real-data results without reading local data."""

    output_dir = Path(kwargs["output_dir"])
    return FakeRealDemoResult(
        metrics={"total_return": 0.08, "max_drawdown": -0.02},
        report_paths={
            "markdown": output_dir / "report.md",
            "equity_curve": output_dir / "equity_curve.csv",
        },
    )


def test_run_real_backtest_updates_latest_and_reports(monkeypatch) -> None:
    """run-real should return a real run summary and update latest state."""

    reset_state()
    monkeypatch.setattr(backtest_route, "run_real_data_demo", fake_run_real_data_demo)
    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={
            "symbols": ["000001.SZ", "000002.SZ"],
            "store_dir": "data/processed/daily_bars",
            "output_dir": "reports/backtest/api_real",
            "initial_cash": 1_000_000,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["run_type"] == "real"
    assert data["run_id"]
    assert data["metrics"]["total_return"] == 0.08
    assert "max_drawdown" in data["metrics"]
    assert data["report_paths"]["markdown"].endswith("report.md")

    latest = client.get("/api/backtest/latest").json()
    assert latest["has_run"] is True
    assert latest["run_type"] == "real"
    assert latest["run_id"] == data["run_id"]

    reports = client.get("/api/reports/latest").json()
    assert reports["has_run"] is True
    assert reports["run_type"] == "real"
    assert reports["report_paths"] == data["report_paths"]


def test_run_real_rejects_empty_symbols() -> None:
    """symbols cannot be empty."""

    client = TestClient(create_app())

    response = client.post("/api/backtest/run-real", json={"symbols": []})

    assert response.status_code == 422


def test_run_real_rejects_absolute_store_dir(tmp_path) -> None:
    """store_dir cannot be absolute."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "store_dir": str(tmp_path)},
    )

    assert response.status_code == 422


def test_run_real_rejects_store_dir_traversal() -> None:
    """store_dir cannot contain traversal."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "store_dir": "../data"},
    )

    assert response.status_code == 422


def test_run_real_rejects_absolute_output_dir(tmp_path) -> None:
    """output_dir cannot be absolute."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "output_dir": str(tmp_path / "report")},
    )

    assert response.status_code == 422


def test_run_real_rejects_output_dir_traversal() -> None:
    """output_dir cannot contain traversal."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "output_dir": "reports/../tmp"},
    )

    assert response.status_code == 422


def test_run_real_rejects_output_dir_outside_reports() -> None:
    """output_dir must be under reports."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "output_dir": "tmp/api_real"},
    )

    assert response.status_code == 422


def test_run_real_missing_parquet_returns_clear_error(monkeypatch) -> None:
    """RealDataDemoError should become a clear 404 response."""

    def raise_missing(**kwargs):
        raise RealDataDemoError("local parquet not found for 000001.SZ")

    monkeypatch.setattr(backtest_route, "run_real_data_demo", raise_missing)
    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "output_dir": "reports/backtest/api_real"},
    )

    assert response.status_code == 404
    assert "local parquet not found" in response.json()["detail"]


def test_run_real_rejects_config_path_traversal() -> None:
    """config_path cannot contain traversal."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "config_path": "../strategy.yaml"},
    )

    assert response.status_code == 422


def test_run_real_rejects_config_path_outside_configs() -> None:
    """config_path must be under configs."""

    client = TestClient(create_app())

    response = client.post(
        "/api/backtest/run-real",
        json={"symbols": ["000001.SZ"], "config_path": "tmp/strategy.yaml"},
    )

    assert response.status_code == 422

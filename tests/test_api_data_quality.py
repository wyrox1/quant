from __future__ import annotations

import pandas as pd
from fastapi.testclient import TestClient

from quant_system.api.app import create_app
from quant_system.api.routes import data_quality as data_quality_route
from quant_system.data_engine import ParquetBarStore


def write_test_bars(root, symbol: str = "000001.SZ") -> None:
    """Write one local parquet file with a small data issue."""

    store = ParquetBarStore(root / "data" / "processed" / "daily_bars")
    bars = pd.DataFrame(
        {
            "symbol": [symbol, symbol, symbol],
            "date": ["2024-01-02", "2024-01-03", "2024-01-04"],
            "open": [10.0, 10.1, 10.2],
            "high": [10.3, 10.4, 10.5],
            "low": [9.8, 9.9, 10.0],
            "close": [10.1, 10.2, 10.3],
            "volume": [1000.0, 0.0, 1200.0],
            "amount": [100000.0, 0.0, 123000.0],
            "source": ["mock", "mock", "mock"],
            "adj_factor": [pd.NA, pd.NA, pd.NA],
            "paused": [pd.NA, pd.NA, pd.NA],
            "limit_up": [pd.NA, pd.NA, pd.NA],
            "limit_down": [pd.NA, pd.NA, pd.NA],
        }
    )
    store.save_daily_bars(symbol, bars)


def patch_project_root(monkeypatch, tmp_path) -> None:
    """Point the route at a temporary project root."""

    monkeypatch.setattr(data_quality_route, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(data_quality_route, "REPORTS_ROOT", tmp_path / "reports")


def test_data_quality_api_runs_from_tmp_parquet(monkeypatch, tmp_path) -> None:
    """Data quality API should read local parquet and write report files."""

    patch_project_root(monkeypatch, tmp_path)
    write_test_bars(tmp_path)
    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={
            "symbols": ["000001.SZ"],
            "store_dir": "data/processed/daily_bars",
            "output": "reports/data_quality/report.md",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["issue_count"] >= 1
    assert data["warning_count"] >= 1
    assert data["error_count"] >= 0
    assert data["report_path"] == "reports/data_quality/report.md"
    assert data["issues_path"] == "reports/data_quality/issues.csv"
    assert (tmp_path / data["report_path"]).exists()
    assert (tmp_path / data["issues_path"]).exists()


def test_data_quality_api_rejects_empty_symbols() -> None:
    """Symbols cannot be empty."""

    client = TestClient(create_app())

    response = client.post("/api/data-quality/check", json={"symbols": []})

    assert response.status_code == 422


def test_data_quality_api_rejects_absolute_store_dir(tmp_path) -> None:
    """Absolute store_dir should fail validation."""

    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={"symbols": ["000001.SZ"], "store_dir": str(tmp_path)},
    )

    assert response.status_code == 422


def test_data_quality_api_rejects_store_dir_traversal() -> None:
    """store_dir cannot contain path traversal."""

    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={"symbols": ["000001.SZ"], "store_dir": "../data"},
    )

    assert response.status_code == 422


def test_data_quality_api_rejects_absolute_output(tmp_path) -> None:
    """Absolute output should fail validation."""

    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={"symbols": ["000001.SZ"], "output": str(tmp_path / "report.md")},
    )

    assert response.status_code == 422


def test_data_quality_api_rejects_output_traversal() -> None:
    """output cannot contain path traversal."""

    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={"symbols": ["000001.SZ"], "output": "reports/../report.md"},
    )

    assert response.status_code == 422


def test_data_quality_api_rejects_output_outside_reports() -> None:
    """output must stay under reports/."""

    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={"symbols": ["000001.SZ"], "output": "tmp/report.md"},
    )

    assert response.status_code == 422


def test_data_quality_api_missing_parquet_returns_404(monkeypatch, tmp_path) -> None:
    """Missing local parquet should return a clear 404."""

    patch_project_root(monkeypatch, tmp_path)
    client = TestClient(create_app())

    response = client.post(
        "/api/data-quality/check",
        json={
            "symbols": ["000001.SZ"],
            "store_dir": "data/processed/daily_bars",
            "output": "reports/data_quality/report.md",
        },
    )

    assert response.status_code == 404
    assert "local parquet not found" in response.json()["detail"]

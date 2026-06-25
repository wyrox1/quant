from __future__ import annotations

from fastapi.testclient import TestClient

from quant_system.api.app import create_app
from quant_system.api.routes import reports as reports_route
from quant_system.api.state import app_state


def reset_state() -> None:
    """Keep latest report state isolated between tests."""

    app_state.last_run_id = None
    app_state.last_run_type = None
    app_state.output_dir = None
    app_state.metrics = {}
    app_state.report_paths = {}


def test_reports_latest_initially_empty() -> None:
    """Latest reports endpoint should be empty before a run."""

    reset_state()
    client = TestClient(create_app())

    response = client.get("/api/reports/latest")

    assert response.status_code == 200
    assert response.json() == {
        "has_run": False,
        "run_id": None,
        "run_type": None,
        "report_paths": {},
    }


def test_reports_latest_after_state_update() -> None:
    """Latest reports endpoint should expose paths from app_state."""

    reset_state()
    app_state.update(
        run_id="run-1",
        run_type="mock",
        output_dir="reports/backtest/api_mock",
        metrics={"total_return": 0.1},
        report_paths={"markdown": "reports/backtest/api_mock/report.md"},
    )
    client = TestClient(create_app())

    response = client.get("/api/reports/latest")

    assert response.status_code == 200
    data = response.json()
    assert data["has_run"] is True
    assert data["run_id"] == "run-1"
    assert data["run_type"] == "mock"
    assert data["report_paths"]["markdown"].endswith("report.md")


def test_report_file_reads_markdown(monkeypatch, tmp_path) -> None:
    """Reports file endpoint should read Markdown under reports/."""

    reports_root = tmp_path / "reports"
    file_path = reports_root / "backtest" / "api_mock" / "report.md"
    file_path.parent.mkdir(parents=True)
    file_path.write_text("# Report\n", encoding="utf-8")
    monkeypatch.setattr(reports_route, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(reports_route, "REPORTS_ROOT", reports_root)
    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": "reports/backtest/api_mock/report.md"})

    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "# Report\n"
    assert data["content_type"] == "text/markdown"


def test_report_file_reads_csv(monkeypatch, tmp_path) -> None:
    """Reports file endpoint should classify CSV as text/csv."""

    reports_root = tmp_path / "reports"
    file_path = reports_root / "data.csv"
    file_path.parent.mkdir(parents=True)
    file_path.write_text("a,b\n1,2\n", encoding="utf-8")
    monkeypatch.setattr(reports_route, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(reports_route, "REPORTS_ROOT", reports_root)
    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": "reports/data.csv"})

    assert response.status_code == 200
    assert response.json()["content_type"] == "text/csv"


def test_report_file_reads_html(monkeypatch, tmp_path) -> None:
    """Reports file endpoint should classify HTML as text/html."""

    reports_root = tmp_path / "reports"
    file_path = reports_root / "report.html"
    file_path.parent.mkdir(parents=True)
    file_path.write_text("<html></html>", encoding="utf-8")
    monkeypatch.setattr(reports_route, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(reports_route, "REPORTS_ROOT", reports_root)
    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": "reports/report.html"})

    assert response.status_code == 200
    assert response.json()["content_type"] == "text/html"


def test_report_file_missing_returns_404(monkeypatch, tmp_path) -> None:
    """Missing reports files should return 404."""

    reports_root = tmp_path / "reports"
    reports_root.mkdir()
    monkeypatch.setattr(reports_route, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(reports_route, "REPORTS_ROOT", reports_root)
    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": "reports/missing.md"})

    assert response.status_code == 404


def test_report_file_rejects_absolute_path(tmp_path) -> None:
    """Absolute paths should not be accepted."""

    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": str(tmp_path / "report.md")})

    assert response.status_code == 400


def test_report_file_rejects_path_traversal() -> None:
    """Path traversal should be rejected."""

    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": "reports/../configs/strategy.yaml"})

    assert response.status_code == 400


def test_report_file_rejects_reports_outside_path(monkeypatch, tmp_path) -> None:
    """Relative files outside reports/ should be rejected."""

    reports_root = tmp_path / "reports"
    reports_root.mkdir()
    monkeypatch.setattr(reports_route, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(reports_route, "REPORTS_ROOT", reports_root)
    client = TestClient(create_app())

    response = client.get("/api/reports/file", params={"path": "configs/strategy.yaml"})

    assert response.status_code == 400

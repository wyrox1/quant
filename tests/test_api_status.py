from __future__ import annotations

from fastapi.testclient import TestClient

from quant_system import __version__
from quant_system.api.app import create_app


def test_api_status() -> None:
    """Status endpoint should expose health, version, and module list."""

    app = create_app()
    client = TestClient(app)

    assert app.title == "Quant System API"
    response = client.get("/api/status")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["version"] == __version__
    assert "factor_engine" in data["modules"]
    assert "backtest_engine" in data["modules"]
    assert "reports" in data["modules"]

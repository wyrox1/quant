from __future__ import annotations

from fastapi.testclient import TestClient

from quant_system.api.app import create_app
from quant_system.api.routes import config as config_route


def test_api_strategy_config_returns_yaml() -> None:
    """Strategy config endpoint should return masked YAML content."""

    client = TestClient(create_app())

    response = client.get("/api/config/strategy")

    assert response.status_code == 200
    data = response.json()
    assert data["path"] == "configs/strategy.yaml"
    assert "alpha" in data["data"]
    assert "backtest" in data["data"]


def test_api_data_config_masks_token_like_keys() -> None:
    """Token-like config keys should be masked before API responses."""

    client = TestClient(create_app())

    response = client.get("/api/config/data")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["data_source"]["tushare"]["token_env"] == "***"


def test_api_config_missing_file_returns_404(monkeypatch, tmp_path) -> None:
    """Missing config files should return HTTP 404."""

    monkeypatch.setattr(config_route, "PROJECT_ROOT", tmp_path)
    client = TestClient(create_app())

    response = client.get("/api/config/strategy")

    assert response.status_code == 404
    assert "config file not found" in response.json()["detail"]

from __future__ import annotations

from fastapi.testclient import TestClient

from quant_system.api.app import create_app


def test_api_factors_returns_static_factor_metadata() -> None:
    """Factors endpoint should return read-only factor metadata."""

    client = TestClient(create_app())

    response = client.get("/api/factors")

    assert response.status_code == 200
    factors = response.json()
    names = {factor["name"] for factor in factors}
    assert "ma_20_position" in names
    assert "return_20" in names
    assert "atr_14" in names
    assert all("provider" in factor for factor in factors)

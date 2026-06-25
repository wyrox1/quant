"""Read-only configuration routes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from fastapi import APIRouter, HTTPException

from quant_system.api.schemas import ConfigResponse


router = APIRouter(prefix="/config", tags=["config"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
CONFIG_PATHS = {
    "strategy": Path("configs/strategy.yaml"),
    "data": Path("configs/data.yaml"),
}
SENSITIVE_KEY_PARTS = ("token", "secret", "password")


def _mask_sensitive(value: Any) -> Any:
    """Recursively mask sensitive config values before returning them."""

    if isinstance(value, dict):
        masked: dict[Any, Any] = {}
        for key, item in value.items():
            key_text = str(key).lower()
            if any(part in key_text for part in SENSITIVE_KEY_PARTS):
                masked[key] = "***"
            else:
                masked[key] = _mask_sensitive(item)
        return masked
    if isinstance(value, list):
        return [_mask_sensitive(item) for item in value]
    return value


def _load_config(relative_path: Path) -> ConfigResponse:
    """Load a project config file as a masked response."""

    path = PROJECT_ROOT / relative_path
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"config file not found: {relative_path}")

    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise HTTPException(status_code=500, detail=f"failed to parse config: {relative_path}") from exc

    if not isinstance(data, dict):
        raise HTTPException(status_code=500, detail=f"config root must be a mapping: {relative_path}")

    return ConfigResponse(path=str(relative_path), data=_mask_sensitive(data))


@router.get("/strategy", response_model=ConfigResponse)
def get_strategy_config() -> ConfigResponse:
    """Return masked strategy YAML config."""

    return _load_config(CONFIG_PATHS["strategy"])


@router.get("/data", response_model=ConfigResponse)
def get_data_config() -> ConfigResponse:
    """Return masked data YAML config."""

    return _load_config(CONFIG_PATHS["data"])

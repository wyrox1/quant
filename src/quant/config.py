from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class DataConfig:
    """Filesystem locations used by data modules."""

    root_dir: Path
    raw_dir: Path
    processed_dir: Path
    daily_bar_dir: Path
    index_bar_dir: Path
    universe_file: Path


@dataclass(frozen=True)
class DataSourceConfig:
    """Default market data provider settings."""

    default: str = "akshare"
    adjustment: str = "qfq"


@dataclass(frozen=True)
class MarketConfig:
    """Default market date range settings."""

    default_start_date: str = "2020-01-01"
    default_end_date: str | None = None


@dataclass(frozen=True)
class Settings:
    """Typed settings object returned by load_settings."""

    data: DataConfig
    data_source: DataSourceConfig
    market: MarketConfig


def _path(value: str | Path) -> Path:
    """Normalize config path values while allowing user-home shortcuts."""

    return Path(value).expanduser()


def load_settings(path: str | Path = "configs/default.yaml") -> Settings:
    """Load YAML config and convert nested dictionaries into typed dataclasses."""

    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as file:
        raw: dict[str, Any] = yaml.safe_load(file) or {}

    # Each section is optional so scripts can keep sensible defaults in tests.
    data = raw.get("data", {})
    data_source = raw.get("data_source", {})
    market = raw.get("market", {})

    return Settings(
        data=DataConfig(
            root_dir=_path(data.get("root_dir", "data")),
            raw_dir=_path(data.get("raw_dir", "data/raw")),
            processed_dir=_path(data.get("processed_dir", "data/processed")),
            daily_bar_dir=_path(data.get("daily_bar_dir", "data/processed/daily_bars")),
            index_bar_dir=_path(data.get("index_bar_dir", "data/processed/index_bars")),
            universe_file=_path(data.get("universe_file", "data/processed/stock_universe.csv")),
        ),
        data_source=DataSourceConfig(
            default=data_source.get("default", "akshare"),
            adjustment=data_source.get("adjustment", "qfq"),
        ),
        market=MarketConfig(
            default_start_date=market.get("default_start_date", "2020-01-01"),
            default_end_date=market.get("default_end_date"),
        ),
    )

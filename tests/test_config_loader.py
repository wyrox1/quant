from __future__ import annotations

import pytest

from quant_system.config import ConfigLoadError, load_strategy_config, load_yaml


def write_strategy_yaml(path, *, top_n: int = 2) -> None:
    """Write a minimal valid strategy config."""

    path.write_text(
        f"""
alpha:
  factors:
    - name: return_20
      provider: custom
      weight: 1.0
      direction: 1
  selection:
    top_n: {top_n}
portfolio:
  method: equal_weight
  max_positions: {top_n}
  max_weight_per_position: 0.5
  cash_buffer: 0.0
risk:
  max_weight_per_position: 0.5
  stop_loss_pct: 0.08
backtest:
  initial_cash: 100000
  commission_rate: 0.0
  slippage_rate: 0.0
  min_commission: 0.0
  execution_price: next_open
market_rules:
  market: china_a
  enforce_lot_size: false
  lot_size: 100
  skip_paused: true
  skip_limit_up_buy: true
  skip_limit_down_sell: true
reports:
  output_dir: {path.parent / "configured_report"}
  export_csv: true
  export_markdown: true
  export_html: false
""",
        encoding="utf-8",
    )


def test_load_yaml_reads_mapping(tmp_path) -> None:
    """Generic YAML loader should return mappings."""

    path = tmp_path / "config.yaml"
    path.write_text("hello: world\n", encoding="utf-8")

    assert load_yaml(path) == {"hello": "world"}


def test_load_yaml_missing_file_raises(tmp_path) -> None:
    """Missing YAML files should fail clearly."""

    with pytest.raises(ConfigLoadError, match="not found"):
        load_yaml(tmp_path / "missing.yaml")


def test_load_strategy_config_builds_complete_config(tmp_path) -> None:
    """Strategy loader should construct typed nested config models."""

    path = tmp_path / "strategy.yaml"
    write_strategy_yaml(path, top_n=2)

    config = load_strategy_config(path)

    assert config.alpha.factors[0].name == "return_20"
    assert config.alpha.top_n == 2
    assert config.backtest.initial_cash == 100000
    assert config.reports.export_html is False


def test_load_strategy_config_missing_required_section_raises(tmp_path) -> None:
    """Missing required sections should fail before running a demo."""

    path = tmp_path / "bad.yaml"
    path.write_text("alpha: {}\n", encoding="utf-8")

    with pytest.raises(ConfigLoadError, match="alpha.factors"):
        load_strategy_config(path)

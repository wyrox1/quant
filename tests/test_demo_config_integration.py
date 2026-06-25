from __future__ import annotations

import pandas as pd

from quant_system.config import load_strategy_config
from quant_system.data_engine import ParquetBarStore
from quant_system.demo import make_mock_daily_bars, run_e2e_demo, run_real_data_demo
from scripts.run_e2e_demo import parse_args as parse_e2e_args
from scripts.run_real_data_demo import parse_args as parse_real_args


def write_config(path, output_dir, *, top_n: int = 1) -> None:
    """Write a compact config for demo integration tests."""

    path.write_text(
        f"""
alpha:
  factors:
    - name: ma_20_position
      provider: custom
      weight: 0.5
      direction: 1
    - name: return_20
      provider: custom
      weight: 0.5
      direction: 1
  selection:
    top_n: {top_n}
portfolio:
  method: equal_weight
  max_positions: {top_n}
  max_weight_per_position: 0.5
  cash_buffer: 0.1
risk:
  max_weight_per_position: 0.5
  stop_loss_pct: 0.08
backtest:
  initial_cash: 123456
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
  output_dir: {output_dir}
  export_csv: true
  export_markdown: true
  export_html: false
""",
        encoding="utf-8",
    )


def test_run_e2e_demo_accepts_config_and_writes_configured_output(tmp_path) -> None:
    """Configured report output should be used when CLI does not override it."""

    config_path = tmp_path / "strategy.yaml"
    output_dir = tmp_path / "configured_demo"
    write_config(config_path, output_dir, top_n=1)
    config = load_strategy_config(config_path)

    result = run_e2e_demo(config=config)

    assert result.report_paths["markdown"].parent == output_dir
    assert result.report_paths["markdown"].exists()
    assert "html_report" not in result.report_paths


def test_config_top_n_changes_target_position_count(tmp_path) -> None:
    """Changing top_n in config should affect target position breadth."""

    config_path = tmp_path / "strategy.yaml"
    write_config(config_path, tmp_path / "configured_demo", top_n=1)
    config = load_strategy_config(config_path)

    result = run_e2e_demo(config=config, output_dir=tmp_path / "override")
    per_date_counts = result.target_positions.groupby("date")["symbol"].nunique()

    assert per_date_counts.max() <= 1


def test_run_real_data_demo_accepts_config_from_tmp_parquet(tmp_path) -> None:
    """Real-data demo should accept config and read only local parquet."""

    symbols = ["000001.SZ", "000002.SZ", "600000.SH"]
    bars = make_mock_daily_bars(symbols=symbols, start_date="2024-01-01", periods=120)
    store_dir = tmp_path / "bars"
    store = ParquetBarStore(store_dir)
    for symbol, group in bars.groupby("symbol"):
        group = group.copy()
        group["adj_factor"] = pd.NA
        group["paused"] = pd.NA
        group["limit_up"] = pd.NA
        group["limit_down"] = pd.NA
        store.save_daily_bars(symbol, group)

    config_path = tmp_path / "strategy.yaml"
    output_dir = tmp_path / "real_report"
    write_config(config_path, output_dir, top_n=1)
    config = load_strategy_config(config_path)

    result = run_real_data_demo(symbols=symbols, store_dir=store_dir, config=config)

    assert not result.equity_curve.empty
    assert result.report_paths["markdown"].parent == output_dir


def test_run_e2e_demo_cli_parser_accepts_config() -> None:
    """Mock demo CLI parser should expose --config."""

    args = parse_e2e_args(["--config", "configs/strategy.yaml"])

    assert args.config == "configs/strategy.yaml"


def test_run_real_data_demo_cli_parser_accepts_config() -> None:
    """Real-data demo CLI parser should expose --config."""

    args = parse_real_args(["--symbols", "000001.SZ", "--config", "configs/strategy.yaml"])

    assert args.config == "configs/strategy.yaml"

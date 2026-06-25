from __future__ import annotations

import pandas as pd
import pytest

from quant_system.data_engine import ParquetBarStore
from quant_system.demo.mock_data import make_mock_daily_bars
from quant_system.demo.real_data import (
    RealDataDemoError,
    load_real_daily_bars_from_store,
    run_real_data_demo,
)


def write_symbol_bars(store_dir, symbols: list[str], periods: int = 80) -> None:
    bars = make_mock_daily_bars(
        symbols=symbols,
        start_date="2024-01-01",
        periods=periods,
        seed=99,
    )
    store = ParquetBarStore(store_dir)
    for symbol, group in bars.groupby("symbol"):
        group = group.copy()
        group["adj_factor"] = pd.NA
        group["paused"] = pd.NA
        group["limit_up"] = pd.NA
        group["limit_down"] = pd.NA
        store.save_daily_bars(symbol, group)


def test_load_real_daily_bars_from_store_multiple_symbols(tmp_path) -> None:
    symbols = ["000001.SZ", "000002.SZ"]
    write_symbol_bars(tmp_path, symbols)

    bars = load_real_daily_bars_from_store(symbols=symbols, store_dir=tmp_path)

    assert set(bars["symbol"]) == set(symbols)
    assert bars.groupby("symbol").size().tolist() == [80, 80]
    assert list(bars.columns) == [
        "symbol",
        "date",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "amount",
        "source",
    ]


def test_load_real_daily_bars_missing_file_raises(tmp_path) -> None:
    with pytest.raises(RealDataDemoError, match="run scripts/fetch_real_bars.py first"):
        load_real_daily_bars_from_store(symbols=["000001.SZ"], store_dir=tmp_path)


def test_load_real_daily_bars_missing_columns_raises(tmp_path) -> None:
    path = tmp_path / "000001.SZ.parquet"
    pd.DataFrame({"symbol": ["000001.SZ"], "date": ["2024-01-01"]}).to_parquet(path, index=False)

    with pytest.raises(RealDataDemoError, match="missing required columns"):
        load_real_daily_bars_from_store(symbols=["000001.SZ"], store_dir=tmp_path)


def test_run_real_data_demo_from_test_parquet(tmp_path) -> None:
    symbols = ["000001.SZ", "000002.SZ", "600000.SH", "000004.SZ", "000005.SZ"]
    store_dir = tmp_path / "bars"
    output_dir = tmp_path / "report"
    write_symbol_bars(store_dir, symbols, periods=120)

    result = run_real_data_demo(
        symbols=symbols,
        store_dir=store_dir,
        output_dir=output_dir,
        initial_cash=1_000_000,
    )

    assert not result.factors.empty
    assert not result.alpha_signals.empty
    assert not result.equity_curve.empty
    assert {"total_return", "max_drawdown", "sharpe_ratio"}.issubset(result.metrics)
    assert result.report_paths["markdown"].exists()
    assert result.report_paths["equity_curve"].exists()
    assert result.report_paths["positions"].exists()
    assert result.report_paths["trades"].exists()
    assert "research and demonstration only" in result.report_paths["markdown"].read_text(
        encoding="utf-8"
    )

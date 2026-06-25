from __future__ import annotations

import pandas as pd

from quant_system.demo import make_mock_daily_bars, run_e2e_demo


def test_make_mock_daily_bars_standard_schema_and_ohlc() -> None:
    bars = make_mock_daily_bars(
        symbols=["AAA", "BBB"],
        start_date="2024-01-01",
        periods=10,
        seed=123,
    )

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
    assert set(bars["symbol"]) == {"AAA", "BBB"}
    assert bars.groupby("symbol").size().tolist() == [10, 10]
    assert (bars["high"] >= bars[["open", "close"]].max(axis=1)).all()
    assert (bars["low"] <= bars[["open", "close"]].min(axis=1)).all()
    assert (bars["volume"] > 0).all()
    assert (bars["amount"] > 0).all()
    assert bars["close"].nunique() > 1


def test_make_mock_daily_bars_is_reproducible() -> None:
    first = make_mock_daily_bars(symbols=["AAA"], start_date="2024-01-01", periods=5, seed=7)
    second = make_mock_daily_bars(symbols=["AAA"], start_date="2024-01-01", periods=5, seed=7)

    pd.testing.assert_frame_equal(first, second)


def test_run_e2e_demo_outputs_artifacts(tmp_path) -> None:
    result = run_e2e_demo(output_dir=tmp_path, initial_cash=1_000_000)

    assert not result.bars.empty
    assert not result.factors.empty
    assert not result.alpha_signals.empty
    assert not result.target_positions.empty
    assert not result.risk_adjusted_positions.empty
    assert not result.equity_curve.empty
    assert set(result.trades.columns) == {
        "date",
        "symbol",
        "side",
        "price",
        "shares",
        "notional",
        "fee",
        "slippage",
        "reason",
    }
    assert {"total_return", "max_drawdown", "sharpe_ratio"}.issubset(result.metrics)
    assert result.report_paths["markdown"].exists()
    assert result.report_paths["equity_curve"].exists()
    assert result.report_paths["positions"].exists()
    assert result.report_paths["trades"].exists()


def test_run_e2e_demo_is_reproducible(tmp_path) -> None:
    first = run_e2e_demo(output_dir=tmp_path / "first", initial_cash=1_000_000)
    second = run_e2e_demo(output_dir=tmp_path / "second", initial_cash=1_000_000)

    pd.testing.assert_frame_equal(first.equity_curve, second.equity_curve)
    pd.testing.assert_frame_equal(first.trades, second.trades)
    assert first.metrics == second.metrics

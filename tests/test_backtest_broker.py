from __future__ import annotations

import pytest

from quant_system.backtest_engine.broker import BacktestBroker


def test_broker_calculates_trade_costs() -> None:
    broker = BacktestBroker(commission_rate=0.001, slippage_rate=0.002, min_commission=5.0)

    costs = broker.calculate_trade_cost(price=10.0, shares=100.0, side="BUY")

    assert costs["notional"] == 1000.0
    assert costs["fee"] == 5.0
    assert costs["slippage"] == 2.0
    assert costs["total_cost"] == 7.0


def test_broker_includes_optional_sell_tax() -> None:
    broker = BacktestBroker(commission_rate=0.001, slippage_rate=0.0, tax_rate_sell=0.001)

    costs = broker.calculate_trade_cost(price=10.0, shares=100.0, side="SELL")

    assert costs["fee"] == pytest.approx(1.0)
    assert costs["tax"] == pytest.approx(1.0)
    assert costs["total_cost"] == pytest.approx(2.0)

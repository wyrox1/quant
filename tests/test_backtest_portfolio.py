from __future__ import annotations

import pytest

from quant_system.backtest_engine.portfolio import BacktestPortfolio, PortfolioError


def test_portfolio_buy_sell_and_total_value() -> None:
    portfolio = BacktestPortfolio(initial_cash=1000.0)

    portfolio.update_position("AAA", shares_delta=50.0, price=10.0, total_cost=1.0)
    assert portfolio.cash == pytest.approx(499.0)
    assert portfolio.positions["AAA"] == pytest.approx(50.0)
    assert portfolio.market_value({"AAA": 12.0}) == pytest.approx(600.0)
    assert portfolio.total_value({"AAA": 12.0}) == pytest.approx(1099.0)

    portfolio.update_position("AAA", shares_delta=-20.0, price=11.0, total_cost=1.0)
    assert portfolio.cash == pytest.approx(718.0)
    assert portfolio.positions["AAA"] == pytest.approx(30.0)


def test_portfolio_missing_price_raises() -> None:
    portfolio = BacktestPortfolio(initial_cash=1000.0)
    portfolio.update_position("AAA", shares_delta=10.0, price=10.0, total_cost=0.0)

    with pytest.raises(PortfolioError, match="missing price"):
        portfolio.total_value({})

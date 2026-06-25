"""Cash and share state for daily backtests."""

from __future__ import annotations


class PortfolioError(ValueError):
    """Raised when portfolio state cannot be updated safely."""


class BacktestPortfolio:
    """Minimal cash plus shares portfolio state."""

    def __init__(self, initial_cash: float) -> None:
        if initial_cash <= 0:
            raise PortfolioError("initial_cash must be positive")
        self.cash = float(initial_cash)
        self.positions: dict[str, float] = {}

    def market_value(self, prices: dict[str, float]) -> float:
        """Return current marked-to-market value of all positions."""

        value = 0.0
        for symbol, shares in self.positions.items():
            if abs(shares) <= 1e-12:
                continue
            if symbol not in prices:
                raise PortfolioError(f"missing price for symbol={symbol}")
            value += shares * float(prices[symbol])
        return value

    def total_value(self, prices: dict[str, float]) -> float:
        """Return cash plus marked-to-market position value."""

        return self.cash + self.market_value(prices)

    def update_position(
        self,
        symbol: str,
        shares_delta: float,
        price: float,
        total_cost: float,
    ) -> None:
        """Update cash and shares for one executed trade."""

        if price <= 0:
            raise PortfolioError("trade price must be positive")
        shares_delta = float(shares_delta)
        trade_value = shares_delta * float(price)
        self.cash -= trade_value
        self.cash -= float(total_cost)
        if self.cash < -1e-6:
            raise PortfolioError("cash cannot be materially negative after trade")

        new_shares = self.positions.get(symbol, 0.0) + shares_delta
        if abs(new_shares) <= 1e-8:
            self.positions.pop(symbol, None)
        else:
            self.positions[symbol] = new_shares

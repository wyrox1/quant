"""Lightweight broker cost model for daily backtests."""

from __future__ import annotations


class BrokerError(ValueError):
    """Raised when broker configuration or trade input is invalid."""


class BacktestBroker:
    """Calculate trade notional, commissions, slippage, and optional sell tax."""

    def __init__(
        self,
        commission_rate: float = 0.0003,
        slippage_rate: float = 0.0005,
        min_commission: float = 0.0,
        tax_rate_sell: float = 0.0,
    ) -> None:
        if commission_rate < 0 or slippage_rate < 0 or min_commission < 0 or tax_rate_sell < 0:
            raise BrokerError("broker cost parameters cannot be negative")
        self.commission_rate = commission_rate
        self.slippage_rate = slippage_rate
        self.min_commission = min_commission
        self.tax_rate_sell = tax_rate_sell

    def calculate_trade_cost(self, price: float, shares: float, side: str) -> dict[str, float]:
        """Return notional, fee, slippage, tax, and total cost for a trade."""

        side = side.upper()
        if side not in {"BUY", "SELL"}:
            raise BrokerError(f"invalid trade side: {side}")
        if price <= 0:
            raise BrokerError("trade price must be positive")

        notional = float(price) * abs(float(shares))
        fee = max(notional * self.commission_rate, self.min_commission) if notional > 0 else 0.0
        slippage = notional * self.slippage_rate
        tax = notional * self.tax_rate_sell if side == "SELL" else 0.0
        return {
            "notional": notional,
            "fee": fee,
            "slippage": slippage,
            "tax": tax,
            "total_cost": fee + slippage + tax,
        }

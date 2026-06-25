"""Daily next-open backtest engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from quant_system.backtest_engine.broker import BacktestBroker
from quant_system.backtest_engine.performance import calculate_performance_metrics
from quant_system.backtest_engine.portfolio import BacktestPortfolio, PortfolioError
from quant_system.backtest_engine.schema import (
    validate_equity_curve,
    validate_position_records,
    validate_trade_records,
)
from quant_system.market_rules.lot_size import round_shares_to_lot
from quant_system.portfolio_engine.schema import validate_target_positions


class BacktestEngineError(ValueError):
    """Raised when the backtest engine cannot process supplied data."""


@dataclass(frozen=True)
class BacktestResult:
    """Container for all first-stage daily backtest outputs."""

    equity_curve: pd.DataFrame
    positions: pd.DataFrame
    trades: pd.DataFrame
    metrics: dict[str, float]


class BacktestEngine:
    """Simulate target-position rebalancing at next trading day's open."""

    def __init__(
        self,
        initial_cash: float,
        broker: BacktestBroker,
        enforce_lot_size: bool = False,
        lot_size: int = 100,
        skip_paused: bool = True,
        skip_limit_up_buy: bool = True,
        skip_limit_down_sell: bool = True,
    ) -> None:
        if lot_size <= 0:
            raise BacktestEngineError("lot_size must be positive")
        self.initial_cash = initial_cash
        self.broker = broker
        self.enforce_lot_size = enforce_lot_size
        self.lot_size = lot_size
        self.skip_paused = skip_paused
        self.skip_limit_up_buy = skip_limit_up_buy
        self.skip_limit_down_sell = skip_limit_down_sell

    def run(
        self,
        bars: pd.DataFrame,
        target_positions: pd.DataFrame,
    ) -> BacktestResult:
        """Run a daily backtest from standardized bars and target positions."""

        clean_bars = self._prepare_bars(bars)
        clean_targets = self._prepare_targets(target_positions)
        trading_dates = list(clean_bars["date"].drop_duplicates().sort_values())
        execution_targets = self._map_targets_to_execution_dates(clean_targets, trading_dates)

        portfolio = BacktestPortfolio(self.initial_cash)
        equity_rows: list[dict[str, Any]] = []
        position_rows: list[dict[str, Any]] = []
        trade_rows: list[dict[str, Any]] = []
        previous_total_value: float | None = None

        for date in trading_dates:
            day_bars = clean_bars[clean_bars["date"] == date]
            open_prices = dict(zip(day_bars["symbol"], day_bars["open"], strict=True))
            close_prices = dict(zip(day_bars["symbol"], day_bars["close"], strict=True))

            targets_for_day = execution_targets.get(date, pd.DataFrame())
            if not targets_for_day.empty:
                self._execute_rebalance(
                    date=date,
                    portfolio=portfolio,
                    day_bars=day_bars,
                    open_prices=open_prices,
                    target_positions=targets_for_day,
                    trade_rows=trade_rows,
                )

            market_value = portfolio.market_value(close_prices)
            total_value = portfolio.cash + market_value
            daily_return = (
                0.0 if previous_total_value is None else total_value / previous_total_value - 1
            )
            previous_total_value = total_value

            equity_rows.append(
                {
                    "date": date,
                    "cash": portfolio.cash,
                    "market_value": market_value,
                    "total_value": total_value,
                    "daily_return": daily_return,
                }
            )
            position_rows.extend(self._record_positions(date, portfolio, close_prices, total_value))

        equity_curve = validate_equity_curve(pd.DataFrame(equity_rows))
        positions = validate_position_records(
            pd.DataFrame(
                position_rows,
                columns=["date", "symbol", "shares", "close", "market_value", "weight"],
            )
        )
        trades = validate_trade_records(
            pd.DataFrame(
                trade_rows,
                columns=[
                    "date",
                    "symbol",
                    "side",
                    "price",
                    "shares",
                    "notional",
                    "fee",
                    "slippage",
                    "reason",
                ],
            )
        )
        metrics = calculate_performance_metrics(equity_curve)
        return BacktestResult(
            equity_curve=equity_curve,
            positions=positions,
            trades=trades,
            metrics=metrics,
        )

    def _prepare_bars(self, bars: pd.DataFrame) -> pd.DataFrame:
        required = {"symbol", "date", "open", "close"}
        missing = sorted(required - set(bars.columns))
        if missing:
            raise BacktestEngineError(f"missing bar columns: {missing}")
        frame = bars.copy()
        frame["symbol"] = frame["symbol"].astype(str)
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
        frame["open"] = pd.to_numeric(frame["open"], errors="coerce").astype("float64")
        frame["close"] = pd.to_numeric(frame["close"], errors="coerce").astype("float64")
        for column in ["paused", "limit_up", "limit_down"]:
            if column in frame.columns and column != "paused":
                frame[column] = pd.to_numeric(frame[column], errors="coerce").astype("float64")
        frame = frame.dropna(subset=["date", "open", "close"])
        return frame.sort_values(["date", "symbol"]).reset_index(drop=True)

    def _prepare_targets(self, target_positions: pd.DataFrame) -> pd.DataFrame:
        if target_positions.empty:
            return pd.DataFrame(columns=["symbol", "date", "target_weight", "reason"])
        return validate_target_positions(target_positions)

    def _map_targets_to_execution_dates(
        self,
        target_positions: pd.DataFrame,
        trading_dates: list[pd.Timestamp],
    ) -> dict[pd.Timestamp, pd.DataFrame]:
        if target_positions.empty:
            return {}

        execution_targets: dict[pd.Timestamp, pd.DataFrame] = {}
        for target_date, group in target_positions.groupby("date", sort=True):
            execution_date = next((date for date in trading_dates if date > target_date), None)
            if execution_date is None:
                continue
            day_targets = group.copy()
            day_targets["execution_date"] = execution_date
            existing = execution_targets.get(execution_date)
            execution_targets[execution_date] = (
                day_targets
                if existing is None
                else pd.concat([existing, day_targets], ignore_index=True)
            )

        for execution_date, group in execution_targets.items():
            execution_targets[execution_date] = (
                group.sort_values(["date", "symbol"])
                .drop_duplicates(subset=["symbol"], keep="last")
                .reset_index(drop=True)
            )
        return execution_targets

    def _execute_rebalance(
        self,
        date: pd.Timestamp,
        portfolio: BacktestPortfolio,
        day_bars: pd.DataFrame,
        open_prices: dict[str, float],
        target_positions: pd.DataFrame,
        trade_rows: list[dict[str, Any]],
    ) -> None:
        target_weight = dict(
            zip(target_positions["symbol"], target_positions["target_weight"], strict=True)
        )
        target_reason = dict(zip(target_positions["symbol"], target_positions["reason"], strict=True))
        symbols = sorted(set(portfolio.positions) | set(target_weight))
        if not symbols:
            return

        try:
            total_value_at_open = portfolio.total_value(open_prices)
        except PortfolioError as exc:
            raise BacktestEngineError(str(exc)) from exc

        for symbol in symbols:
            if symbol not in open_prices:
                raise BacktestEngineError(f"missing open price for symbol={symbol} on {date.date()}")
            price = float(open_prices[symbol])
            current_shares = portfolio.positions.get(symbol, 0.0)
            current_value = current_shares * price
            desired_value = total_value_at_open * float(target_weight.get(symbol, 0.0))
            delta_value = desired_value - current_value
            shares_delta = delta_value / price
            if abs(shares_delta) <= 1e-10:
                continue

            side = "BUY" if shares_delta > 0 else "SELL"
            if self._should_skip_trade(symbol=symbol, side=side, price=price, day_bars=day_bars):
                continue

            if self.enforce_lot_size:
                shares_delta = round_shares_to_lot(
                    shares=shares_delta,
                    lot_size=self.lot_size,
                    side=side,
                )
                if abs(shares_delta) <= 1e-12:
                    continue

            if side == "BUY":
                shares_delta = self._cap_buy_shares_to_cash(portfolio.cash, price, shares_delta)
                if self.enforce_lot_size:
                    shares_delta = round_shares_to_lot(
                        shares=shares_delta,
                        lot_size=self.lot_size,
                        side=side,
                    )
                if shares_delta <= 1e-12:
                    continue

            costs = self.broker.calculate_trade_cost(price=price, shares=shares_delta, side=side)
            portfolio.update_position(
                symbol=symbol,
                shares_delta=shares_delta,
                price=price,
                total_cost=costs["total_cost"],
            )
            trade_rows.append(
                {
                    "date": date,
                    "symbol": symbol,
                    "side": side,
                    "price": price,
                    "shares": abs(shares_delta),
                    "notional": costs["notional"],
                    "fee": costs["fee"] + costs["tax"],
                    "slippage": costs["slippage"],
                    "reason": target_reason.get(symbol, "REBALANCE_TO_ZERO"),
                }
            )

    def _cap_buy_shares_to_cash(self, cash: float, price: float, shares_delta: float) -> float:
        """Scale a BUY down if costs would push cash materially negative."""

        costs = self.broker.calculate_trade_cost(price=price, shares=shares_delta, side="BUY")
        required_cash = shares_delta * price + costs["total_cost"]
        if required_cash <= cash + 1e-9:
            return shares_delta

        if cash <= self.broker.min_commission:
            return 0.0

        cost_rate = self.broker.commission_rate + self.broker.slippage_rate
        affordable_notional = max(cash - self.broker.min_commission, 0.0) / (1 + cost_rate)
        return max(affordable_notional / price, 0.0)

    def _should_skip_trade(
        self,
        symbol: str,
        side: str,
        price: float,
        day_bars: pd.DataFrame,
    ) -> bool:
        """Return whether optional market-rule filters block this trade."""

        row = day_bars[day_bars["symbol"] == symbol]
        if row.empty:
            return False

        record = row.iloc[0]
        if self.skip_paused and "paused" in record.index and self._is_paused(record["paused"]):
            return True

        if (
            side == "BUY"
            and self.skip_limit_up_buy
            and "limit_up" in record.index
            and pd.notna(record["limit_up"])
            and price >= float(record["limit_up"])
        ):
            return True

        return (
            side == "SELL"
            and self.skip_limit_down_sell
            and "limit_down" in record.index
            and pd.notna(record["limit_down"])
            and price <= float(record["limit_down"])
        )

    def _is_paused(self, value: object) -> bool:
        """Interpret bool-like paused values from normalized bars."""

        if pd.isna(value):
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, int | float):
            return value == 1
        return str(value).strip().lower() in {"1", "true", "yes", "y"}

    def _record_positions(
        self,
        date: pd.Timestamp,
        portfolio: BacktestPortfolio,
        close_prices: dict[str, float],
        total_value: float,
    ) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for symbol, shares in sorted(portfolio.positions.items()):
            if abs(shares) <= 1e-8:
                continue
            if symbol not in close_prices:
                raise BacktestEngineError(f"missing close price for symbol={symbol} on {date.date()}")
            close = float(close_prices[symbol])
            market_value = shares * close
            rows.append(
                {
                    "date": date,
                    "symbol": symbol,
                    "shares": shares,
                    "close": close,
                    "market_value": market_value,
                    "weight": market_value / total_value if total_value else 0.0,
                }
            )
        return rows

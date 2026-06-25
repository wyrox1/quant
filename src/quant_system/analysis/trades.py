"""Trade-record analysis helpers."""

from __future__ import annotations

import pandas as pd

from quant_system.backtest_engine.schema import validate_trade_records


def _empty_trade_summary() -> dict[str, float | int]:
    return {
        "trade_count": 0,
        "buy_count": 0,
        "sell_count": 0,
        "total_notional": 0.0,
        "total_fee": 0.0,
        "total_slippage": 0.0,
        "avg_trade_notional": 0.0,
    }


def calculate_trade_summary(trades: pd.DataFrame) -> dict[str, float | int]:
    """Calculate aggregate trade statistics."""

    if trades.empty:
        return _empty_trade_summary()
    frame = validate_trade_records(trades)
    if frame.empty:
        return _empty_trade_summary()

    trade_count = len(frame)
    total_notional = float(frame["notional"].sum())
    return {
        "trade_count": int(trade_count),
        "buy_count": int((frame["side"] == "BUY").sum()),
        "sell_count": int((frame["side"] == "SELL").sum()),
        "total_notional": total_notional,
        "total_fee": float(frame["fee"].sum()),
        "total_slippage": float(frame["slippage"].sum()),
        "avg_trade_notional": total_notional / trade_count if trade_count else 0.0,
    }


def summarize_trades_by_symbol(trades: pd.DataFrame) -> pd.DataFrame:
    """Aggregate trade statistics by symbol."""

    if trades.empty:
        return pd.DataFrame(
            columns=[
                "symbol",
                "trade_count",
                "buy_count",
                "sell_count",
                "total_notional",
                "total_fee",
                "total_slippage",
            ]
        )

    frame = validate_trade_records(trades)
    grouped = frame.groupby("symbol")
    summary = grouped.agg(
        trade_count=("symbol", "size"),
        total_notional=("notional", "sum"),
        total_fee=("fee", "sum"),
        total_slippage=("slippage", "sum"),
    ).reset_index()
    side_counts = frame.pivot_table(
        index="symbol",
        columns="side",
        values="notional",
        aggfunc="count",
        fill_value=0,
    )
    summary["buy_count"] = summary["symbol"].map(side_counts.get("BUY", pd.Series(dtype=float))).fillna(0)
    summary["sell_count"] = summary["symbol"].map(side_counts.get("SELL", pd.Series(dtype=float))).fillna(0)
    ordered = [
        "symbol",
        "trade_count",
        "buy_count",
        "sell_count",
        "total_notional",
        "total_fee",
        "total_slippage",
    ]
    return summary.loc[:, ordered].sort_values("symbol").reset_index(drop=True)

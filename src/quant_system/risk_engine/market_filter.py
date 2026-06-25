"""Market-regime filters for target positions."""

from __future__ import annotations

import pandas as pd

from quant_system.risk_engine.schema import validate_risk_frame


class MarketFilterError(ValueError):
    """Raised when market filter input or configuration is invalid."""


class MovingAverageMarketFilter:
    """Classify market regime using close versus moving average."""

    def __init__(self, window: int = 60) -> None:
        if window <= 0:
            raise MarketFilterError("window must be positive")
        self.window = window

    def evaluate(self, index_bars: pd.DataFrame) -> pd.DataFrame:
        """Return date-level market_allowed and market_regime state."""

        required = {"date", "close"}
        missing = sorted(required - set(index_bars.columns))
        if missing:
            raise MarketFilterError(f"missing index bar columns: {missing}")
        frame = index_bars.copy()
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce").dt.normalize()
        frame["close"] = pd.to_numeric(frame["close"], errors="coerce").astype("float64")
        frame = frame.sort_values("date")
        frame["ma"] = frame["close"].rolling(window=self.window, min_periods=self.window).mean()
        frame["market_allowed"] = frame["close"] >= frame["ma"]
        frame.loc[frame["ma"].isna(), "market_allowed"] = False
        frame["market_regime"] = frame["market_allowed"].map({True: "RISK_ON", False: "RISK_OFF"})
        return frame.loc[:, ["date", "market_allowed", "market_regime"]].reset_index(drop=True)


def apply_market_filter(
    target_positions: pd.DataFrame,
    market_state: pd.DataFrame,
    risk_off_weight: float = 0.0,
) -> pd.DataFrame:
    """Scale target weights down when market_state marks a date as RISK_OFF."""

    if not 0 <= risk_off_weight <= 1:
        raise MarketFilterError("risk_off_weight must be in [0, 1]")
    required_positions = {"symbol", "date", "target_weight"}
    required_state = {"date", "market_allowed"}
    missing_positions = sorted(required_positions - set(target_positions.columns))
    missing_state = sorted(required_state - set(market_state.columns))
    if missing_positions:
        raise MarketFilterError(f"missing target position columns: {missing_positions}")
    if missing_state:
        raise MarketFilterError(f"missing market state columns: {missing_state}")

    positions = target_positions.loc[:, ["symbol", "date", "target_weight"]].copy()
    state = market_state.loc[:, ["date", "market_allowed"]].copy()
    positions["date"] = pd.to_datetime(positions["date"], errors="coerce").dt.normalize()
    state["date"] = pd.to_datetime(state["date"], errors="coerce").dt.normalize()
    frame = positions.merge(state, on="date", how="left")
    frame["market_allowed"] = frame["market_allowed"].fillna(False).astype(bool)
    frame["adjusted_weight"] = frame["target_weight"]
    risk_off = ~frame["market_allowed"]
    frame.loc[risk_off, "adjusted_weight"] = frame.loc[risk_off, "target_weight"] * risk_off_weight
    frame["allowed"] = frame["market_allowed"]
    frame["reason"] = "OK"
    frame.loc[risk_off, "reason"] = "MARKET_RISK_OFF"
    return validate_risk_frame(frame)

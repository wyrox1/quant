"""Custom factor formulas for swing and mid-low frequency research."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pandas as pd

from quant_system.factor_engine.providers.base import FactorProviderError
from quant_system.factor_engine.schema import validate_factor_frame

REQUIRED_BAR_COLUMNS = ["symbol", "date", "close", "volume"]


def _rsi(close: pd.Series, window: int) -> pd.Series:
    """Compute RSI using rolling average gains and losses without future data."""

    diff = close.diff()
    gain = diff.clip(lower=0)
    loss = -diff.clip(upper=0)
    avg_gain = gain.rolling(window=window, min_periods=window).mean()
    avg_loss = loss.rolling(window=window, min_periods=window).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


@dataclass(frozen=True)
class CustomFactorProvider:
    """Built-in factor formulas that only depend on standardized daily bars."""

    name: str = "custom"

    @property
    def supported_factors(self) -> set[str]:
        """Return the factor names implemented by this provider."""

        return set(self._factor_functions())

    def compute(
        self,
        bars: pd.DataFrame,
        factors: list[str],
        params: dict[str, dict] | None = None,
    ) -> pd.DataFrame:
        """Compute custom factors by symbol and return long-form factor values."""

        self._validate_bars(bars)
        factor_functions = self._factor_functions()
        unknown = sorted(set(factors) - set(factor_functions))
        if unknown:
            raise FactorProviderError(f"custom provider does not support factors: {unknown}")

        params = params or {}
        frames: list[pd.DataFrame] = []
        sorted_bars = bars.copy()
        sorted_bars["date"] = pd.to_datetime(sorted_bars["date"]).dt.normalize()
        sorted_bars = sorted_bars.sort_values(["symbol", "date"]).reset_index(drop=True)

        for symbol, group in sorted_bars.groupby("symbol", sort=False):
            group = group.sort_values("date").copy()
            for factor in factors:
                values = factor_functions[factor](group, **params.get(factor, {}))
                frames.append(self._to_factor_frame(symbol, group["date"], factor, values))

        if not frames:
            return validate_factor_frame(pd.DataFrame(columns=["symbol", "date", "factor_name", "factor_value"]))
        return validate_factor_frame(pd.concat(frames, ignore_index=True))

    def _validate_bars(self, bars: pd.DataFrame) -> None:
        """Ensure required standardized bar columns are available."""

        missing = sorted(set(REQUIRED_BAR_COLUMNS) - set(bars.columns))
        if missing:
            raise FactorProviderError(f"missing required bar columns for custom factors: {missing}")

    def _factor_functions(self) -> dict[str, Callable[..., pd.Series]]:
        """Map factor names to formula functions."""

        return {
            "ma_20_position": self._ma_position,
            "return_20": self._return,
            "volatility_20": self._volatility,
            "volume_ratio_20": self._volume_ratio,
            "rsi_14": self._rsi,
        }

    def _ma_position(self, group: pd.DataFrame, window: int = 20) -> pd.Series:
        ma = group["close"].rolling(window=window, min_periods=window).mean()
        return group["close"] / ma - 1

    def _return(self, group: pd.DataFrame, window: int = 20) -> pd.Series:
        return group["close"] / group["close"].shift(window) - 1

    def _volatility(self, group: pd.DataFrame, window: int = 20) -> pd.Series:
        daily_return = group["close"].pct_change()
        return daily_return.rolling(window=window, min_periods=window).std()

    def _volume_ratio(self, group: pd.DataFrame, window: int = 20) -> pd.Series:
        volume_ma = group["volume"].rolling(window=window, min_periods=window).mean()
        return group["volume"] / volume_ma

    def _rsi(self, group: pd.DataFrame, window: int = 14) -> pd.Series:
        return _rsi(group["close"], window=window)

    def _to_factor_frame(
        self,
        symbol: str,
        dates: pd.Series,
        factor_name: str,
        values: pd.Series,
    ) -> pd.DataFrame:
        """Convert one factor series into the standard long-form schema."""

        return pd.DataFrame(
            {
                "symbol": str(symbol),
                "date": dates.to_numpy(),
                "factor_name": factor_name,
                "factor_value": values.to_numpy(),
            }
        )

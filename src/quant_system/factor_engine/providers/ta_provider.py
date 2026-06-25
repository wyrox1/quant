"""Adapter for factors from the third-party ta library."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from quant_system.factor_engine.providers.base import FactorProviderError
from quant_system.factor_engine.schema import validate_factor_frame


@dataclass(frozen=True)
class TAFactorProvider:
    """Compute selected factors through the ta technical-analysis package."""

    name: str = "ta"

    @property
    def supported_factors(self) -> set[str]:
        """Return factor names implemented by this provider."""

        return {"rsi_14", "atr_14"}

    def compute(
        self,
        bars: pd.DataFrame,
        factors: list[str],
        params: dict[str, dict] | None = None,
    ) -> pd.DataFrame:
        """Compute TA factors by symbol and return a standard factor frame."""

        unknown = sorted(set(factors) - self.supported_factors)
        if unknown:
            raise FactorProviderError(f"ta provider does not support factors: {unknown}")

        self._validate_bars(bars, factors)
        momentum, volatility = self._load_ta_modules()
        params = params or {}
        frames: list[pd.DataFrame] = []

        sorted_bars = bars.copy()
        sorted_bars["date"] = pd.to_datetime(sorted_bars["date"]).dt.normalize()
        sorted_bars = sorted_bars.sort_values(["symbol", "date"]).reset_index(drop=True)

        for symbol, group in sorted_bars.groupby("symbol", sort=False):
            group = group.sort_values("date").copy()
            for factor in factors:
                factor_params = params.get(factor, {})
                if factor == "rsi_14":
                    window = int(factor_params.get("window", 14))
                    values = momentum.RSIIndicator(close=group["close"], window=window).rsi()
                elif factor == "atr_14":
                    window = int(factor_params.get("window", 14))
                    values = volatility.AverageTrueRange(
                        high=group["high"],
                        low=group["low"],
                        close=group["close"],
                        window=window,
                    ).average_true_range()
                else:
                    raise FactorProviderError(f"unsupported ta factor: {factor}")

                frames.append(
                    pd.DataFrame(
                        {
                            "symbol": str(symbol),
                            "date": group["date"].to_numpy(),
                            "factor_name": factor,
                            "factor_value": values.to_numpy(),
                        }
                    )
                )

        if not frames:
            return validate_factor_frame(pd.DataFrame(columns=["symbol", "date", "factor_name", "factor_value"]))
        return validate_factor_frame(pd.concat(frames, ignore_index=True))

    def _load_ta_modules(self):
        """Load ta lazily so importing quant_system does not require it immediately."""

        try:
            from ta import momentum, volatility
        except ImportError as exc:
            raise FactorProviderError("TAFactorProvider requires the 'ta' package.") from exc
        return momentum, volatility

    def _validate_bars(self, bars: pd.DataFrame, factors: list[str]) -> None:
        """Ensure input bars contain the columns required by requested TA factors."""

        required = {"symbol", "date", "close"}
        if "atr_14" in factors:
            required.update({"high", "low"})
        missing = sorted(required - set(bars.columns))
        if missing:
            raise FactorProviderError(f"missing required bar columns for ta factors: {missing}")

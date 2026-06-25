"""Signal labels generated from selected alpha candidates."""

from __future__ import annotations

import pandas as pd

from quant_system.alpha_model.schema import validate_alpha_frame


class SignalGeneratorError(ValueError):
    """Raised when signal generation input is invalid."""


class SignalGenerator:
    """Convert selected candidates into BUY/HOLD signal labels."""

    def __init__(self, buy_selected: bool = True) -> None:
        self.buy_selected = buy_selected

    def generate(self, selected: pd.DataFrame) -> pd.DataFrame:
        """Generate BUY for selected rows and HOLD otherwise."""

        required = {"symbol", "date", "score", "rank", "selected"}
        missing = sorted(required - set(selected.columns))
        if missing:
            raise SignalGeneratorError(f"missing selected columns: {missing}")

        frame = selected.loc[:, ["symbol", "date", "score", "rank", "selected"]].copy()
        frame["signal"] = "HOLD"
        if self.buy_selected:
            frame.loc[frame["selected"].astype(bool), "signal"] = "BUY"
        return validate_alpha_frame(frame)

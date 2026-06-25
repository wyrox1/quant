from __future__ import annotations

import pandas as pd

from quant_system.alpha_model.signal import SignalGenerator


def test_signal_generator_outputs_buy_and_hold() -> None:
    selected = pd.DataFrame(
        {
            "symbol": ["AAA", "BBB"],
            "date": ["2024-01-01", "2024-01-01"],
            "score": [1.0, 0.5],
            "rank": [1, 2],
            "selected": [True, False],
        }
    )

    signals = SignalGenerator().generate(selected)

    assert signals["signal"].tolist() == ["BUY", "HOLD"]
    assert list(signals.columns) == ["symbol", "date", "score", "rank", "signal"]

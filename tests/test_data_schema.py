from __future__ import annotations

from quant_system.data_engine.schema import (
    DAILY_BAR_COLUMNS,
    OPTIONAL_DAILY_BAR_COLUMNS,
    REQUIRED_DAILY_BAR_COLUMNS,
)


def test_daily_bar_schema_contains_required_fields() -> None:
    """The standard schema is the contract consumed by future factors/backtests."""

    assert REQUIRED_DAILY_BAR_COLUMNS == [
        "symbol",
        "date",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "amount",
        "source",
    ]
    assert "adj_factor" in OPTIONAL_DAILY_BAR_COLUMNS
    assert DAILY_BAR_COLUMNS[: len(REQUIRED_DAILY_BAR_COLUMNS)] == REQUIRED_DAILY_BAR_COLUMNS

"""Standard schemas used by the data engine."""

from __future__ import annotations

REQUIRED_DAILY_BAR_COLUMNS = [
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

OPTIONAL_DAILY_BAR_COLUMNS = [
    "adj_factor",
    "paused",
    "limit_up",
    "limit_down",
]

DAILY_BAR_COLUMNS = REQUIRED_DAILY_BAR_COLUMNS + OPTIONAL_DAILY_BAR_COLUMNS

NUMERIC_DAILY_BAR_COLUMNS = [
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "adj_factor",
    "limit_up",
    "limit_down",
]

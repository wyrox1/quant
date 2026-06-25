from __future__ import annotations

from scripts.batch_download_daily_bars import parse_symbol_values, unique_symbols


def test_parse_symbol_values_accepts_spaces_and_commas() -> None:
    """Users can pass symbols as either separate args or comma-separated strings."""

    symbols = parse_symbol_values(["000001", "600000.SH, sz000002"])

    assert symbols == ["000001.SZ", "600000.SH", "000002.SZ"]


def test_unique_symbols_keeps_order() -> None:
    """Batch jobs should not process duplicate symbols twice."""

    symbols = unique_symbols(["000001.SZ", "600000.SH", "000001.SZ"])

    assert symbols == ["000001.SZ", "600000.SH"]

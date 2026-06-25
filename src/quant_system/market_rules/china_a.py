"""China A-share symbol classification helpers."""

from __future__ import annotations


def _split_symbol(symbol: str) -> tuple[str, str | None]:
    """Return normalized code and optional exchange suffix."""

    value = str(symbol).strip().upper()
    if "." in value:
        code, exchange = value.split(".", 1)
        return code.zfill(6), exchange
    if value.startswith(("SH", "SZ", "BJ")) and len(value) == 8:
        return value[2:], value[:2]
    return value.zfill(6), None


def infer_exchange(symbol: str) -> str:
    """Infer SH, SZ, BJ, or UNKNOWN from common A-share symbol patterns."""

    code, suffix = _split_symbol(symbol)
    if suffix in {"SH", "SZ", "BJ"}:
        return suffix
    if code.startswith(("000", "001", "002", "003", "300")):
        return "SZ"
    if code.startswith(("600", "601", "603", "605", "688")):
        return "SH"
    if code.startswith(("4", "8", "9")):
        return "BJ"
    return "UNKNOWN"


def is_star_market(symbol: str) -> bool:
    """Return whether the symbol looks like a STAR Market stock."""

    code, exchange = _split_symbol(symbol)
    return code.startswith("688") and (exchange in {None, "SH"})


def is_chinext(symbol: str) -> bool:
    """Return whether the symbol looks like a ChiNext stock."""

    code, exchange = _split_symbol(symbol)
    return code.startswith("300") and (exchange in {None, "SZ"})


def is_beijing_exchange(symbol: str) -> bool:
    """Return whether the symbol looks like a Beijing Stock Exchange stock."""

    code, exchange = _split_symbol(symbol)
    return exchange == "BJ" or (exchange is None and code.startswith(("4", "8", "9")))


def is_china_a_stock(symbol: str) -> bool:
    """Return whether the symbol matches the first-pass A-share universe rules."""

    code, _ = _split_symbol(symbol)
    return infer_exchange(symbol) != "UNKNOWN" and len(code) == 6 and code.isdigit()

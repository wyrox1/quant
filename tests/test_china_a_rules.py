from __future__ import annotations

from quant_system.market_rules.china_a import (
    infer_exchange,
    is_beijing_exchange,
    is_china_a_stock,
    is_chinext,
    is_star_market,
)


def test_infer_exchange_recognizes_sh_sz_bj() -> None:
    """Common A-share code patterns should infer their exchanges."""

    assert infer_exchange("000001.SZ") == "SZ"
    assert infer_exchange("600000.SH") == "SH"
    assert infer_exchange("830000.BJ") == "BJ"
    assert infer_exchange("000001") == "SZ"
    assert infer_exchange("600000") == "SH"


def test_market_segment_helpers() -> None:
    """STAR, ChiNext, and BJ helpers should classify first-pass symbols."""

    assert is_chinext("300750.SZ")
    assert is_star_market("688001.SH")
    assert is_beijing_exchange("830000.BJ")
    assert is_china_a_stock("000001.SZ")
    assert not is_china_a_stock("ABC")

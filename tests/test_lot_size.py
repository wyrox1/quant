from __future__ import annotations

import pytest

from quant_system.market_rules.lot_size import is_valid_lot_size, round_shares_to_lot


def test_round_shares_to_lot_buy_rounds_down() -> None:
    """BUY shares should round down to a board lot."""

    assert round_shares_to_lot(299.9, lot_size=100, side="BUY") == 200.0


def test_round_shares_to_lot_small_order_returns_zero() -> None:
    """Orders smaller than one lot should not trade when lot rules are enforced."""

    assert round_shares_to_lot(99.9, lot_size=100, side="BUY") == 0.0


def test_round_shares_to_lot_sell_preserves_negative_sign() -> None:
    """SELL deltas from the backtest engine are negative and stay negative."""

    assert round_shares_to_lot(-250.0, lot_size=100, side="SELL") == -200.0


def test_lot_size_validation() -> None:
    """Lot-size validation accepts zero and exact multiples."""

    assert is_valid_lot_size(0)
    assert is_valid_lot_size(200)
    assert not is_valid_lot_size(250)
    with pytest.raises(ValueError, match="lot_size"):
        round_shares_to_lot(100, lot_size=0)

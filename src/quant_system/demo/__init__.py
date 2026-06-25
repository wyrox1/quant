"""End-to-end demo utilities."""

from quant_system.demo.mock_data import make_mock_daily_bars
from quant_system.demo.pipeline import E2EDemoResult, run_e2e_demo
from quant_system.demo.real_data import load_real_daily_bars_from_store, run_real_data_demo

__all__ = [
    "E2EDemoResult",
    "load_real_daily_bars_from_store",
    "make_mock_daily_bars",
    "run_e2e_demo",
    "run_real_data_demo",
]

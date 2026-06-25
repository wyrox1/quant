"""Minimal command-line entry point for the current project stage."""

from __future__ import annotations

from quant_system import __version__


def main() -> None:
    """Print a small health-check message without touching external APIs."""

    print(f"quant-system {__version__}")
    print("Stage 15: configuration-driven experiments available")
    print("FastAPI backend skeleton available")
    print("")
    print("Config:")
    print("- load_strategy_config")
    print("- StrategyConfig")
    print("- config-driven mock demo")
    print("- config-driven real data demo")
    print("")
    print("Run:")
    print("python scripts/run_e2e_demo.py --config configs/strategy.yaml")
    print("python scripts/run_api.py")
    print("")
    print("API endpoints:")
    print("GET /api/status")
    print("GET /api/factors")
    print("GET /api/config/strategy")
    print("GET /api/config/data")
    print("POST /api/backtest/run-mock")
    print("POST /api/backtest/run-real")
    print("GET /api/backtest/latest")
    print("GET /api/reports/latest")
    print("GET /api/reports/file?path=...")
    print("POST /api/data-quality/check")
    print("")
    print("Other useful commands:")
    print("python scripts/check_data_quality.py --symbols 000001.SZ --output reports/data_quality/report.md")
    print(
        "python scripts/fetch_real_bars.py "
        "--source akshare --symbols 000001.SZ --start 20230101 --end 20251231"
    )


if __name__ == "__main__":
    main()

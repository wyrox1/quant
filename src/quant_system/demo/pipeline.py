"""End-to-end demo pipeline that stitches together existing modules."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from quant_system.alpha_model import (
    AlphaPipeline,
    FactorScorer,
    FactorWeight,
    SignalGenerator,
    StockSelector,
)
from quant_system.backtest_engine import BacktestBroker, BacktestEngine
from quant_system.config import (
    AlphaConfig,
    BacktestConfig,
    FactorConfig,
    MarketRulesConfig,
    PortfolioConfig,
    ReportsConfig,
    RiskConfig,
    StrategyConfig,
)
from quant_system.demo.mock_data import DEFAULT_DEMO_SYMBOLS, make_mock_daily_bars
from quant_system.factor_engine import FactorPipeline, create_default_registry
from quant_system.factor_engine.providers import CustomFactorProvider
from quant_system.portfolio_engine import EqualWeightSizer, PortfolioBuilder
from quant_system.reports import (
    ReportExporter,
    generate_html_report,
    generate_markdown_report,
    save_html_report,
    save_markdown_report,
)
from quant_system.risk_engine import MaxWeightRule


@dataclass(frozen=True)
class E2EDemoResult:
    """Container for all artifacts produced by the end-to-end demo."""

    bars: pd.DataFrame
    factors: pd.DataFrame
    alpha_signals: pd.DataFrame
    target_positions: pd.DataFrame
    risk_adjusted_positions: pd.DataFrame
    equity_curve: pd.DataFrame
    positions: pd.DataFrame
    trades: pd.DataFrame
    metrics: dict[str, float]
    report_paths: dict[str, Path]


def _risk_to_backtest_targets(risk_adjusted_positions: pd.DataFrame) -> pd.DataFrame:
    """Convert risk output into backtest target-position input."""

    if risk_adjusted_positions.empty:
        return pd.DataFrame(columns=["symbol", "date", "target_weight", "reason"])

    return (
        risk_adjusted_positions.assign(target_weight=risk_adjusted_positions["adjusted_weight"])
        .loc[:, ["symbol", "date", "target_weight", "reason"]]
        .reset_index(drop=True)
    )


def _default_demo_config() -> StrategyConfig:
    """Return the historical hard-coded demo parameters as a config object."""

    return StrategyConfig(
        alpha=AlphaConfig(
            factors=[
                FactorConfig("ma_20_position", 0.25, 1, "custom"),
                FactorConfig("return_20", 0.25, 1, "custom"),
                FactorConfig("volume_ratio_20", 0.20, 1, "custom"),
                FactorConfig("volatility_20", 0.15, -1, "custom"),
                FactorConfig("rsi_14", 0.15, 1, "custom"),
            ],
            top_n=3,
        ),
        portfolio=PortfolioConfig(
            method="equal_weight",
            max_positions=3,
            max_weight_per_position=0.30,
            cash_buffer=0.10,
        ),
        risk=RiskConfig(max_weight_per_position=0.30, stop_loss_pct=0.08),
        backtest=BacktestConfig(
            initial_cash=1_000_000,
            commission_rate=0.0003,
            slippage_rate=0.0005,
            min_commission=5.0,
        ),
        market_rules=MarketRulesConfig(enforce_lot_size=False),
        reports=ReportsConfig(output_dir="reports/backtest/demo"),
    )


def run_e2e_demo(
    output_dir: Path | str | None = None,
    initial_cash: float | None = None,
    export_html: bool | None = None,
    config: StrategyConfig | None = None,
) -> E2EDemoResult:
    """Run the full local demo without network access."""

    bars = make_mock_daily_bars(symbols=DEFAULT_DEMO_SYMBOLS, start_date="2024-01-01", periods=120)
    return run_pipeline_from_bars(
        bars=bars,
        output_dir=output_dir,
        initial_cash=initial_cash,
        report_title="E2E Demo Backtest Report",
        export_html=export_html,
        config=config,
    )


def run_pipeline_from_bars(
    bars: pd.DataFrame,
    output_dir: Path | str | None = None,
    initial_cash: float | None = None,
    report_title: str = "E2E Demo Backtest Report",
    report_note: str | None = None,
    export_html: bool | None = None,
    config: StrategyConfig | None = None,
) -> E2EDemoResult:
    """Run the shared strategy demo pipeline from standardized daily bars."""

    strategy_config = config or _default_demo_config()
    output_dir = Path(output_dir if output_dir is not None else strategy_config.reports.output_dir)
    initial_cash = (
        initial_cash if initial_cash is not None else strategy_config.backtest.initial_cash
    )
    export_html = strategy_config.reports.export_html if export_html is None else export_html

    factor_registry = create_default_registry()
    factor_pipeline = FactorPipeline(
        registry=factor_registry,
        providers={"custom": CustomFactorProvider()},
    )
    factor_names = [factor.name for factor in strategy_config.alpha.factors]
    factors = factor_pipeline.compute(bars, factor_names)

    alpha_pipeline = AlphaPipeline(
        scorer=FactorScorer(
            [
                FactorWeight(factor.name, factor.weight, factor.direction)
                for factor in strategy_config.alpha.factors
            ]
        ),
        selector=StockSelector(
            top_n=strategy_config.alpha.top_n,
            top_pct=strategy_config.alpha.top_pct,
        ),
        signal_generator=SignalGenerator(),
    )
    alpha_signals = alpha_pipeline.run(factors)

    portfolio_builder = PortfolioBuilder(
        EqualWeightSizer(
            max_positions=strategy_config.portfolio.max_positions,
            max_weight_per_position=strategy_config.portfolio.max_weight_per_position,
            cash_buffer=strategy_config.portfolio.cash_buffer,
        )
    )
    target_positions = portfolio_builder.build(alpha_signals)

    risk_adjusted_positions = MaxWeightRule(
        max_weight=strategy_config.risk.max_weight_per_position
    ).apply(target_positions)
    backtest_targets = _risk_to_backtest_targets(risk_adjusted_positions)

    engine = BacktestEngine(
        initial_cash=initial_cash,
        broker=BacktestBroker(
            commission_rate=strategy_config.backtest.commission_rate,
            slippage_rate=strategy_config.backtest.slippage_rate,
            min_commission=strategy_config.backtest.min_commission,
        ),
        enforce_lot_size=strategy_config.market_rules.enforce_lot_size,
        lot_size=strategy_config.market_rules.lot_size,
        skip_paused=strategy_config.market_rules.skip_paused,
        skip_limit_up_buy=strategy_config.market_rules.skip_limit_up_buy,
        skip_limit_down_sell=strategy_config.market_rules.skip_limit_down_sell,
    )
    backtest_result = engine.run(bars=bars, target_positions=backtest_targets)

    report_paths: dict[str, Path] = {}
    if strategy_config.reports.export_csv:
        exporter = ReportExporter(output_dir)
        report_paths.update(exporter.export_backtest_result(backtest_result))
    if strategy_config.reports.export_markdown:
        markdown = generate_markdown_report(
            equity_curve=backtest_result.equity_curve,
            positions=backtest_result.positions,
            trades=backtest_result.trades,
            metrics=backtest_result.metrics,
            title=report_title,
        )
        if report_note:
            markdown = f"{markdown}\n{report_note}\n"
        report_paths["markdown"] = save_markdown_report(markdown, output_dir / "report.md")
    if export_html:
        html = generate_html_report(
            equity_curve=backtest_result.equity_curve,
            positions=backtest_result.positions,
            trades=backtest_result.trades,
            metrics=backtest_result.metrics,
            title=report_title,
        )
        report_paths["html_report"] = save_html_report(html, output_dir / "report.html")

    return E2EDemoResult(
        bars=bars,
        factors=factors,
        alpha_signals=alpha_signals,
        target_positions=target_positions,
        risk_adjusted_positions=risk_adjusted_positions,
        equity_curve=backtest_result.equity_curve,
        positions=backtest_result.positions,
        trades=backtest_result.trades,
        metrics=backtest_result.metrics,
        report_paths=report_paths,
    )

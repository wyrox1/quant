# Quant System

A modular multi-factor quantitative research and backtesting system for swing and
medium-low frequency trading, with a FastAPI backend and a React research console.

This project is designed for local research, backtesting, and interview demonstration.
It is not a live trading system and does not place real orders.

## Contents

- [Highlights](#highlights)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [End-to-End Mock Demo](#end-to-end-mock-demo)
- [Real Data Demo](#real-data-demo)
- [Data Quality Check](#data-quality-check)
- [Strategy Configuration](#strategy-configuration)
- [FastAPI Endpoints](#fastapi-endpoints)
- [Frontend Console](#frontend-console)
- [Testing](#testing)
- [Roadmap](#roadmap)

## Highlights

- Multi-source data layer with AkShare and Tushare adapters behind a unified interface.
- Data engine for cleaning, schema normalization, local Parquet cache, and loading.
- Data quality gate before real-data backtests, with Markdown and CSV issue reports.
- Factor engine with registry, provider, and pipeline abstractions.
- Factor research tools for IC, Rank IC, quantile returns, coverage, and correlation.
- Alpha model for z-score normalization, factor weighting, ranking, and signal generation.
- Portfolio, risk, and daily backtest pipeline with fees, slippage, drawdown, and trades.
- Markdown, HTML, and CSV reports exposed through FastAPI and a React/Vite console.

## Architecture

```text
Data Source
  -> Data Engine
  -> Data Quality
  -> Factor Engine
  -> Factor Research
  -> Alpha Model
  -> Portfolio Engine
  -> Risk Engine
  -> Backtest Engine
  -> Analysis / Reports
  -> FastAPI
  -> React Console
```

Layer responsibilities:

- `data_source`: wraps external providers such as AkShare and Tushare.
- `data_engine`: normalizes fields, validates schemas, caches bars to Parquet, and loads data.
- `data_quality`: checks local market data before research or backtesting.
- `factor_engine`: computes registered factors from standardized bars.
- `factor_research`: evaluates single factors using forward returns, IC, Rank IC, quantiles, coverage, and correlation.
- `alpha_model`: combines factors into scores, rankings, and trading signals.
- `portfolio_engine`: converts signals into target positions and weights.
- `risk_engine`: applies stop-loss, market filters, and position-level risk rules.
- `backtest_engine`: simulates daily execution, costs, positions, trades, and performance.
- `analysis` and `reports`: generate metrics, Markdown reports, HTML reports, and CSV outputs.
- `api` and `frontend`: expose the local research workflow through FastAPI and React.

## Project Structure

```text
quant/
  configs/
    data.yaml
    default.yaml
    strategy.yaml
  data/
    raw/
    processed/
    features/
  frontend/
    src/
      api/
      components/
      pages/
      styles/
  reports/
    backtest/
    data_quality/
  scripts/
    fetch_real_bars.py
    run_e2e_demo.py
    run_real_data_demo.py
    run_api.py
    check_data_quality.py
  src/
    quant_system/
      alpha_model/
      analysis/
      api/
      backtest_engine/
      config/
      data_engine/
      data_quality/
      data_source/
      demo/
      factor_engine/
      factor_research/
      market_rules/
      portfolio_engine/
      reports/
      risk_engine/
  tests/
  pyproject.toml
  requirements.txt
```

Note: old exploratory code may exist under `src/quant/`. The maintained system lives under
`src/quant_system/`.

## Quick Start

### Backend

```bash
git clone <repo-url>
cd quant
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e . --no-deps --no-build-isolation
python scripts/run_api.py
```

If the environment already exists:

```bash
cd quant
source .venv/bin/activate
python scripts/run_api.py
```

The API runs at:

```text
http://127.0.0.1:8000
```

### Frontend

Recommended:

- Node.js 24 LTS
- npm 11+

```bash
cd quant/frontend
npm install
npm run dev
```

The console runs at:

```text
http://127.0.0.1:5173
```

The frontend uses `http://127.0.0.1:8000/api` by default. Override it with
`VITE_API_BASE_URL` if needed.

## End-to-End Mock Demo

The mock demo is deterministic, local, and does not access external networks or brokers.

```bash
cd quant
source .venv/bin/activate
python scripts/run_e2e_demo.py
```

Flow:

```text
mock bars -> factors -> alpha signals -> target positions -> risk adjustment
  -> backtest -> analysis -> reports
```

Outputs:

```text
reports/backtest/demo/report.md
reports/backtest/demo/report.html
reports/backtest/demo/equity_curve.csv
reports/backtest/demo/positions.csv
reports/backtest/demo/trades.csv
```

## Real Data Demo

The real-data demo only reads local Parquet bars. It does not automatically download data.

Download and cache AkShare data:

```bash
cd quant
source .venv/bin/activate
python scripts/fetch_real_bars.py \
  --source akshare \
  --symbols 000001.SZ 000002.SZ 600000.SH \
  --start 20230101 \
  --end 20251231
```

Or download and cache Tushare data:

```bash
export TUSHARE_TOKEN="your_token_here"
python scripts/fetch_real_bars.py \
  --source tushare \
  --symbols 000001.SZ 000002.SZ 600000.SH \
  --start 20230101 \
  --end 20251231
```

Run the real-data demo:

```bash
python scripts/run_real_data_demo.py --symbols 000001.SZ 000002.SZ 600000.SH
```

Outputs:

```text
reports/backtest/real_data_demo/report.md
reports/backtest/real_data_demo/report.html
reports/backtest/real_data_demo/equity_curve.csv
reports/backtest/real_data_demo/positions.csv
reports/backtest/real_data_demo/trades.csv
```

Notes:

- Automated tests do not depend on AkShare, Tushare, or external network access.
- Tushare tokens must be provided through environment variables or local `.env` files.
- Upstream provider availability can affect manual real-data downloads.

## Data Quality Check

Run local Parquet quality checks before real-data backtests:

```bash
python scripts/check_data_quality.py \
  --symbols 000001.SZ 000002.SZ \
  --store-dir data/processed/daily_bars \
  --output reports/data_quality/report.md
```

Outputs:

```text
reports/data_quality/report.md
reports/data_quality/issues.csv
```

Current checks include required fields, duplicate dates, OHLC consistency, volume and
amount anomalies, abnormal returns, large calendar gaps, limit-up/limit-down fields, and
paused fields.

## Strategy Configuration

Experiments can be driven by `configs/strategy.yaml`.

```bash
python scripts/run_e2e_demo.py --config configs/strategy.yaml

python scripts/run_real_data_demo.py \
  --symbols 000001.SZ 000002.SZ 600000.SH \
  --config configs/strategy.yaml
```

The strategy config controls factor selection, factor weights, top-N selection, portfolio
limits, backtest costs, A-share constraints, initial cash, and report output paths.

## FastAPI Endpoints

Start the backend:

```bash
python scripts/run_api.py
```

Main endpoints:

```text
GET  /api/status
GET  /api/factors
GET  /api/config/strategy
GET  /api/config/data
POST /api/backtest/run-mock
POST /api/backtest/run-real
GET  /api/backtest/latest
GET  /api/reports/latest
GET  /api/reports/file?path=...
POST /api/data-quality/check
```

Example mock backtest request:

```bash
curl -X POST http://127.0.0.1:8000/api/backtest/run-mock \
  -H "Content-Type: application/json" \
  -d '{"output_dir":"reports/backtest/api_mock","initial_cash":1000000}'
```

Example real-data backtest request:

```bash
curl -X POST http://127.0.0.1:8000/api/backtest/run-real \
  -H "Content-Type: application/json" \
  -d '{"symbols":["000001.SZ","000002.SZ"],"store_dir":"data/processed/daily_bars","output_dir":"reports/backtest/api_real","initial_cash":1000000}'
```

Example report file request:

```bash
curl "http://127.0.0.1:8000/api/reports/file?path=reports/backtest/api_mock/report.md"
```

Safety notes:

- `run-real` only reads cached local Parquet data.
- `reports/file` can only read files under `reports/`.
- Data quality API only checks local Parquet files.
- No API endpoint places real orders or connects to brokers.

## Frontend Console

The React/Vite frontend is a local research console for inspecting and running the system.

Pages:

- Dashboard: API status, latest backtest metrics, equity curve, drawdown curve, position count, and trade summary.
- Backtest: run mock backtests and local real-data backtests through FastAPI.
- Reports: view latest report paths, preview Markdown, preview CSV rows, and safely inspect HTML source.
- Data Quality: run local data checks and view quality reports.
- Factors: browse available factors and providers.
- Config: inspect strategy and data config as read-only JSON.

The console does not read local files directly. It only talks to FastAPI.

## Testing

Backend checks:

```bash
cd quant
source .venv/bin/activate
ruff check .
pytest
python -m quant_system.main
python -c "from quant_system.api.app import create_app; app = create_app(); print(app.title)"
```

Frontend build:

```bash
cd quant/frontend
npm run build
```

## What This Project Demonstrates

This project is intended to demonstrate practical engineering judgment for quant research
systems:

- Modular architecture with clear boundaries between data, factors, alpha, portfolio, risk, backtesting, reporting, API, and UI.
- Data abstraction so strategies do not depend directly on AkShare, Tushare, or local storage details.
- Reproducible research workflow using configs, local cache, deterministic mock demos, tests, and generated reports.
- Factor research methodology with IC, Rank IC, quantile returns, coverage, and correlation analysis.
- Backtest correctness awareness, including costs, slippage, position records, trades, and no intentional future-data access.
- Risk awareness with stop-loss, market filters, max positions, max single-name weight, and A-share market constraints.
- Full-stack integration through FastAPI and a React research console.

## Interview Summary

This project demonstrates the design and implementation of a modular quantitative research
system. It covers the workflow from data ingestion and quality checks to factor computation,
factor research, alpha scoring, portfolio construction, risk controls, daily backtesting,
reporting, and a local web console.

Resume bullets:

- Built a modular multi-factor quant research system with AkShare/Tushare data adapters,
  factor pipeline, alpha scoring, A-share trading constraints, daily backtesting, and a
  FastAPI/React dashboard.
- Implemented factor research tools including IC, Rank IC, quantile returns, coverage, and
  correlation analysis.
- Added data quality checks, Markdown/HTML/CSV reports, and a local web console for running
  backtests and reviewing results.

## Current Limitations

- Not a live trading system.
- No broker integration or real order placement.
- Backtest is daily-level and designed for swing or medium-low frequency research.
- No full exchange calendar integration yet.
- No production database, task queue, authentication, or deployment hardening.
- Real-data quality depends on upstream providers and local cached data.
- Frontend is a local research console, not a hosted production dashboard.

## Roadmap

- Strategy config editor in the frontend.
- Experiment tracking and run history.
- Paper trading layer with explicit broker abstraction.
- More factor providers and technical indicator adapters.
- Qlib or Alphalens-style adapter for broader research workflows.
- Stronger real-data validation with exchange calendars and corporate action checks.
- Authentication and deployment controls if the console is hosted beyond localhost.

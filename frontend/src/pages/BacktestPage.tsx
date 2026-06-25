import type { FormEvent } from "react";
import { useEffect, useMemo, useState } from "react";
import { getLatestBacktest, getLatestReports, runMockBacktest, runRealBacktest } from "../api/client";
import type {
  ApiError,
  BacktestRunResponse,
  LatestBacktestResponse,
  RunMockBacktestRequest,
  RunRealBacktestRequest
} from "../api/types";
import { Alert } from "../components/Alert";
import { EmptyState } from "../components/EmptyState";
import { FormField } from "../components/FormField";
import { LoadingButton } from "../components/LoadingButton";
import { MetricCard } from "../components/MetricCard";

type RunDisplay = BacktestRunResponse | null;

const metricLabels: Record<string, string> = {
  total_return: "Total Return",
  max_drawdown: "Max Drawdown",
  sharpe_ratio: "Sharpe Ratio",
  annualized_return: "Annualized Return",
  annualized_volatility: "Annualized Volatility"
};

function cleanOptional(value: string) {
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : undefined;
}

function parseSymbols(value: string) {
  return value
    .split(",")
    .map((symbol) => symbol.trim())
    .filter(Boolean);
}

function parseCash(value: string) {
  const cash = Number(value);
  return Number.isFinite(cash) && cash > 0 ? cash : undefined;
}

function formatMetric(key: string, value: number | undefined) {
  if (typeof value !== "number" || !Number.isFinite(value)) return "N/A";
  if (key.includes("return") || key.includes("drawdown") || key.includes("volatility")) {
    return `${(value * 100).toFixed(2)}%`;
  }
  return value.toFixed(2);
}

function latestToRun(latest: LatestBacktestResponse | null): RunDisplay {
  if (!latest?.has_run || !latest.run_id || !latest.run_type) return null;
  return {
    run_id: latest.run_id,
    run_type: latest.run_type,
    output_dir: latest.output_dir ?? "",
    metrics: latest.metrics,
    report_paths: latest.report_paths
  };
}

function ResultPanel({ result }: { result: RunDisplay }) {
  const visibleMetrics = useMemo(
    () =>
      Object.keys(metricLabels)
        .filter((key) => key in (result?.metrics ?? {}))
        .map((key) => ({
          key,
          label: metricLabels[key],
          value: formatMetric(key, result?.metrics[key])
        })),
    [result]
  );

  if (!result) {
    return (
      <EmptyState
        title="No run result yet"
        message="Run a mock or real backtest to see metrics and report paths here."
      />
    );
  }

  return (
    <section className="panel result-panel">
      <div className="result-header">
        <div>
          <h2>Latest Run Result</h2>
          <p>
            {result.run_type} / <span className="mono">{result.run_id}</span>
          </p>
        </div>
        <span className="run-type">{result.run_type}</span>
      </div>

      <div className="result-meta">
        <span>Output</span>
        <strong>{result.output_dir || "N/A"}</strong>
      </div>

      {visibleMetrics.length > 0 ? (
        <div className="metric-grid compact">
          {visibleMetrics.map((metric) => (
            <MetricCard key={metric.key} label={metric.label} value={metric.value} />
          ))}
        </div>
      ) : (
        <EmptyState title="No metrics returned" message="The API response did not include metrics." />
      )}

      <div className="path-list">
        {Object.entries(result.report_paths).map(([key, path]) => (
          <div className="path-row" key={key}>
            <div>
              <strong>{key}</strong>
              <span>{path}</span>
            </div>
            <button type="button" disabled title="Open the Reports page from the sidebar">
              View in Reports page
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}

export function BacktestPage() {
  const [mockOutputDir, setMockOutputDir] = useState("reports/backtest/frontend_mock");
  const [mockInitialCash, setMockInitialCash] = useState("1000000");
  const [mockConfigPath, setMockConfigPath] = useState("");

  const [realSymbols, setRealSymbols] = useState("000001.SZ,000002.SZ");
  const [realStoreDir, setRealStoreDir] = useState("data/processed/daily_bars");
  const [realOutputDir, setRealOutputDir] = useState("reports/backtest/frontend_real");
  const [realInitialCash, setRealInitialCash] = useState("1000000");
  const [realConfigPath, setRealConfigPath] = useState("");

  const [latest, setLatest] = useState<LatestBacktestResponse | null>(null);
  const [lastRun, setLastRun] = useState<BacktestRunResponse | null>(null);
  const [loadingLatest, setLoadingLatest] = useState(true);
  const [mockLoading, setMockLoading] = useState(false);
  const [realLoading, setRealLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  function refreshLatest() {
    return Promise.all([getLatestBacktest(), getLatestReports()]).then(([latestResult]) => {
      setLatest(latestResult);
    });
  }

  useEffect(() => {
    refreshLatest()
      .catch((err: ApiError) => setError(`${err.status ?? "Error"}: ${err.message}`))
      .finally(() => setLoadingLatest(false));
  }, []);

  async function submitMock(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMockLoading(true);
    setError(null);
    setMessage(null);

    const payload: RunMockBacktestRequest = {
      output_dir: cleanOptional(mockOutputDir),
      initial_cash: parseCash(mockInitialCash),
      config_path: cleanOptional(mockConfigPath)
    };

    try {
      const result = await runMockBacktest(payload);
      setLastRun(result);
      await refreshLatest();
      setMessage(`Mock backtest completed: ${result.run_id}`);
    } catch (err) {
      const apiError = err as ApiError;
      setError(`${apiError.status ?? "Error"}: ${apiError.message}`);
    } finally {
      setMockLoading(false);
    }
  }

  async function submitReal(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const symbols = parseSymbols(realSymbols);
    if (symbols.length === 0) {
      setError("Symbols are required for a real data backtest.");
      return;
    }

    setRealLoading(true);
    setError(null);
    setMessage(null);

    const payload: RunRealBacktestRequest = {
      symbols,
      store_dir: cleanOptional(realStoreDir),
      output_dir: cleanOptional(realOutputDir),
      initial_cash: parseCash(realInitialCash),
      config_path: cleanOptional(realConfigPath)
    };

    try {
      const result = await runRealBacktest(payload);
      setLastRun(result);
      await refreshLatest();
      setMessage(`Real data backtest completed: ${result.run_id}`);
    } catch (err) {
      const apiError = err as ApiError;
      setError(`${apiError.status ?? "Error"}: ${apiError.message}`);
    } finally {
      setRealLoading(false);
    }
  }

  const displayResult = lastRun ?? latestToRun(latest);

  return (
    <div className="page-stack">
      <header className="page-header">
        <div>
          <h1>Backtest</h1>
          <p>Run mock or local real-data backtests through the FastAPI backend.</p>
        </div>
      </header>

      {message ? <Alert tone="success">{message}</Alert> : null}
      {error ? <Alert tone="error">{error}</Alert> : null}

      <div className="form-grid">
        <section className="panel">
          <div className="form-card-header">
            <div className="action-icon" aria-hidden="true">
              M
            </div>
            <div>
              <h2>Mock Backtest</h2>
              <p>Use generated mock market data to run the full research pipeline.</p>
            </div>
          </div>
          <form className="form-stack" onSubmit={submitMock}>
            <FormField label="output_dir">
              <input value={mockOutputDir} onChange={(event) => setMockOutputDir(event.target.value)} />
            </FormField>
            <FormField label="initial_cash">
              <input
                inputMode="decimal"
                value={mockInitialCash}
                onChange={(event) => setMockInitialCash(event.target.value)}
              />
            </FormField>
            <FormField label="config_path" hint="Optional. Leave blank to use backend defaults.">
              <input value={mockConfigPath} onChange={(event) => setMockConfigPath(event.target.value)} />
            </FormField>
            <LoadingButton loading={mockLoading} disabled={realLoading} type="submit">
              Run Mock Backtest
            </LoadingButton>
          </form>
        </section>

        <section className="panel">
          <div className="form-card-header">
            <div className="action-icon" aria-hidden="true">
              R
            </div>
            <div>
              <h2>Real Data Backtest</h2>
              <p>Read local Parquet bars only. No network download or live trading.</p>
            </div>
          </div>
          <form className="form-stack" onSubmit={submitReal}>
            <FormField label="symbols" hint="Comma-separated, for example 000001.SZ,000002.SZ">
              <input value={realSymbols} onChange={(event) => setRealSymbols(event.target.value)} />
            </FormField>
            <FormField label="store_dir">
              <input value={realStoreDir} onChange={(event) => setRealStoreDir(event.target.value)} />
            </FormField>
            <FormField label="output_dir">
              <input value={realOutputDir} onChange={(event) => setRealOutputDir(event.target.value)} />
            </FormField>
            <FormField label="initial_cash">
              <input
                inputMode="decimal"
                value={realInitialCash}
                onChange={(event) => setRealInitialCash(event.target.value)}
              />
            </FormField>
            <FormField label="config_path" hint="Optional. Leave blank to use backend defaults.">
              <input value={realConfigPath} onChange={(event) => setRealConfigPath(event.target.value)} />
            </FormField>
            <LoadingButton loading={realLoading} disabled={mockLoading} type="submit">
              Run Real Data Backtest
            </LoadingButton>
          </form>
        </section>
      </div>

      {loadingLatest ? <div className="page-state">Loading latest run...</div> : <ResultPanel result={displayResult} />}
    </div>
  );
}

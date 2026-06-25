import { useEffect, useMemo, useState } from "react";
import { getLatestBacktest, getLatestReports, getReportFile, getStatus } from "../api/client";
import type { ApiError, LatestBacktestResponse, ReportPathsResponse, StatusResponse } from "../api/types";
import { EmptyState } from "../components/EmptyState";
import { MetricCard } from "../components/MetricCard";
import { SimpleBarChart } from "../components/SimpleBarChart";
import { SimpleLineChart } from "../components/SimpleLineChart";
import { StatusBadge } from "../components/StatusBadge";
import { parseCsv } from "../utils/csv";

type DashboardFiles = {
  equityCurve?: string;
  positions?: string;
  trades?: string;
};

type FileErrors = Partial<Record<keyof DashboardFiles, string>>;

const DEFAULT_REPORT_PATHS = {
  markdown: "reports/backtest/demo/report.md",
  html_report: "reports/backtest/demo/report.html",
  equity_curve: "reports/backtest/demo/equity_curve.csv",
  positions: "reports/backtest/demo/positions.csv",
  trades: "reports/backtest/demo/trades.csv"
};

function formatApiError(err: unknown) {
  const apiError = err as ApiError;
  return `${apiError.status ?? "Error"}: ${apiError.message}`;
}

function formatPercent(value: number | undefined) {
  if (typeof value !== "number" || !Number.isFinite(value)) return "N/A";
  return `${(value * 100).toFixed(2)}%`;
}

function formatNumber(value: number | undefined) {
  if (typeof value !== "number" || !Number.isFinite(value)) return "N/A";
  return value.toFixed(2);
}

function metricTone(value: number | undefined, invert = false) {
  if (typeof value !== "number" || !Number.isFinite(value) || value === 0) return "neutral";
  const positive = invert ? value < 0 : value > 0;
  return positive ? "positive" : "negative";
}

function toNumber(value: string | undefined) {
  const numberValue = Number(value);
  return Number.isFinite(numberValue) ? numberValue : undefined;
}

function buildEquityData(content?: string) {
  if (!content) return [];
  return parseCsv(content)
    .map((row) => ({ x: row.date, y: toNumber(row.total_value) }))
    .filter((point): point is { x: string; y: number } => Boolean(point.x) && point.y !== undefined);
}

function buildDrawdownData(equityData: Array<{ x: string; y: number }>) {
  let runningMax = Number.NEGATIVE_INFINITY;
  return equityData.map((point) => {
    runningMax = Math.max(runningMax, point.y);
    return {
      x: point.x,
      y: runningMax > 0 ? point.y / runningMax - 1 : 0
    };
  });
}

function buildPositionCounts(content?: string) {
  if (!content) return [];
  const byDate = new Map<string, Set<string>>();
  parseCsv(content).forEach((row) => {
    if (!row.date || !row.symbol) return;
    const symbols = byDate.get(row.date) ?? new Set<string>();
    symbols.add(row.symbol);
    byDate.set(row.date, symbols);
  });
  return Array.from(byDate.entries())
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([date, symbols]) => ({ x: date, y: symbols.size }));
}

function buildTradeSummary(content?: string) {
  const rows = content ? parseCsv(content) : [];
  return rows.reduce(
    (summary, row) => {
      const side = row.side?.toUpperCase();
      if (side === "BUY") summary.buy += 1;
      if (side === "SELL") summary.sell += 1;
      summary.total += 1;
      return summary;
    },
    { total: 0, buy: 0, sell: 0 }
  );
}

function hasReportData(reports: ReportPathsResponse) {
  return reports.has_run && Object.keys(reports.report_paths ?? {}).length > 0;
}

function getDashboardReportPaths(reports: ReportPathsResponse) {
  return hasReportData(reports) ? reports.report_paths : DEFAULT_REPORT_PATHS;
}

function latestRunLabel(latest: LatestBacktestResponse | null, reports: ReportPathsResponse | null) {
  if (latest?.has_run) return latest.run_type ?? "run";
  if (hasReportData(reports ?? { has_run: false, report_paths: {} })) return "report";
  return "Demo fallback";
}

export function DashboardPage() {
  const [status, setStatus] = useState<StatusResponse | null>(null);
  const [latest, setLatest] = useState<LatestBacktestResponse | null>(null);
  const [reports, setReports] = useState<ReportPathsResponse | null>(null);
  const [files, setFiles] = useState<DashboardFiles>({});
  const [fileErrors, setFileErrors] = useState<FileErrors>({});
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  function loadDashboard() {
    setLoading(true);
    setError(null);
    setFileErrors({});

    Promise.all([getStatus(), getLatestBacktest(), getLatestReports()])
      .then(async ([statusResult, latestResult, reportsResult]) => {
        setStatus(statusResult);
        setLatest(latestResult);
        setReports(reportsResult);

        const paths = getDashboardReportPaths(reportsResult);
        const tasks: Array<[keyof DashboardFiles, string | undefined]> = [
          ["equityCurve", paths.equity_curve],
          ["positions", paths.positions],
          ["trades", paths.trades]
        ];
        const nextFiles: DashboardFiles = {};
        const nextErrors: FileErrors = {};

        await Promise.all(
          tasks.map(async ([key, path]) => {
            if (!path) return;
            try {
              const file = await getReportFile(path);
              nextFiles[key] = file.content;
            } catch (err) {
              nextErrors[key] = formatApiError(err);
            }
          })
        );

        setFiles(nextFiles);
        setFileErrors(nextErrors);
      })
      .catch((err) => setError(formatApiError(err)))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const equityData = useMemo(() => buildEquityData(files.equityCurve), [files.equityCurve]);
  const drawdownData = useMemo(() => buildDrawdownData(equityData), [equityData]);
  const positionCounts = useMemo(() => buildPositionCounts(files.positions), [files.positions]);
  const tradeSummary = useMemo(() => buildTradeSummary(files.trades), [files.trades]);

  if (loading) {
    return <div className="page-state">Loading dashboard...</div>;
  }

  if (error) {
    return <div className="error-box">{error}</div>;
  }

  return (
    <div className="page-stack">
      <header className="page-header">
        <div>
          <h1>Dashboard</h1>
          <p>API health, latest backtest metrics, and report previews.</p>
        </div>
        <div className="header-actions">
          {status ? <StatusBadge status={status.status} /> : null}
          <button className="secondary-button" type="button" onClick={loadDashboard}>
            Refresh
          </button>
        </div>
      </header>

      <div className="dashboard-grid">
        <MetricCard label="API Version" value={status?.version ?? "N/A"} />
        <MetricCard label="Enabled Modules" value={status?.modules.length ?? 0} />
        <MetricCard
          label="Latest Run Type"
          value={latestRunLabel(latest, reports)}
        />
        <MetricCard label="Latest Run ID" value={latest?.has_run ? latest.run_id ?? "N/A" : "N/A"} />
      </div>

      {latest?.has_run || equityData.length > 0 ? (
        <>
          <div className="dashboard-grid">
            <MetricCard
              label="Total Return"
              value={formatPercent(latest?.metrics.total_return)}
              tone={metricTone(latest?.metrics.total_return)}
            />
            <MetricCard
              label="Max Drawdown"
              value={formatPercent(latest?.metrics.max_drawdown)}
              tone={metricTone(latest?.metrics.max_drawdown, true)}
            />
            <MetricCard label="Sharpe Ratio" value={formatNumber(latest?.metrics.sharpe_ratio)} />
            <MetricCard
              label="Annualized Return"
              value={formatPercent(latest?.metrics.annualized_return)}
              tone={metricTone(latest?.metrics.annualized_return)}
            />
            <MetricCard
              label="Annualized Volatility"
              value={formatPercent(latest?.metrics.annualized_volatility)}
            />
          </div>

          <div className="dashboard-grid">
            <MetricCard label="Trade Count" value={tradeSummary.total} />
            <MetricCard label="Buy Count" value={tradeSummary.buy} />
            <MetricCard label="Sell Count" value={tradeSummary.sell} />
          </div>

          <div className="dashboard-chart-grid">
            <SimpleLineChart data={equityData} title="Equity Curve" valueFormatter={(value) => value.toFixed(2)} />
            <SimpleLineChart data={drawdownData} title="Drawdown Curve" valueFormatter={formatPercent} />
            <SimpleBarChart data={positionCounts} title="Position Count" />
          </div>

          {Object.keys(fileErrors).length > 0 ? (
            <section className="panel">
              <h2>Report File Notes</h2>
              <div className="tag-list">
                {Object.entries(fileErrors).map(([key, message]) => (
                  <span key={key}>
                    {key}: {message}
                  </span>
                ))}
              </div>
            </section>
          ) : null}

          <section className="panel">
            <h2>Report Entry</h2>
            {reports ? (
              <div className="path-list">
                {Object.entries(getDashboardReportPaths(reports)).map(([key, path]) => (
                  <div className="path-row" key={key}>
                    <div>
                      <strong>{key}</strong>
                      <span>{path}</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <EmptyState title="No report paths" message="Run a backtest to generate report files." />
            )}
          </section>
        </>
      ) : (
        <EmptyState
          title="No backtest result yet"
          message="Run a mock or real backtest from the Backtest page before charts appear here."
        />
      )}

      <section className="panel">
        <h2>Data Quality</h2>
        <p className="panel-note">Run checks before real-data backtests to catch missing bars, gaps, and abnormal returns.</p>
      </section>
    </div>
  );
}

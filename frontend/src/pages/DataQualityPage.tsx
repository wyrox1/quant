import type { FormEvent } from "react";
import { useState } from "react";
import { getReportFile, runDataQualityCheck } from "../api/client";
import type { ApiError, DataQualityRequest, DataQualityResponse, ReportFileResponse } from "../api/types";
import { Alert } from "../components/Alert";
import { EmptyState } from "../components/EmptyState";
import { FormField } from "../components/FormField";
import { LoadingButton } from "../components/LoadingButton";
import { MetricCard } from "../components/MetricCard";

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

function parsePositiveNumber(value: string) {
  const numberValue = Number(value);
  return Number.isFinite(numberValue) && numberValue > 0 ? numberValue : undefined;
}

function formatApiError(err: unknown) {
  const apiError = err as ApiError;
  return `${apiError.status ?? "Error"}: ${apiError.message}`;
}

export function DataQualityPage() {
  const [symbols, setSymbols] = useState("000001.SZ");
  const [storeDir, setStoreDir] = useState("data/processed/daily_bars");
  const [output, setOutput] = useState("reports/data_quality/report.md");
  const [maxAbsReturn, setMaxAbsReturn] = useState("0.25");
  const [maxCalendarGapDays, setMaxCalendarGapDays] = useState("10");

  const [result, setResult] = useState<DataQualityResponse | null>(null);
  const [file, setFile] = useState<ReportFileResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [fileLoading, setFileLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function submitCheck(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsedSymbols = parseSymbols(symbols);
    if (parsedSymbols.length === 0) {
      setError("Symbols are required for data quality checks.");
      return;
    }

    const payload: DataQualityRequest = {
      symbols: parsedSymbols,
      store_dir: cleanOptional(storeDir),
      output: cleanOptional(output),
      max_abs_return: parsePositiveNumber(maxAbsReturn),
      max_calendar_gap_days: parsePositiveNumber(maxCalendarGapDays)
    };

    setLoading(true);
    setError(null);
    setMessage(null);
    setFile(null);

    try {
      const response = await runDataQualityCheck(payload);
      setResult(response);
      setMessage("Data quality check completed.");
    } catch (err) {
      setError(formatApiError(err));
    } finally {
      setLoading(false);
    }
  }

  async function openFile(path: string) {
    setFileLoading(true);
    setError(null);

    try {
      const response = await getReportFile(path);
      setFile(response);
    } catch (err) {
      setError(formatApiError(err));
    } finally {
      setFileLoading(false);
    }
  }

  return (
    <div className="page-stack">
      <header className="page-header">
        <div>
          <h1>Data Quality</h1>
          <p>Check local Parquet daily bars before running real-data backtests.</p>
        </div>
      </header>

      {message ? <Alert tone="success">{message}</Alert> : null}
      {error ? <Alert tone="error">{error}</Alert> : null}

      <section className="panel">
        <div className="form-card-header">
          <div className="action-icon" aria-hidden="true">
            Q
          </div>
          <div>
            <h2>Data Quality Check</h2>
            <p>Reads cached local bars only. No market data download is triggered.</p>
          </div>
        </div>

        <form className="form-stack" onSubmit={submitCheck}>
          <FormField label="symbols" hint="Comma-separated, for example 000001.SZ,000002.SZ">
            <input value={symbols} onChange={(event) => setSymbols(event.target.value)} />
          </FormField>
          <FormField label="store_dir">
            <input value={storeDir} onChange={(event) => setStoreDir(event.target.value)} />
          </FormField>
          <FormField label="output">
            <input value={output} onChange={(event) => setOutput(event.target.value)} />
          </FormField>
          <div className="form-grid narrow">
            <FormField label="max_abs_return">
              <input
                type="number"
                min="0"
                step="0.01"
                value={maxAbsReturn}
                onChange={(event) => setMaxAbsReturn(event.target.value)}
              />
            </FormField>
            <FormField label="max_calendar_gap_days">
              <input
                type="number"
                min="1"
                step="1"
                value={maxCalendarGapDays}
                onChange={(event) => setMaxCalendarGapDays(event.target.value)}
              />
            </FormField>
          </div>
          <LoadingButton loading={loading} type="submit">
            Run Data Quality Check
          </LoadingButton>
        </form>
      </section>

      {result ? (
        <section className="panel result-panel">
          <h2>Check Result</h2>
          <div className="metric-grid compact">
            <MetricCard label="Issues" value={result.issue_count} />
            <MetricCard label="Errors" value={result.error_count} />
            <MetricCard label="Warnings" value={result.warning_count} />
          </div>

          <div className="path-list">
            <div className="path-row">
              <div>
                <strong>report.md</strong>
                <span>{result.report_path}</span>
              </div>
              <button type="button" onClick={() => openFile(result.report_path)} disabled={fileLoading}>
                View Report
              </button>
            </div>
            <div className="path-row">
              <div>
                <strong>issues.csv</strong>
                <span>{result.issues_path}</span>
              </div>
              <button type="button" onClick={() => openFile(result.issues_path)} disabled={fileLoading}>
                View Issues CSV
              </button>
            </div>
          </div>
        </section>
      ) : (
        <EmptyState
          title="No quality check result yet"
          message="Run a check to see issue counts and generated report paths."
        />
      )}

      <section className="panel">
        <h2>Preview</h2>
        {fileLoading ? <div className="page-state">Loading file...</div> : null}
        {file ? (
          <>
            <div className="file-meta">
              <span>{file.path}</span>
              <span>{file.content_type}</span>
            </div>
            <pre className="file-preview">{file.content}</pre>
          </>
        ) : (
          <EmptyState title="No file selected" message="Choose report.md or issues.csv to preview." />
        )}
      </section>
    </div>
  );
}

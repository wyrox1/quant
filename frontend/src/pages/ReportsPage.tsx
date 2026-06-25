import { useEffect, useState } from "react";
import { getLatestReports, getReportFile } from "../api/client";
import type { ApiError, ReportFileResponse, ReportPathsResponse } from "../api/types";
import { Alert } from "../components/Alert";
import { EmptyState } from "../components/EmptyState";
import { FilePathList } from "../components/FilePathList";
import { ReportViewer } from "../components/ReportViewer";

function formatApiError(err: unknown) {
  const apiError = err as ApiError;
  return `${apiError.status ?? "Error"}: ${apiError.message}`;
}

export function ReportsPage() {
  const [reports, setReports] = useState<ReportPathsResponse | null>(null);
  const [file, setFile] = useState<ReportFileResponse | null>(null);
  const [selectedPath, setSelectedPath] = useState<string | undefined>();
  const [error, setError] = useState<string | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [fileLoading, setFileLoading] = useState(false);

  function refreshLatest() {
    setLoading(true);
    setError(null);
    getLatestReports()
      .then(setReports)
      .catch((err) => setError(formatApiError(err)))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    refreshLatest();
  }, []);

  function openReport(_key: string, path: string) {
    setSelectedPath(path);
    setFileLoading(true);
    setFileError(null);
    getReportFile(path)
      .then(setFile)
      .catch((err) => {
        setFile(null);
        setFileError(formatApiError(err));
      })
      .finally(() => setFileLoading(false));
  }

  function clearPreview() {
    setFile(null);
    setSelectedPath(undefined);
    setFileError(null);
  }

  return (
    <div className="page-stack">
      <header className="page-header">
        <div>
          <h1>Reports</h1>
          <p>Preview Markdown, CSV, and HTML report files from the latest run.</p>
        </div>
        <button className="secondary-button" type="button" onClick={refreshLatest} disabled={loading}>
          Refresh Latest Reports
        </button>
      </header>

      {error ? <Alert tone="error">{error}</Alert> : null}

      {loading ? (
        <div className="page-state">Loading reports...</div>
      ) : (
        <div className="report-layout">
          <section className="panel">
            <div className="result-header">
              <div>
                <h2>Report Files</h2>
                {reports?.has_run ? (
                  <p>
                    {reports.run_type ?? "run"} / <span className="mono">{reports.run_id ?? "unknown"}</span>
                  </p>
                ) : (
                  <p>No recent run available.</p>
                )}
              </div>
            </div>

            {reports?.has_run ? (
              <FilePathList
                paths={reports.report_paths}
                selectedPath={selectedPath}
                onSelect={openReport}
              />
            ) : (
              <EmptyState
                title="No reports yet"
                message="Run a mock or real backtest from the Backtest page before report paths appear."
              />
            )}
          </section>

          <section className="panel">
            <div className="result-header">
              <div>
                <h2>Preview</h2>
                <p>Files are fetched through the FastAPI reports endpoint.</p>
              </div>
              <button className="secondary-button" type="button" onClick={clearPreview} disabled={!selectedPath}>
                Clear Preview
              </button>
            </div>
            <ReportViewer
              path={file?.path ?? selectedPath}
              content={file?.content}
              contentType={file?.content_type}
              loading={fileLoading}
              error={fileError}
            />
          </section>
        </div>
      )}
    </div>
  );
}

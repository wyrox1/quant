import type {
  ApiError,
  BacktestRunResponse,
  ConfigResponse,
  DataQualityRequest,
  DataQualityResponse,
  FactorInfo,
  LatestBacktestResponse,
  ReportFileResponse,
  ReportPathsResponse,
  RunMockBacktestRequest,
  RunRealBacktestRequest,
  StatusResponse
} from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, init);
  if (!response.ok) {
    let message = response.statusText;
    try {
      const payload = await response.json();
      message =
        typeof payload.detail === "string"
          ? payload.detail
          : JSON.stringify(payload.detail ?? payload);
    } catch {
      // Keep the HTTP status text when the response body is not JSON.
    }
    const error = new Error(message) as ApiError;
    error.status = response.status;
    throw error;
  }
  return response.json() as Promise<T>;
}

export function getStatus() {
  return requestJson<StatusResponse>("/status");
}

export function getFactors() {
  return requestJson<FactorInfo[]>("/factors");
}

export function getStrategyConfig() {
  return requestJson<ConfigResponse>("/config/strategy");
}

export function getDataConfig() {
  return requestJson<ConfigResponse>("/config/data");
}

export function getLatestBacktest() {
  return requestJson<LatestBacktestResponse>("/backtest/latest");
}

export function getLatestReports() {
  return requestJson<ReportPathsResponse>("/reports/latest");
}

export function getReportFile(path: string) {
  return requestJson<ReportFileResponse>(`/reports/file?path=${encodeURIComponent(path)}`);
}

function postJson<TResponse>(path: string, payload: unknown) {
  return requestJson<TResponse>(path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });
}

export function runMockBacktest(payload: RunMockBacktestRequest) {
  return postJson<BacktestRunResponse>("/backtest/run-mock", payload);
}

export function runRealBacktest(payload: RunRealBacktestRequest) {
  return postJson<BacktestRunResponse>("/backtest/run-real", payload);
}

export function runDataQualityCheck(payload: DataQualityRequest) {
  return postJson<DataQualityResponse>("/data-quality/check", payload);
}

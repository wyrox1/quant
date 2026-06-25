export type StatusResponse = {
  status: string;
  version: string;
  modules: string[];
};

export type FactorInfo = {
  name: string;
  provider: string;
  description?: string | null;
};

export type ConfigResponse = {
  path: string;
  data: Record<string, unknown>;
};

export type LatestBacktestResponse = {
  has_run: boolean;
  run_id?: string | null;
  run_type?: string | null;
  output_dir?: string | null;
  metrics: Record<string, number>;
  report_paths: Record<string, string>;
};

export interface RunMockBacktestRequest {
  output_dir?: string;
  initial_cash?: number;
  config_path?: string;
}

export interface RunRealBacktestRequest {
  symbols: string[];
  store_dir?: string;
  output_dir?: string;
  initial_cash?: number;
  config_path?: string;
}

export interface BacktestRunResponse {
  run_id: string;
  run_type: string;
  output_dir: string;
  metrics: Record<string, number>;
  report_paths: Record<string, string>;
}

export interface DataQualityRequest {
  symbols: string[];
  store_dir?: string;
  output?: string;
  max_abs_return?: number;
  max_calendar_gap_days?: number;
}

export interface DataQualityResponse {
  issue_count: number;
  error_count: number;
  warning_count: number;
  report_path: string;
  issues_path: string;
}

export type ReportPathsResponse = {
  has_run: boolean;
  run_id?: string | null;
  run_type?: string | null;
  report_paths: Record<string, string>;
};

export type ReportFileResponse = {
  path: string;
  content: string;
  content_type: string;
};

export type ApiError = Error & {
  status?: number;
};

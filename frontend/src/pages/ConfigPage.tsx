import { useEffect, useState } from "react";
import { getDataConfig, getStrategyConfig } from "../api/client";
import type { ApiError, ConfigResponse } from "../api/types";
import { JsonViewer } from "../components/JsonViewer";

export function ConfigPage() {
  const [strategy, setStrategy] = useState<ConfigResponse | null>(null);
  const [dataConfig, setDataConfig] = useState<ConfigResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getStrategyConfig(), getDataConfig()])
      .then(([strategyResult, dataResult]) => {
        setStrategy(strategyResult);
        setDataConfig(dataResult);
      })
      .catch((err: ApiError) => setError(`${err.status ?? "Error"}: ${err.message}`))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="page-state">Loading config...</div>;
  }

  if (error) {
    return <div className="error-box">{error}</div>;
  }

  return (
    <div className="page-stack">
      <header className="page-header">
        <div>
          <h1>Config</h1>
          <p>Read-only strategy and data configuration.</p>
        </div>
      </header>
      <section className="panel">
        <h2 className="config-path">{strategy?.path}</h2>
        <JsonViewer data={strategy?.data ?? {}} />
      </section>
      <section className="panel">
        <h2 className="config-path">{dataConfig?.path}</h2>
        <JsonViewer data={dataConfig?.data ?? {}} />
      </section>
    </div>
  );
}

import { useEffect, useState } from "react";
import { getFactors } from "../api/client";
import type { ApiError, FactorInfo } from "../api/types";

export function FactorsPage() {
  const [factors, setFactors] = useState<FactorInfo[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getFactors()
      .then(setFactors)
      .catch((err: ApiError) => setError(`${err.status ?? "Error"}: ${err.message}`))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="page-state">Loading factors...</div>;
  }

  if (error) {
    return <div className="error-box">{error}</div>;
  }

  return (
    <div className="page-stack">
      <header className="page-header">
        <div>
          <h1>Factors</h1>
          <p>Read-only factor metadata exposed by the backend.</p>
        </div>
      </header>
      <section className="panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Provider</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {factors.map((factor) => (
                <tr key={factor.name}>
                  <td className="mono">{factor.name}</td>
                  <td>
                    <span className="provider-badge">{factor.provider}</span>
                  </td>
                  <td>{factor.description ?? "N/A"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

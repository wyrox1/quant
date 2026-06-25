import { EmptyState } from "./EmptyState";

interface SimpleLineChartProps {
  data: Array<{ x: string; y: number }>;
  title: string;
  valueFormatter?: (value: number) => string;
}

const WIDTH = 640;
const HEIGHT = 220;
const PADDING = 24;

function buildPoints(data: Array<{ x: string; y: number }>) {
  const values = data.map((point) => point.y).filter(Number.isFinite);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || Math.abs(max) || 1;
  const innerWidth = WIDTH - PADDING * 2;
  const innerHeight = HEIGHT - PADDING * 2;

  return data
    .map((point, index) => {
      const x = PADDING + (data.length === 1 ? innerWidth : (index / (data.length - 1)) * innerWidth);
      const y = PADDING + (1 - (point.y - min) / span) * innerHeight;
      return `${x.toFixed(2)},${y.toFixed(2)}`;
    })
    .join(" ");
}

export function SimpleLineChart({ data, title, valueFormatter }: SimpleLineChartProps) {
  const cleanData = data.filter((point) => Number.isFinite(point.y));
  const latest = cleanData.at(-1);

  if (cleanData.length === 0) {
    return (
      <section className="chart-card">
        <div className="chart-header">
          <h2>{title}</h2>
        </div>
        <EmptyState title="No chart data" message="This report file is missing or empty." />
      </section>
    );
  }

  return (
    <section className="chart-card">
      <div className="chart-header">
        <div>
          <h2>{title}</h2>
          <span>{latest?.x ?? ""}</span>
        </div>
        <strong>{latest ? (valueFormatter ? valueFormatter(latest.y) : latest.y.toFixed(2)) : "N/A"}</strong>
      </div>
      <svg className="chart-svg" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label={title}>
        <line x1={PADDING} y1={HEIGHT - PADDING} x2={WIDTH - PADDING} y2={HEIGHT - PADDING} />
        <polyline points={buildPoints(cleanData)} />
      </svg>
    </section>
  );
}

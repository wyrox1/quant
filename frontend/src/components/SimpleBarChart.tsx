import { EmptyState } from "./EmptyState";

interface SimpleBarChartProps {
  data: Array<{ x: string; y: number }>;
  title: string;
  valueFormatter?: (value: number) => string;
}

const WIDTH = 640;
const HEIGHT = 220;
const PADDING = 24;

export function SimpleBarChart({ data, title, valueFormatter }: SimpleBarChartProps) {
  const cleanData = data.filter((point) => Number.isFinite(point.y)).slice(-30);
  const latest = cleanData.at(-1);
  const max = Math.max(...cleanData.map((point) => point.y), 1);
  const innerWidth = WIDTH - PADDING * 2;
  const innerHeight = HEIGHT - PADDING * 2;
  const barGap = 4;
  const barWidth = cleanData.length > 0 ? Math.max(3, innerWidth / cleanData.length - barGap) : 0;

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
        <strong>{latest ? (valueFormatter ? valueFormatter(latest.y) : latest.y.toFixed(0)) : "N/A"}</strong>
      </div>
      <svg className="chart-svg" viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label={title}>
        <line x1={PADDING} y1={HEIGHT - PADDING} x2={WIDTH - PADDING} y2={HEIGHT - PADDING} />
        {cleanData.map((point, index) => {
          const height = (point.y / max) * innerHeight;
          const x = PADDING + index * (barWidth + barGap);
          const y = HEIGHT - PADDING - height;
          return <rect key={`${point.x}-${index}`} x={x} y={y} width={barWidth} height={height} />;
        })}
      </svg>
    </section>
  );
}

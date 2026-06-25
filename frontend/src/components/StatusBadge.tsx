type StatusBadgeProps = {
  status: string;
};

function statusTone(status: string) {
  const normalized = status.toLowerCase();
  if (["ok", "healthy", "success", "ready"].includes(normalized)) return "ok";
  if (["warn", "warning", "degraded"].includes(normalized)) return "warning";
  if (["error", "failed", "down"].includes(normalized)) return "error";
  return "neutral";
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return <span className={`status-badge ${statusTone(status)}`}>{status}</span>;
}

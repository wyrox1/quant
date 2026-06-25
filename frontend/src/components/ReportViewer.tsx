import { Alert } from "./Alert";
import { CsvPreview } from "./CsvPreview";
import { EmptyState } from "./EmptyState";
import { HtmlPreview } from "./HtmlPreview";
import { MarkdownPreview } from "./MarkdownPreview";

interface ReportViewerProps {
  path?: string;
  content?: string;
  contentType?: string;
  loading?: boolean;
  error?: string | null;
}

function inferKind(path = "", contentType = "") {
  const normalizedType = contentType.toLowerCase();
  const normalizedPath = path.toLowerCase();

  if (normalizedType.includes("markdown") || normalizedPath.endsWith(".md")) return "markdown";
  if (normalizedType.includes("csv") || normalizedPath.endsWith(".csv")) return "csv";
  if (normalizedType.includes("html") || normalizedPath.endsWith(".html")) return "html";
  return "text";
}

export function ReportViewer({ path, content, contentType, loading, error }: ReportViewerProps) {
  if (loading) {
    return <div className="page-state">Loading file...</div>;
  }

  if (error) {
    return <Alert tone="error">{error}</Alert>;
  }

  if (!path || content === undefined) {
    return <EmptyState title="No file selected" message="Choose a report file to preview." />;
  }

  const kind = inferKind(path, contentType);

  return (
    <div className="report-preview">
      <div className="file-meta">
        <span>{path}</span>
        <span>{contentType || "text/plain"}</span>
      </div>
      {kind === "markdown" ? <MarkdownPreview content={content} /> : null}
      {kind === "csv" ? <CsvPreview content={content} /> : null}
      {kind === "html" ? <HtmlPreview content={content} /> : null}
      {kind === "text" ? <pre className="file-preview">{content}</pre> : null}
    </div>
  );
}

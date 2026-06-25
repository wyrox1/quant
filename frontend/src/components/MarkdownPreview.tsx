import { EmptyState } from "./EmptyState";

type MarkdownPreviewProps = {
  content: string;
};

function renderLine(line: string, index: number) {
  const trimmed = line.trim();
  if (!trimmed) return <div className="markdown-spacer" key={index} />;

  if (trimmed.startsWith("### ")) {
    return <h4 key={index}>{trimmed.slice(4)}</h4>;
  }
  if (trimmed.startsWith("## ")) {
    return <h3 key={index}>{trimmed.slice(3)}</h3>;
  }
  if (trimmed.startsWith("# ")) {
    return <h2 key={index}>{trimmed.slice(2)}</h2>;
  }
  if (trimmed.startsWith("- ")) {
    return (
      <div className="markdown-list-item" key={index}>
        <span aria-hidden="true">-</span>
        <p>{trimmed.slice(2)}</p>
      </div>
    );
  }
  return <p key={index}>{trimmed}</p>;
}

export function MarkdownPreview({ content }: MarkdownPreviewProps) {
  if (!content.trim()) {
    return <EmptyState title="Empty Markdown" message="This Markdown report has no content." />;
  }

  return <div className="markdown-preview">{content.split(/\r?\n/).map(renderLine)}</div>;
}

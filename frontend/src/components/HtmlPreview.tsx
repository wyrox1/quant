import { useState } from "react";

type HtmlPreviewProps = {
  content: string;
};

export function HtmlPreview({ content }: HtmlPreviewProps) {
  const [showSource, setShowSource] = useState(false);

  return (
    <div className="html-preview">
      <div className="html-safety-note">
        <strong>HTML report is available.</strong>
        <p>For safety, scripts are not executed in this preview.</p>
      </div>
      <button type="button" onClick={() => setShowSource((current) => !current)}>
        {showSource ? "Hide HTML Source" : "Show HTML Source"}
      </button>
      {showSource ? <pre className="file-preview">{content}</pre> : null}
    </div>
  );
}

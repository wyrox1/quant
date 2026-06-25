import { EmptyState } from "./EmptyState";

interface FilePathListProps {
  paths: Record<string, string>;
  selectedPath?: string;
  onSelect: (key: string, path: string) => void;
}

export function FilePathList({ paths, selectedPath, onSelect }: FilePathListProps) {
  const entries = Object.entries(paths);

  if (entries.length === 0) {
    return <EmptyState title="No report files" message="The latest run did not return report paths." />;
  }

  return (
    <div className="report-file-list">
      {entries.map(([key, path]) => (
        <div className={`path-row ${selectedPath === path ? "selected" : ""}`} key={key}>
          <div>
            <strong>{key}</strong>
            <span className="file-path">{path}</span>
          </div>
          <button type="button" onClick={() => onSelect(key, path)}>
            View
          </button>
        </div>
      ))}
    </div>
  );
}

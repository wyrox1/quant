import { EmptyState } from "./EmptyState";

type CsvPreviewProps = {
  content: string;
};

function parseCsv(content: string) {
  return content
    .trim()
    .split(/\r?\n/)
    .filter(Boolean)
    .map((line) => line.split(",").map((cell) => cell.trim()));
}

export function CsvPreview({ content }: CsvPreviewProps) {
  const rows = parseCsv(content);
  const [header, ...body] = rows;
  const visibleRows = body.slice(0, 100);

  if (!header || header.length === 0) {
    return <EmptyState title="Empty CSV" message="This CSV file has no rows to preview." />;
  }

  return (
    <div className="csv-preview">
      <div className="table-wrap">
        <table className="csv-table">
          <thead>
            <tr>
              {header.map((column, index) => (
                <th key={`${column}-${index}`}>{column || `Column ${index + 1}`}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {visibleRows.map((row, rowIndex) => (
              <tr key={rowIndex}>
                {header.map((_, cellIndex) => (
                  <td key={cellIndex}>{row[cellIndex] ?? ""}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {body.length > visibleRows.length ? (
        <p className="preview-note">Showing first 100 rows of {body.length} data rows.</p>
      ) : null}
    </div>
  );
}

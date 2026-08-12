interface DataTableProps {
  columns: string[]
  rows: Array<Array<string | number | null | undefined>>
  emptyMessage?: string
}

export default function DataTable({ columns, rows, emptyMessage = 'No data available' }: DataTableProps) {
  if (!rows.length) {
    return <div className="card text-sm text-slate-500">{emptyMessage}</div>
  }

  return (
    <div className="card overflow-x-auto p-0">
      <table className="min-w-full text-sm">
        <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
          <tr>
            {columns.map((col) => (
              <th key={col} className="px-4 py-3 font-semibold">{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className="border-t border-slate-100">
              {row.map((cell, j) => (
                <td key={j} className="px-4 py-3 text-slate-700">{cell ?? '—'}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

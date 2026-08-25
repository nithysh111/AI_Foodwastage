interface TopbarProps {
  database: boolean
  modelLoaded: boolean
  demoMode: boolean
  simulatedData?: boolean
}

export default function Topbar({ database, modelLoaded, demoMode, simulatedData }: TopbarProps) {
  return (
    <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">AI Hostel Food Forecasting</h2>
        <p className="text-sm text-slate-500">Predict Smarter. Prepare Better. Waste Less.</p>
      </div>
      <div className="flex items-center gap-4">
        {simulatedData && (
          <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800">
            🟢 DEMO MODE — Simulated hostel data
          </span>
        )}
        {demoMode && !simulatedData && <span className="badge-demo">Demo Data</span>}
        <StatusPill label="Database" ok={database} />
        <StatusPill label="Model" ok={modelLoaded} />
      </div>
    </header>
  )
}

function StatusPill({ label, ok }: { label: string; ok: boolean }) {
  return (
    <div className="flex items-center gap-2 rounded-full border border-slate-200 px-3 py-1 text-xs">
      <span className={`h-2 w-2 rounded-full ${ok ? 'bg-emerald-500' : 'bg-red-500'}`} />
      <span className="font-medium text-slate-600">{label}: {ok ? 'Connected' : 'Unavailable'}</span>
    </div>
  )
}

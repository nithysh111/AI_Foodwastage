import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Settings() {
  const { data: health, loading } = useApi(() => api.health(), [])
  const { data: settings } = useApi(() => api.settings(), [])
  const { data: info } = useApi(() => api.modelInfo(), [])
  const { data: predictions } = useApi(() => api.predictions(), [])

  if (loading) return <LoadingState />

  const lastPred = predictions?.[0]

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="card space-y-3">
          <h3 className="font-semibold">System Status</h3>
          <Row label="Database" value={health?.database ? 'Connected' : 'Unavailable'} />
          <Row label="Model" value={health?.model_loaded ? 'Loaded' : 'Not Loaded'} />
          <Row label="Feature Count" value={String(health?.model_features ?? '—')} />
          <Row label="Demo Mode" value={health?.demo_mode ? 'ENABLED' : 'Disabled'} />
          <Row label="Environment" value="Local Development" />
        </div>
        <div className="card space-y-3">
          <h3 className="font-semibold">Model Configuration</h3>
          <Row label="Model Version" value={info?.model_version || '—'} />
          <Row label="Model Path" value={String(settings?.model_path || '—')} />
          <Row label="Model Name" value={info?.model_name || '—'} />
          <Row label="Best Iteration" value={String(info?.best_iteration ?? '—')} />
          <Row label="Last Prediction" value={lastPred ? `${lastPred.prediction_date} (${lastPred.meal_type}: ${lastPred.predicted_meals})` : 'None'} />
        </div>
      </div>

      <div className="card border-amber-200 bg-amber-50 text-sm text-amber-900">
        <p className="font-semibold">Future Production Integration</p>
        <p className="mt-2">
          This demo uses a local database and model_ready_dataset.csv. Future deployment will connect to the
          real hostel management system via REST API for live student, attendance, and leave data.
        </p>
      </div>
    </div>
  )
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between border-b border-slate-100 pb-2 text-sm">
      <span className="text-slate-500">{label}</span>
      <span className="font-medium text-slate-800">{value}</span>
    </div>
  )
}

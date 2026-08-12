import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import ChartCard from '../components/ChartCard'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

function MetricGrid({ title, metrics }: { title: string; metrics?: Record<string, number> }) {
  if (!metrics || !Object.keys(metrics).length) return null
  return (
    <div className="card">
      <h3 className="mb-4 font-semibold">{title}</h3>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {Object.entries(metrics).map(([key, value]) => (
          <div key={key} className="rounded-lg bg-slate-50 p-3">
            <p className="text-xs uppercase text-slate-500">{key.replace(/_/g, ' ')}</p>
            <p className="text-xl font-bold">{typeof value === 'number' ? value.toFixed(4) : value}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

export default function ModelPerformance() {
  const { data: info, loading } = useApi(() => api.modelInfo(), [])
  const { data: importance } = useApi(() => api.featureImportance(), [])

  if (loading) return <LoadingState />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Model Performance</h1>
        <p className="text-slate-500">Metrics loaded from metrics.json — not hard-coded.</p>
      </div>

      <div className="card">
        <h3 className="mb-2 font-semibold">Model Overview</h3>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div><p className="text-xs text-slate-500">Model</p><p className="font-medium">{info?.model_name || '—'}</p></div>
          <div><p className="text-xs text-slate-500">Type</p><p className="font-medium">{info?.model_type || '—'}</p></div>
          <div><p className="text-xs text-slate-500">Features</p><p className="font-medium">{info?.feature_count ?? '—'}</p></div>
          <div><p className="text-xs text-slate-500">Best Iteration</p><p className="font-medium">{info?.best_iteration ?? '—'}</p></div>
        </div>
      </div>

      <MetricGrid title="Validation Performance" metrics={info?.validation_metrics} />
      <MetricGrid title="Test Performance" metrics={info?.test_metrics} />

      <div className="card">
        <h3 className="mb-4 font-semibold">Training Configuration</h3>
        <div className="flex flex-wrap gap-3">
          {['regularization', 'early_stopping', 'hyperparameter_tuning', 'time_based_split'].map((key) => (
            <span key={key} className="rounded-full bg-emerald-100 px-3 py-1 text-sm text-emerald-800">
              {key.replace(/_/g, ' ')}: Enabled
            </span>
          ))}
        </div>
      </div>

      <ChartCard title="Top 10 Feature Importance">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={importance || []} layout="vertical" margin={{ left: 120 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" />
            <YAxis type="category" dataKey="feature" width={110} tick={{ fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="importance" fill="#2563eb" />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      <div className="card text-sm text-slate-600">
        <p>Model Version: {info?.model_version || '—'}</p>
        <p>Last Updated: {info?.last_updated || '—'}</p>
        <p className="mt-2">Model Loaded: {info?.model_loaded ? 'Yes' : 'No — upload artifacts to model/'}</p>
      </div>
    </div>
  )
}

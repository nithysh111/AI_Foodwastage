import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import LoadingState from '../components/LoadingState'
import PredictionCard from '../components/PredictionCard'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Kitchen() {
  const today = new Date().toISOString().slice(0, 10)
  const { data: predictions, loading } = useApi(() => api.predictions(today), [today])
  const { data: meals } = useApi(() => api.meals(), [])
  const { data: demand } = useApi(() => api.demand(), [])

  if (loading) return <LoadingState />

  const predMap = Object.fromEntries((predictions || []).map((p) => [p.meal_type, p.predicted_meals]))
  const total = (predictions || []).reduce((s, p) => s + p.predicted_meals, 0)
  const recent = (meals || []).slice(0, 6)

  const trendData = (demand || []).slice(-14).reduce<Record<string, number>>((acc, d) => {
    acc[d.date] = (acc[d.date] || 0) + d.value
    return acc
  }, {})
  const trend = Object.entries(trendData).map(([date, value]) => ({ date, value }))

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Today's Preparation Plan</h1>
        <p className="text-lg text-slate-500">Kitchen staff view — large, readable meal targets</p>
      </div>

      {!predictions?.length ? (
        <div className="card text-center text-lg text-slate-500">
          No predictions for today. Go to Food Prediction and generate forecasts first.
        </div>
      ) : (
        <>
          <div className="grid gap-6 md:grid-cols-3">
            {['BREAKFAST', 'LUNCH', 'DINNER'].map((m) => (
              <PredictionCard key={m} mealType={m} predicted={Math.round(predMap[m] || 0)} large />
            ))}
          </div>
          <div className="card bg-brand-900 text-center text-white">
            <p className="text-xl uppercase tracking-wide text-brand-200">Total</p>
            <p className="text-6xl font-bold">{total}</p>
            <p className="text-xl text-brand-200">meals to prepare</p>
          </div>
        </>
      )}

      <div className="grid gap-6 xl:grid-cols-2">
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Previous Actual Consumption</h3>
          <div className="space-y-3">
            {recent.map((m) => (
              <div key={m.id} className="flex justify-between border-b border-slate-100 pb-2 text-lg">
                <span>{m.date} — {m.meal_type}</span>
                <span className="font-bold">{m.actual_consumption ?? '—'}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Recent Wastage</h3>
          <div className="space-y-3">
            {recent.map((m) => (
              <div key={`w-${m.id}`} className="flex justify-between border-b border-slate-100 pb-2 text-lg">
                <span>{m.date} — {m.meal_type}</span>
                <span className="font-bold text-red-600">{m.wastage_quantity ?? '—'}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="mb-4 text-lg font-semibold">Recent Demand Trend</h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#2563eb" strokeWidth={3} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}

import { useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts'
import ChartCard from '../components/ChartCard'
import LoadingState from '../components/LoadingState'
import PredictionCard from '../components/PredictionCard'
import StatCard from '../components/StatCard'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

const MEAL_COLORS = ['#f59e0b', '#10b981', '#6366f1']

export default function Dashboard() {
  const today = new Date().toISOString().slice(0, 10)
  const { data: stats, loading: statsLoading, reload: reloadStats } = useApi(() => api.dashboard(today), [today])
  const { data: predictions, reload: reloadPreds } = useApi(() => api.generatePrediction(today), [today])
  const { data: demand } = useApi(() => api.demand(), [])
  const { data: wastage } = useApi(() => api.wastage(), [])
  const { data: perf } = useApi(() => api.predictionPerformance(), [])

  useEffect(() => {
    const onFocus = () => {
      reloadStats()
      reloadPreds()
    }
    window.addEventListener('focus', onFocus)
    return () => window.removeEventListener('focus', onFocus)
  }, [reloadStats, reloadPreds])

  if (statsLoading) return <LoadingState />

  const predMap = Object.fromEntries((predictions?.predictions || []).map((p) => [p.meal_type, p.predicted_meals]))
  const total = predictions?.total_predicted_meals ?? 0

  const trendData = (demand || []).slice(-30).reduce<Record<string, number>>((acc, d) => {
    acc[d.date] = (acc[d.date] || 0) + d.value
    return acc
  }, {})
  const trend = Object.entries(trendData).map(([date, value]) => ({ date, value }))

  const mealDist = ['BREAKFAST', 'LUNCH', 'DINNER'].map((m, i) => ({
    name: m,
    value: predMap[m] || 0,
    fill: MEAL_COLORS[i],
  }))

  const wastageTrend = (wastage || []).slice(-20).reduce<Record<string, number>>((acc, w) => {
    acc[w.date] = (acc[w.date] || 0) + w.value
    return acc
  }, {})
  const wastageChart = Object.entries(wastageTrend).map(([date, value]) => ({ date, value }))

  const vsActual = (perf?.records || []).slice(0, 15).map((r: { date: string; predicted: number | null; actual: number | null }) => ({
    date: r.date,
    predicted: r.predicted || 0,
    actual: r.actual || 0,
  }))

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Hostel Food Demand Forecasting</h1>
        <p className="text-slate-500">Predict Smarter. Prepare Better. Waste Less.</p>
        {stats?.simulated_data && (
          <p className="mt-2 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm font-medium text-emerald-800">
            🟢 DEMO MODE — Simulated hostel data
            {stats.active_scenario ? ` · Scenario: ${stats.active_scenario}` : ''}
          </p>
        )}
        {stats?.demo_mode && !stats?.simulated_data && (
          <p className="mt-2 text-sm text-amber-700">Operating in DEMO MODE — use Demo Simulator to inject scenario data.</p>
        )}
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard title="Total Students" value={stats?.total_students ?? stats?.active_hostel_students ?? 0} />
        <StatCard title="Students Inside" value={stats?.students_inside ?? stats?.active_hostel_students ?? 0} />
        <StatCard title="Students on Leave" value={stats?.students_on_leave ?? stats?.approved_leave ?? 0} />
        <StatCard title="Active Hostel Students" value={stats?.active_hostel_students ?? 0} />
      </div>

      {stats?.simulated_data && (
        <div className="grid gap-4 md:grid-cols-3">
          <StatCard title="Breakfast Presence" value={stats.breakfast_presence ?? 0} />
          <StatCard title="Lunch Presence" value={stats.lunch_presence ?? 0} />
          <StatCard title="Dinner Presence" value={stats.dinner_presence ?? 0} />
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-3">
        {['BREAKFAST', 'LUNCH', 'DINNER'].map((m) => (
          <PredictionCard key={m} mealType={m} predicted={Math.round(predMap[m] || 0)} />
        ))}
      </div>

      <div className="card bg-brand-50">
        <p className="text-sm text-slate-600">Total predicted meals today</p>
        <p className="text-4xl font-bold text-brand-700">{total || stats?.todays_predicted_meals || 0}</p>
      </div>

      {(total > 0 || stats?.todays_predicted_meals) && (
        <div className="card space-y-2">
          <h3 className="font-semibold">Kitchen Preparation Recommendation</h3>
          {['BREAKFAST', 'LUNCH', 'DINNER'].map((m) => (
            <p key={m} className="text-slate-700">
              {m} → Prepare approximately <strong>{Math.round(predMap[m] || 0)}</strong> meals
            </p>
          ))}
        </div>
      )}

      <div className="grid gap-4 xl:grid-cols-2">
        <ChartCard title="Demand Trend">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#2563eb" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Predicted vs Actual">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={vsActual}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="predicted" fill="#6366f1" name="Predicted" />
              <Bar dataKey="actual" fill="#10b981" name="Actual" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Meal Distribution">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={mealDist} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label>
                {mealDist.map((_, i) => <Cell key={i} fill={MEAL_COLORS[i]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Wastage Trend">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={wastageChart}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#ef4444" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  )
}

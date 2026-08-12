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
  const { data: stats, loading: statsLoading } = useApi(() => api.dashboard(today), [today])
  const { data: predictions } = useApi(() => api.predictions(today), [today])
  const { data: demand } = useApi(() => api.demand(), [])
  const { data: wastage } = useApi(() => api.wastage(), [])
  const { data: perf } = useApi(() => api.predictionPerformance(), [])

  if (statsLoading) return <LoadingState />

  const predMap = Object.fromEntries((predictions || []).map((p) => [p.meal_type, p.predicted_meals]))
  const total = (predictions || []).reduce((s, p) => s + p.predicted_meals, 0)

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
        {stats?.demo_mode && <p className="mt-2 text-sm text-amber-700">Operating in DEMO MODE — not connected to live hostel systems.</p>}
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard title="Active Hostel Students" value={stats?.active_hostel_students ?? 0} />
        <StatCard title="Expected Meal Attendance" value={stats?.expected_meal_attendance ?? 0} />
        <StatCard title="Approved Leave" value={stats?.approved_leave ?? 0} />
        <StatCard title="Today's Predicted Meals" value={stats?.todays_predicted_meals ?? total} />
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {['BREAKFAST', 'LUNCH', 'DINNER'].map((m) => (
          <PredictionCard key={m} mealType={m} predicted={Math.round(predMap[m] || 0)} />
        ))}
      </div>

      <div className="card bg-brand-50">
        <p className="text-sm text-slate-600">Total predicted meals today</p>
        <p className="text-4xl font-bold text-brand-700">{total || stats?.todays_predicted_meals || 0}</p>
      </div>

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

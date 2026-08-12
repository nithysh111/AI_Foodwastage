import { AreaChart, Area, BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import ChartCard from '../components/ChartCard'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

const COLORS = ['#f59e0b', '#10b981', '#6366f1']

export default function Analytics() {
  const { data: demand, loading } = useApi(() => api.demand(), [])
  const { data: wastage } = useApi(() => api.wastage(), [])
  const { data: perf } = useApi(() => api.predictionPerformance(), [])
  const { data: leave } = useApi(() => api.leave(), [])

  if (loading) return <LoadingState />

  const byDate = (demand || []).reduce<Record<string, number>>((acc, d) => {
    acc[d.date] = (acc[d.date] || 0) + d.value
    return acc
  }, {})
  const trend = Object.entries(byDate).map(([date, total]) => ({ date, total }))

  const byMeal = ['BREAKFAST', 'LUNCH', 'DINNER'].map((meal, i) => ({
    meal,
    total: (demand || []).filter((d) => d.meal_type === meal).reduce((s, d) => s + d.value, 0),
    fill: COLORS[i],
  }))

  const wastageByDate = (wastage || []).reduce<Record<string, number>>((acc, w) => {
    acc[w.date] = (acc[w.date] || 0) + w.value
    return acc
  }, {})
  const wastageTrend = Object.entries(wastageByDate).map(([date, value]) => ({ date, value }))

  const errors = (perf?.records || []).map((r: { date: string; absolute_error: number | null; meal_type: string }) => ({
    date: r.date,
    error: r.absolute_error || 0,
    meal: r.meal_type,
  }))

  const leaveTrend = (leave || []).reduce<Record<string, number>>((acc, l) => {
    if (l.approval_status === 'APPROVED') {
      acc[l.start_date] = (acc[l.start_date] || 0) + 1
    }
    return acc
  }, {})
  const leaveChart = Object.entries(leaveTrend).map(([date, count]) => ({ date, count }))

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Analytics</h1>

      <div className="grid gap-4 xl:grid-cols-2">
        <ChartCard title="Demand Trend">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Area type="monotone" dataKey="total" stroke="#2563eb" fill="#dbeafe" />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Meal-wise Demand">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byMeal}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="meal" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="total" fill="#6366f1" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Wastage">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={wastageTrend}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#ef4444" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Meal Distribution">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={byMeal} dataKey="total" nameKey="meal" cx="50%" cy="50%" outerRadius={90} label>
                {byMeal.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Prediction Error">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={errors.slice(0, 20)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="error" fill="#f97316" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Approved Leave Trend">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={leaveChart}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="count" stroke="#8b5cf6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      {perf && (
        <div className="grid gap-4 md:grid-cols-3">
          <div className="card"><p className="text-sm text-slate-500">MAE</p><p className="text-2xl font-bold">{perf.mae?.toFixed(2) ?? '—'}</p></div>
          <div className="card"><p className="text-sm text-slate-500">RMSE</p><p className="text-2xl font-bold">{perf.rmse?.toFixed(2) ?? '—'}</p></div>
          <div className="card"><p className="text-sm text-slate-500">MAPE</p><p className="text-2xl font-bold">{perf.mape?.toFixed(2) ?? '—'}%</p></div>
        </div>
      )}
    </div>
  )
}

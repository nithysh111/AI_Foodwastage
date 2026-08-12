import { useState } from 'react'
import DataTable from '../components/DataTable'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Meals() {
  const { data, loading, reload } = useApi(() => api.meals(), [])
  const [form, setForm] = useState({
    date: new Date().toISOString().slice(0, 10),
    meal_type: 'LUNCH',
    prepared_quantity: '',
    actual_consumption: '',
  })
  const [msg, setMsg] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setMsg(null)
    setErr(null)
    try {
      await api.actualConsumption({
        date: form.date,
        meal_type: form.meal_type,
        prepared_quantity: Number(form.prepared_quantity),
        actual_consumption: Number(form.actual_consumption),
      })
      setMsg('Actual consumption recorded successfully.')
      setForm({ ...form, prepared_quantity: '', actual_consumption: '' })
      reload()
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Failed to save')
    }
  }

  if (loading) return <LoadingState />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Meal Consumption</h1>

      <form onSubmit={submit} className="card grid gap-4 md:grid-cols-2">
        <h3 className="md:col-span-2 font-semibold">Add Actual Consumption</h3>
        <input type="date" className="input" value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} />
        <select className="input" value={form.meal_type} onChange={(e) => setForm({ ...form, meal_type: e.target.value })}>
          <option value="BREAKFAST">BREAKFAST</option>
          <option value="LUNCH">LUNCH</option>
          <option value="DINNER">DINNER</option>
        </select>
        <input className="input" type="number" placeholder="Prepared quantity" value={form.prepared_quantity} onChange={(e) => setForm({ ...form, prepared_quantity: e.target.value })} />
        <input className="input" type="number" placeholder="Actual consumption" value={form.actual_consumption} onChange={(e) => setForm({ ...form, actual_consumption: e.target.value })} />
        <button type="submit" className="btn-primary md:col-span-2">Save Actual Consumption</button>
        {msg && <p className="text-sm text-emerald-600 md:col-span-2">{msg}</p>}
        {err && <p className="text-sm text-red-600 md:col-span-2">{err}</p>}
      </form>

      <DataTable
        columns={['Date', 'Meal', 'Eligible', 'Present', 'Actual', 'Prepared', 'Wastage', 'Rate', 'Source']}
        rows={(data || []).map((m) => [
          m.date, m.meal_type, m.eligible_students, m.present_students,
          m.actual_consumption, m.prepared_quantity, m.wastage_quantity, m.consumption_rate, m.data_source,
        ])}
        emptyMessage="No meal consumption records. Run seed or enter actual consumption."
      />
    </div>
  )
}

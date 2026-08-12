import DataTable from '../components/DataTable'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Attendance() {
  const { data, loading } = useApi(() => api.attendance(), [])

  if (loading) return <LoadingState />

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Attendance</h1>
        <p className="text-sm text-slate-500">Meal presence is separate from active hostel membership.</p>
      </div>
      <DataTable
        columns={['Date', 'Student', 'Breakfast', 'Lunch', 'Dinner']}
        rows={(data || []).map((a) => [a.date, a.student_id, a.breakfast_presence, a.lunch_presence, a.dinner_presence])}
        emptyMessage="No attendance records. Add attendance.csv to data/ and run seed."
      />
    </div>
  )
}

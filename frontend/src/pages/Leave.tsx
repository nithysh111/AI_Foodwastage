import DataTable from '../components/DataTable'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Leave() {
  const { data, loading } = useApi(() => api.leave(), [])

  if (loading) return <LoadingState />

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Leave Records</h1>
        <p className="text-sm text-slate-500">Only APPROVED leave affects meal availability predictions.</p>
      </div>
      <DataTable
        columns={['Leave ID', 'Student', 'Type', 'Start', 'End', 'Duration', 'Status']}
        rows={(data || []).map((l) => [
          l.leave_id, l.student_id, l.leave_type, l.start_date, l.end_date, l.duration_days, l.approval_status,
        ])}
        emptyMessage="No leave records. Add leave.csv to data/ and run seed."
      />
    </div>
  )
}

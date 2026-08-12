import { useState } from 'react'
import DataTable from '../components/DataTable'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Students() {
  const [search, setSearch] = useState('')
  const { data, loading, reload } = useApi(() => api.students(search), [search])

  if (loading) return <LoadingState />

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-bold">Students</h1>
        <input
          className="input w-64"
          placeholder="Search by ID, department, course..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && reload()}
        />
      </div>
      <DataTable
        columns={['Student ID', 'Department', 'Course', 'Block', 'Room', 'Status', 'Hostel Join', 'Hostel Exit']}
        rows={(data || []).map((s) => [
          s.student_id, s.department, s.course, s.hostel_block, s.room_number,
          s.student_status, s.hostel_join_date, s.hostel_exit_date,
        ])}
        emptyMessage="No student records loaded. Add student_master.csv to data/ and run seed."
      />
    </div>
  )
}

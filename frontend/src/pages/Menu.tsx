import DataTable from '../components/DataTable'
import LoadingState from '../components/LoadingState'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export default function Menu() {
  const { data, loading } = useApi(() => api.menu(), [])

  if (loading) return <LoadingState />

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Menu</h1>
      <DataTable
        columns={['Date', 'Meal Type', 'Menu Item', 'Special Menu']}
        rows={(data || []).map((m) => [m.date, m.meal_type, m.menu_item, m.special_menu_flag ? 'Yes' : 'No'])}
        emptyMessage="No menu records. Add menu.csv to data/ and run seed."
      />
    </div>
  )
}

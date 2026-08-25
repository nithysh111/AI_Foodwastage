import { NavLink } from 'react-router-dom'

const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/demo', label: 'Demo Simulator' },
  { to: '/predictions', label: 'Food Prediction' },
  { to: '/kitchen', label: 'Kitchen' },
  { to: '/students', label: 'Students' },
  { to: '/attendance', label: 'Attendance' },
  { to: '/leave', label: 'Leave' },
  { to: '/menu', label: 'Menu' },
  { to: '/meals', label: 'Meal Consumption' },
  { to: '/analytics', label: 'Analytics' },
  { to: '/model', label: 'Model Performance' },
  { to: '/settings', label: 'Settings' },
]

export default function Sidebar() {
  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-slate-200 bg-brand-900 text-white">
      <div className="border-b border-brand-700 px-5 py-6">
        <p className="text-xs uppercase tracking-widest text-brand-100">Hostel AI</p>
        <h1 className="mt-1 text-lg font-semibold leading-tight">Food Forecasting</h1>
      </div>
      <nav className="flex-1 space-y-1 p-3">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              `block rounded-lg px-3 py-2 text-sm transition ${
                isActive ? 'bg-brand-700 font-medium' : 'text-brand-100 hover:bg-brand-800'
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}

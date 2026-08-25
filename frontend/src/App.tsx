import { useEffect, useState } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Topbar from './components/Topbar'
import Analytics from './pages/Analytics'
import Attendance from './pages/Attendance'
import Dashboard from './pages/Dashboard'
import DemoSimulator from './pages/DemoSimulator'
import Kitchen from './pages/Kitchen'
import Leave from './pages/Leave'
import Meals from './pages/Meals'
import Menu from './pages/Menu'
import ModelPerformance from './pages/ModelPerformance'
import Predictions from './pages/Predictions'
import Settings from './pages/Settings'
import Students from './pages/Students'
import { api } from './services/api'

export default function App() {
  const [health, setHealth] = useState({ database: false, model_loaded: false, demo_mode: true })
  const [simulated, setSimulated] = useState(false)

  useEffect(() => {
    const refresh = () => {
      api.health().then(setHealth).catch(() => {})
      api.demoStatus().then((s) => setSimulated(!!s.simulated_data)).catch(() => {})
    }
    refresh()
    const interval = setInterval(refresh, 30000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex flex-1 flex-col">
        <Topbar
          database={health.database}
          modelLoaded={health.model_loaded}
          demoMode={health.demo_mode}
          simulatedData={simulated}
        />
        <main className="flex-1 overflow-auto p-6">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/demo" element={<DemoSimulator />} />
            <Route path="/predictions" element={<Predictions />} />
            <Route path="/kitchen" element={<Kitchen />} />
            <Route path="/students" element={<Students />} />
            <Route path="/attendance" element={<Attendance />} />
            <Route path="/leave" element={<Leave />} />
            <Route path="/menu" element={<Menu />} />
            <Route path="/meals" element={<Meals />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/model" element={<ModelPerformance />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

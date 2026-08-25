import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import PredictionCard from '../components/PredictionCard'
import { api } from '../services/api'
import type { CalendarPreview, DemoSimulationResult, PredictionResponse } from '../types'

const UNAVAILABLE = 'Prediction unavailable — feature generation error'

export default function DemoSimulator() {
  const [calendarDates, setCalendarDates] = useState<string[]>([])
  const [date, setDate] = useState('2026-10-28')
  const [preview, setPreview] = useState<CalendarPreview | null>(null)
  const [applied, setApplied] = useState<DemoSimulationResult | null>(null)
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.demoCalendarDates().then((dates) => {
      setCalendarDates(dates)
      if (dates.length && !dates.includes(date)) {
        setDate(dates[0])
      }
    }).catch(() => {})
  }, [])

  useEffect(() => {
    if (!date) return
    api.demoCalendarPreview(date).then(setPreview).catch((e) => {
      setPreview(null)
      setError(e instanceof Error ? e.message : 'Invalid calendar date')
    })
    api.demoStatus(date).then((s) => {
      if (s.simulated_data && s.scenario_name) {
        setApplied({
          scenario_id: s.scenario_id || '',
          scenario_name: s.scenario_name,
          date: s.date || date,
          source: s.source || 'DEMO',
          total_students: s.total_students || 0,
          active_hostel_students: s.active_hostel_students || 0,
          students_inside: (s.active_hostel_students || 0) - (s.students_on_leave || 0),
          students_on_leave: s.students_on_leave || 0,
          breakfast_presence: s.breakfast_presence || 0,
          lunch_presence: s.lunch_presence || 0,
          dinner_presence: s.dinner_presence || 0,
          simulated_data: true,
        })
      }
    }).catch(() => {})
  }, [date])

  const applyScenario = async () => {
    setLoading(true)
    setError(null)
    setPrediction(null)
    try {
      const result = await api.applyScenario(date)
      setApplied(result)
      setDate(result.date)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to apply scenario')
    } finally {
      setLoading(false)
    }
  }

  const applyAndPredict = async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.applyAndPredict(date)
      setPrediction(result)
      setDate(result.date)
      const status = await api.demoStatus(result.date)
      if (status.simulated_data) {
        setApplied({
          scenario_id: status.scenario_id || preview?.scenario_id || '',
          scenario_name: status.scenario_name || result.scenario_name || '',
          date: result.date,
          source: 'DEMO',
          total_students: result.total_students || status.total_students || 0,
          active_hostel_students: result.active_hostel_students || status.active_hostel_students || 0,
          students_inside: (status.active_hostel_students || 0) - (status.students_on_leave || 0),
          students_on_leave: status.students_on_leave || 0,
          breakfast_presence: status.breakfast_presence || 0,
          lunch_presence: status.lunch_presence || 0,
          dinner_presence: status.dinner_presence || 0,
          simulated_data: true,
        })
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Demo Data Simulator</h1>
        <p className="text-slate-500">
          Select a date from calendar_raw.csv → scenario auto-detected → XGBoost predictions
        </p>
        <p className="mt-2 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm font-medium text-emerald-800">
          DEMO MODE — Calendar-driven simulation (calendar_raw.csv)
        </p>
      </div>

      <div className="card space-y-3">
        <label className="mb-1 block text-sm font-medium text-slate-600">Prediction Date (from calendar)</label>
        <select className="input" value={date} onChange={(e) => setDate(e.target.value)}>
          {calendarDates.map((d) => (
            <option key={d} value={d}>{d}</option>
          ))}
        </select>

        {preview && (
          <div className="rounded-lg bg-slate-50 p-4 text-sm text-slate-700">
            <p><strong>Detected scenario:</strong> {preview.scenario}</p>
            <p><strong>Day:</strong> {preview.day_of_week_name} &nbsp;|&nbsp; <strong>Semester:</strong> {preview.semester || '—'}</p>
            <p>
              Weekend={preview.is_weekend} Holiday={preview.is_holiday} Festival={preview.is_festival}{' '}
              Vacation={preview.is_vacation} Working day={preview.is_working_day}
            </p>
            <p className="mt-1 text-slate-500">{preview.description}</p>
          </div>
        )}
      </div>

      <div className="flex flex-wrap gap-3">
        <button className="btn-primary" onClick={applyScenario} disabled={loading || !date}>
          Apply Scenario
        </button>
        <button className="btn-primary" onClick={applyAndPredict} disabled={loading || !date}>
          Apply + Generate Prediction
        </button>
        <Link to="/dashboard" className="btn-secondary">
          View Dashboard →
        </Link>
      </div>

      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}

      {applied && (
        <div className="card space-y-3">
          <h3 className="font-semibold">
            {applied.scenario_name} <span className="text-sm font-normal text-slate-500">({applied.date})</span>
          </h3>
          <p className="text-xs uppercase tracking-wide text-emerald-700">Source: {applied.source}</p>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <Stat label="Total Students" value={applied.total_students} />
            <Stat label="Active Hostel" value={applied.active_hostel_students} />
            <Stat label="Students Inside" value={applied.students_inside} />
            <Stat label="On Leave" value={applied.students_on_leave} />
            <Stat label="Breakfast Presence" value={applied.breakfast_presence} />
            <Stat label="Lunch Presence" value={applied.lunch_presence} />
            <Stat label="Dinner Presence" value={applied.dinner_presence} />
          </div>
        </div>
      )}

      {prediction && (
        <>
          <div className="grid gap-4 md:grid-cols-3">
            {prediction.predictions.map((p) => (
              <PredictionCard
                key={p.meal_type}
                mealType={p.meal_type}
                predicted={p.predicted_meals}
                expectedPresence={p.expected_presence}
                error={p.error}
              />
            ))}
          </div>
          <div className="card space-y-3">
            <p className="text-sm text-slate-500">Total predicted meals</p>
            <p className="text-3xl font-bold">{prediction.total_predicted_meals}</p>
            <div className="mt-4 space-y-2 text-sm text-slate-700">
              {prediction.predictions.map((p) => (
                <div key={p.meal_type} className="rounded-lg bg-slate-50 p-3">
                  <p className="font-semibold">{p.meal_type}</p>
                  <p>Expected presence: <strong>{p.expected_presence ?? '—'}</strong></p>
                  <p>
                    Predicted meals:{' '}
                    <strong>
                      {p.error ? UNAVAILABLE : p.predicted_meals ?? UNAVAILABLE}
                    </strong>
                  </p>
                </div>
              ))}
            </div>
            {prediction.debug && (
              <div className="rounded-lg border border-slate-200 bg-white p-3 text-xs text-slate-600">
                <p className="font-semibold text-slate-800">Debug</p>
                <p>Model input shape: ({prediction.debug.model_input_shape?.join(', ')})</p>
                <p>Prediction output shape: ({prediction.debug.prediction_output_shape?.join(', ')})</p>
              </div>
            )}
            <p className="text-xs text-slate-400">Generated via trained XGBoost pipeline (not hard-coded)</p>
          </div>
        </>
      )}
    </div>
  )
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg bg-slate-50 p-3">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="text-xl font-bold">{value}</p>
    </div>
  )
}

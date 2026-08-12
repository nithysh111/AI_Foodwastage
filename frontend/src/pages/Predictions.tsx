import { useState } from 'react'
import PredictionCard from '../components/PredictionCard'
import { api } from '../services/api'
import type { PredictionResponse } from '../types'

export default function Predictions() {
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10))
  const [result, setResult] = useState<PredictionResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const generate = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.generatePrediction(date)
      setResult(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Prediction failed')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Food Prediction</h1>
        <p className="text-slate-500">Generate meal demand forecasts using the trained XGBoost model.</p>
      </div>

      <div className="card flex flex-wrap items-end gap-4">
        <div>
          <label className="mb-1 block text-sm font-medium text-slate-600">Prediction Date</label>
          <input type="date" className="input" value={date} onChange={(e) => setDate(e.target.value)} />
        </div>
        <button className="btn-primary" onClick={generate} disabled={loading}>
          {loading ? 'Generating...' : 'Generate Prediction'}
        </button>
      </div>

      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}

      {result && (
        <>
          {result.demo_data_used && (
            <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
              {result.message || 'DEMO DATA used for feature engineering.'}
            </div>
          )}

          <div className="grid gap-4 md:grid-cols-3">
            {result.predictions.map((p) => (
              <PredictionCard key={p.meal_type} mealType={p.meal_type} predicted={p.predicted_meals} />
            ))}
          </div>

          <div className="card text-center">
            <p className="text-sm text-slate-500">Total</p>
            <p className="text-4xl font-bold">{result.total_predicted_meals}</p>
            <p className="text-sm text-slate-500">meals</p>
          </div>

          <div className="card space-y-3">
            <h3 className="font-semibold">Kitchen Recommendation</h3>
            {result.predictions.map((p) => (
              <p key={p.meal_type} className="text-slate-700">
                <span className="font-medium">{p.meal_type}</span> → Prepare approximately{' '}
                <span className="font-bold text-brand-700">{p.predicted_meals}</span> meals
              </p>
            ))}
            <p className="mt-4 text-xs text-slate-400">
              Prediction generated using trained XGBoost model (25 features).
            </p>
          </div>
        </>
      )}
    </div>
  )
}

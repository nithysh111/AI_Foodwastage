interface PredictionCardProps {
  mealType: string
  predicted: number | null
  expectedPresence?: number | null
  error?: string | null
  large?: boolean
}

const colors: Record<string, string> = {
  BREAKFAST: 'border-amber-300 bg-amber-50',
  LUNCH: 'border-emerald-300 bg-emerald-50',
  DINNER: 'border-indigo-300 bg-indigo-50',
}

const UNAVAILABLE = 'Prediction unavailable — feature generation error'

export default function PredictionCard({
  mealType,
  predicted,
  expectedPresence,
  error,
  large,
}: PredictionCardProps) {
  const display = error ? UNAVAILABLE : predicted ?? UNAVAILABLE

  return (
    <div className={`rounded-xl border-2 p-5 ${colors[mealType] || 'border-slate-200 bg-white'}`}>
      <p className={`font-semibold uppercase tracking-wide text-slate-600 ${large ? 'text-lg' : 'text-sm'}`}>
        {mealType}
      </p>
      {expectedPresence != null && (
        <p className="mt-1 text-xs text-slate-500">Expected presence: {expectedPresence}</p>
      )}
      <p className={`mt-2 font-bold text-slate-900 ${large ? 'text-3xl' : 'text-2xl'} ${error ? 'text-sm text-red-600' : ''}`}>
        {display}
      </p>
      {!error && predicted != null && <p className="mt-1 text-sm text-slate-500">meals</p>}
    </div>
  )
}

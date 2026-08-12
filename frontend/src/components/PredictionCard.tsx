interface PredictionCardProps {
  mealType: string
  predicted: number
  large?: boolean
}

const colors: Record<string, string> = {
  BREAKFAST: 'border-amber-300 bg-amber-50',
  LUNCH: 'border-emerald-300 bg-emerald-50',
  DINNER: 'border-indigo-300 bg-indigo-50',
}

export default function PredictionCard({ mealType, predicted, large }: PredictionCardProps) {
  return (
    <div className={`rounded-xl border-2 p-5 ${colors[mealType] || 'border-slate-200 bg-white'}`}>
      <p className={`font-semibold uppercase tracking-wide text-slate-600 ${large ? 'text-lg' : 'text-sm'}`}>
        {mealType}
      </p>
      <p className={`mt-2 font-bold text-slate-900 ${large ? 'text-5xl' : 'text-3xl'}`}>{predicted}</p>
      <p className="mt-1 text-sm text-slate-500">meals</p>
    </div>
  )
}

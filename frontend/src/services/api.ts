import type {
  AnalyticsPoint,
  Attendance,
  CalendarPreview,
  DashboardStats,
  DemoScenario,
  DemoSimulationResult,
  DemoSimulationStatus,
  FeatureImportance,
  HealthResponse,
  LeaveRecord,
  MealConsumption,
  MenuItem,
  ModelInfo,
  PredictionPerformance,
  PredictionRecord,
  PredictionResponse,
  Student,
} from '../types'

const API_BASE = import.meta.env.VITE_API_URL || ''

function normalizeDemoScenario(value?: string): string {
  const raw = (value || '').trim()
  if (!raw) return 'normal_day'

  const aliases: Record<string, string> = {
    normal: 'normal_day',
    normal_day: 'normal_day',
    normalday: 'normal_day',
    high_attendance: 'high_attendance',
    highattendance: 'high_attendance',
    high: 'high_attendance',
    high_leave: 'high_leave',
    highleave: 'high_leave',
    weekend: 'weekend_low',
    weekend_low: 'weekend_low',
    weekendlow: 'weekend_low',
  }

  return aliases[raw.toLowerCase()] || raw
}

function normalizeIsoDate(value?: string | null): string | undefined {
  if (!value) return undefined

  const raw = String(value).trim()
  if (!raw) return undefined

  if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) return raw

  const ddmmyyyy = raw.match(/^(\d{1,2})[-/](\d{1,2})[-/](\d{4})$/)
  if (ddmmyyyy) {
    const [, day, month, year] = ddmmyyyy
    return `${year}-${month.padStart(2, '0')}-${day.padStart(2, '0')}`
  }

  const date = new Date(raw)
  if (!Number.isNaN(date.getTime())) {
    return date.toISOString().slice(0, 10)
  }

  return raw
}

function readableError(detail: unknown): string {
  if (!detail) return 'Request failed'
  if (typeof detail === 'string') return detail

  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (typeof item === 'string') return item
        if (item && typeof item === 'object') {
          const typed = item as { msg?: string; loc?: unknown[]; detail?: unknown }
          const loc = Array.isArray(typed.loc) ? typed.loc.join('.') : ''
          const msg = typed.msg || readableError(typed.detail)
          return [loc, msg].filter(Boolean).join(': ')
        }
        return String(item)
      })
      .filter(Boolean)
      .join(' | ')
  }

  if (typeof detail === 'object') {
    const typed = detail as { detail?: unknown; msg?: string }
    if ('detail' in typed) return readableError(typed.detail)
    if ('msg' in typed && typed.msg) return typed.msg
    return JSON.stringify(detail)
  }

  return String(detail)
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const contentType = res.headers.get('content-type') || ''
    let payload: unknown

    if (contentType.includes('application/json')) {
      payload = await res.json().catch(() => ({ detail: res.statusText }))
    } else {
      payload = await res.text().catch(() => res.statusText)
    }

    const detail = (payload as { detail?: unknown })?.detail ?? payload
    throw new Error(readableError(detail))
  }
  return res.json()
}

export const api = {
  health: () => request<HealthResponse>('/api/health'),
  dashboard: (date?: string) =>
    request<DashboardStats>(`/api/analytics/dashboard${date ? `?on_date=${date}` : ''}`),
  students: (search?: string) =>
    request<Student[]>(`/api/students${search ? `?search=${encodeURIComponent(search)}` : ''}`),
  attendance: () => request<Attendance[]>('/api/attendance'),
  leave: () => request<LeaveRecord[]>('/api/leave'),
  menu: () => request<MenuItem[]>('/api/menu'),
  meals: () => request<MealConsumption[]>('/api/meals'),
  predictions: (date?: string) =>
    request<PredictionRecord[]>(`/api/predictions${date ? `?on_date=${date}` : ''}`),
  generatePrediction: (date: string) =>
    request<PredictionResponse>('/api/predictions', {
      method: 'POST',
      body: JSON.stringify({ date: normalizeIsoDate(date) || date }),
    }),
  actualConsumption: (payload: {
    date: string
    meal_type: string
    prepared_quantity: number
    actual_consumption: number
  }) =>
    request('/api/actual-consumption', { method: 'POST', body: JSON.stringify(payload) }),
  demand: () => request<AnalyticsPoint[]>('/api/analytics/demand'),
  wastage: () => request<AnalyticsPoint[]>('/api/analytics/wastage'),
  predictionPerformance: () =>
    request<PredictionPerformance>('/api/analytics/prediction-performance'),
  modelInfo: () => request<ModelInfo>('/api/model/info'),
  featureImportance: () => request<FeatureImportance[]>('/api/model/feature-importance'),
  settings: () => request<Record<string, unknown>>('/api/model/settings'),
  demoScenarios: () => request<DemoScenario[]>('/api/demo/scenarios'),
  demoCalendarDates: () => request<string[]>('/api/demo/calendar-dates'),
  demoCalendarPreview: (date: string) =>
    request<CalendarPreview>(`/api/demo/calendar?on_date=${encodeURIComponent(date)}`),
  demoStatus: (date?: string) =>
    request<DemoSimulationStatus>(`/api/demo/status${date ? `?on_date=${date}` : ''}`),
  applyScenario: (date: string) =>
    request<DemoSimulationResult>('/api/demo/apply-scenario', {
      method: 'POST',
      body: JSON.stringify({ date: normalizeIsoDate(date) || date }),
    }),
  applyAndPredict: (date: string) =>
    request<PredictionResponse>('/api/demo/apply-and-predict', {
      method: 'POST',
      body: JSON.stringify({ date: normalizeIsoDate(date) || date }),
    }),
}

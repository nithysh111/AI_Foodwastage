import type {
  AnalyticsPoint,
  Attendance,
  DashboardStats,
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

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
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
      body: JSON.stringify({ date }),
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
}

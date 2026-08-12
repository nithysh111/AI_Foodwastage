export interface HealthResponse {
  status: string
  database: boolean
  model_loaded: boolean
  model_features: number | null
  demo_mode: boolean
}

export interface Student {
  id: number
  student_id: string
  batch_year?: number
  course?: string
  department?: string
  gender?: string
  hostel_block?: string
  room_number?: string
  join_date?: string
  expected_graduation_date?: string
  hostel_join_date?: string
  hostel_exit_date?: string
  student_status?: string
}

export interface Attendance {
  id: number
  student_id: string
  date: string
  breakfast_presence?: string
  lunch_presence?: string
  dinner_presence?: string
}

export interface LeaveRecord {
  id: number
  leave_id: string
  student_id: string
  leave_type?: string
  start_date: string
  end_date: string
  duration_days?: number
  approval_status: string
}

export interface MenuItem {
  id: number
  date: string
  meal_type: string
  menu_item?: string
  special_menu_flag: boolean
}

export interface MealConsumption {
  id: number
  meal_id?: string
  date: string
  meal_type: string
  eligible_students?: number
  present_students?: number
  actual_consumption?: number
  prepared_quantity?: number
  wastage_quantity?: number
  consumption_rate?: number
  special_menu_flag: boolean
  data_source?: string
}

export interface MealPrediction {
  meal_type: string
  predicted_meals: number
}

export interface PredictionResponse {
  date: string
  predictions: MealPrediction[]
  total_predicted_meals: number
  demo_data_used: boolean
  message?: string
}

export interface PredictionRecord {
  id: number
  prediction_date: string
  meal_type: string
  predicted_meals: number
  model_version?: string
  created_at: string
}

export interface DashboardStats {
  active_hostel_students: number
  expected_meal_attendance: number
  approved_leave: number
  todays_predicted_meals: number
  demo_mode: boolean
}

export interface AnalyticsPoint {
  date: string
  meal_type: string
  value: number
}

export interface ModelInfo {
  model_name?: string
  model_type?: string
  feature_count?: number
  best_iteration?: number
  hyperparameters?: Record<string, unknown>
  validation_metrics?: Record<string, number>
  test_metrics?: Record<string, number>
  training_configuration?: Record<string, unknown>
  model_version?: string
  last_updated?: string
  model_loaded: boolean
  demo_mode: boolean
}

export interface FeatureImportance {
  feature: string
  importance: number
}

export interface PredictionPerformance {
  mae: number | null
  rmse: number | null
  mape: number | null
  by_meal: Record<string, Record<string, number | null>>
  records: Array<{
    date: string
    meal_type: string
    predicted: number | null
    actual: number | null
    absolute_error: number | null
    percentage_error: number | null
    direction: string | null
  }>
}

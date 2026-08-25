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
  predicted_meals: number | null
  expected_presence?: number | null
  error?: string | null
}

export interface PredictionResponse {
  date: string
  predictions: MealPrediction[]
  total_predicted_meals: number
  demo_data_used?: boolean
  message?: string | null
  scenario?: string | null
  scenario_name?: string | null
  total_students?: number | null
  active_hostel_students?: number | null
  debug?: {
    selected_date?: string
    detected_scenario?: string
    total_students?: number
    active_hostel_students?: number
    breakfast_expected_presence?: number
    lunch_expected_presence?: number
    dinner_expected_presence?: number
    model_input_shape?: number[]
    prediction_output_shape?: number[]
  } | null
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
  total_students?: number | null
  students_inside?: number | null
  students_on_leave?: number | null
  breakfast_presence?: number | null
  lunch_presence?: number | null
  dinner_presence?: number | null
  simulated_data?: boolean
  simulation_source?: string | null
  active_scenario?: string | null
}

export interface DemoScenario {
  id: string
  name: string
  description: string
}

export interface CalendarPreview {
  date: string
  day_of_week: number
  day_of_week_name: string
  day_of_month: number
  month: number
  week_of_year: number
  is_weekend: number
  is_holiday: number
  is_festival: number
  is_vacation: number
  is_working_day: number
  semester: string
  scenario: string
  scenario_id: string
  scenario_name: string
  description?: string
  leave_rate?: number
  meal_presence?: Record<string, number>
}

export interface DemoSimulationResult {
  scenario_id: string
  scenario_name: string
  scenario?: string
  date: string
  source: string
  total_students: number
  active_hostel_students: number
  students_inside: number
  students_on_leave: number
  breakfast_presence: number
  lunch_presence: number
  dinner_presence: number
  breakfast_expected_presence?: number
  lunch_expected_presence?: number
  dinner_expected_presence?: number
  simulated_data: boolean
  calendar?: CalendarPreview
  debug?: Record<string, unknown>
}

export interface DemoSimulationStatus {
  simulated_data: boolean
  source?: string | null
  date?: string | null
  total_students?: number | null
  active_hostel_students?: number | null
  students_inside?: number | null
  students_on_leave?: number | null
  breakfast_presence?: number | null
  lunch_presence?: number | null
  dinner_presence?: number | null
  scenario_id?: string | null
  scenario_name?: string | null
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

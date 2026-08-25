from datetime import date, datetime
import datetime as dt
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class HealthResponse(BaseModel):
    status: str
    database: bool
    model_loaded: bool
    model_features: int | None = None
    demo_mode: bool = False


class StudentResponse(BaseModel):
    id: int
    student_id: str
    batch_year: int | None = None
    course: str | None = None
    department: str | None = None
    gender: str | None = None
    hostel_block: str | None = None
    room_number: str | None = None
    join_date: date | None = None
    expected_graduation_date: date | None = None
    hostel_join_date: date | None = None
    hostel_exit_date: date | None = None
    student_status: str | None = None

    model_config = {"from_attributes": True}


class AttendanceResponse(BaseModel):
    id: int
    student_id: str
    date: date
    breakfast_presence: str | None = None
    lunch_presence: str | None = None
    dinner_presence: str | None = None

    model_config = {"from_attributes": True}


class LeaveResponse(BaseModel):
    id: int
    leave_id: str
    student_id: str
    leave_type: str | None = None
    start_date: date
    end_date: date
    duration_days: int | None = None
    approval_status: str

    model_config = {"from_attributes": True}


class MenuResponse(BaseModel):
    id: int
    date: date
    meal_type: str
    menu_item: str | None = None
    special_menu_flag: bool = False

    model_config = {"from_attributes": True}


class MealConsumptionResponse(BaseModel):
    id: int
    meal_id: str | None = None
    date: date
    meal_type: str
    eligible_students: int | None = None
    present_students: int | None = None
    actual_consumption: float | None = None
    prepared_quantity: float | None = None
    wastage_quantity: float | None = None
    consumption_rate: float | None = None
    special_menu_flag: bool = False
    data_source: str | None = None

    model_config = {"from_attributes": True}


class MealPredictionItem(BaseModel):
    meal_type: str
    predicted_meals: int | None = None
    expected_presence: int | None = None
    error: str | None = None


class PredictionRequest(BaseModel):
    date: date


class PredictionResponse(BaseModel):
    date: date
    predictions: list[MealPredictionItem]
    total_predicted_meals: int
    demo_data_used: bool = False
    message: str | None = None
    scenario: str | None = None
    scenario_name: str | None = None
    total_students: int | None = None
    active_hostel_students: int | None = None
    debug: dict[str, Any] | None = None


class PredictionRecordResponse(BaseModel):
    id: int
    prediction_date: date
    meal_type: str
    predicted_meals: float
    model_version: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ActualConsumptionRequest(BaseModel):
    date: date
    meal_type: str
    prepared_quantity: float
    actual_consumption: float

    @field_validator("meal_type")
    @classmethod
    def validate_meal_type(cls, v: str) -> str:
        normalized = v.upper()
        if normalized not in {"BREAKFAST", "LUNCH", "DINNER"}:
            raise ValueError("meal_type must be BREAKFAST, LUNCH, or DINNER")
        return normalized

    @field_validator("prepared_quantity", "actual_consumption")
    @classmethod
    def validate_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Quantity must be non-negative")
        return v


class ActualConsumptionResponse(BaseModel):
    date: date
    meal_type: str
    prepared_quantity: float
    actual_consumption: float
    wastage_quantity: float
    predicted_meals: float | None = None
    absolute_error: float | None = None
    percentage_error: float | None = None
    prediction_direction: str | None = None


class DashboardStats(BaseModel):
    active_hostel_students: int
    expected_meal_attendance: int
    approved_leave: int
    todays_predicted_meals: int
    demo_mode: bool
    total_students: int | None = None
    students_inside: int | None = None
    students_on_leave: int | None = None
    breakfast_presence: int | None = None
    lunch_presence: int | None = None
    dinner_presence: int | None = None
    simulated_data: bool = False
    simulation_source: str | None = None
    active_scenario: str | None = None


class FeatureImportanceItem(BaseModel):
    feature: str
    importance: float


class ModelInfoResponse(BaseModel):
    model_name: str | None = None
    model_type: str | None = None
    feature_count: int | None = None
    best_iteration: int | None = None
    hyperparameters: dict[str, Any] | None = None
    validation_metrics: dict[str, Any] | None = None
    test_metrics: dict[str, Any] | None = None
    training_configuration: dict[str, Any] | None = None
    model_version: str | None = None
    last_updated: str | None = None
    model_loaded: bool = False
    demo_mode: bool = False


class AnalyticsDemandPoint(BaseModel):
    date: str
    meal_type: str
    value: float


class PredictionPerformanceItem(BaseModel):
    date: str
    meal_type: str
    predicted: float | None
    actual: float | None
    absolute_error: float | None
    percentage_error: float | None
    direction: str | None


class ApplyScenarioRequest(BaseModel):
    date: dt.date
    scenario_id: str | None = None


class DemoScenarioInfo(BaseModel):
    id: str
    name: str
    description: str


class DemoSimulationStatus(BaseModel):
    simulated_data: bool = False
    source: str | None = None
    date: str | None = None
    total_students: int | None = None
    active_hostel_students: int | None = None
    students_inside: int | None = None
    students_on_leave: int | None = None
    breakfast_presence: int | None = None
    lunch_presence: int | None = None
    dinner_presence: int | None = None
    scenario_id: str | None = None
    scenario_name: str | None = None


class PredictionPerformanceSummary(BaseModel):
    mae: float | None
    rmse: float | None
    mape: float | None
    by_meal: dict[str, dict[str, float | None]]
    records: list[PredictionPerformanceItem]

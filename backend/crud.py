from datetime import date

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

import models


def get_students(db: Session, skip: int = 0, limit: int = 500, search: str | None = None):
    query = db.query(models.Student)
    if search:
        term = f"%{search.lower()}%"
        query = query.filter(
            or_(
                func.lower(models.Student.student_id).like(term),
                func.lower(models.Student.department).like(term),
                func.lower(models.Student.course).like(term),
                func.lower(models.Student.hostel_block).like(term),
            )
        )
    return query.offset(skip).limit(limit).all()


def count_active_students(db: Session, on_date: date) -> int:
    return (
        db.query(models.Student)
        .filter(
            models.Student.hostel_join_date <= on_date,
            (models.Student.hostel_exit_date.is_(None)) | (models.Student.hostel_exit_date >= on_date),
        )
        .count()
    )


def get_attendance(db: Session, skip: int = 0, limit: int = 500, on_date: date | None = None):
    query = db.query(models.Attendance)
    if on_date:
        query = query.filter(models.Attendance.date == on_date)
    return query.order_by(models.Attendance.date.desc()).offset(skip).limit(limit).all()


def get_leave_records(db: Session, skip: int = 0, limit: int = 500, status: str | None = None):
    query = db.query(models.LeaveRecord)
    if status:
        query = query.filter(models.LeaveRecord.approval_status == status.upper())
    return query.order_by(models.LeaveRecord.start_date.desc()).offset(skip).limit(limit).all()


def count_approved_leave_on_date(db: Session, on_date: date) -> int:
    return (
        db.query(models.LeaveRecord)
        .filter(
            models.LeaveRecord.approval_status == "APPROVED",
            models.LeaveRecord.start_date <= on_date,
            models.LeaveRecord.end_date >= on_date,
        )
        .count()
    )


def get_menu(db: Session, skip: int = 0, limit: int = 500):
    return db.query(models.MenuItem).order_by(models.MenuItem.date.desc()).offset(skip).limit(limit).all()


def get_meals(db: Session, skip: int = 0, limit: int = 500):
    return db.query(models.MealConsumption).order_by(models.MealConsumption.date.desc()).offset(skip).limit(limit).all()


def get_meal_history(db: Session, before_date: date, meal_type: str, limit: int = 30):
    return (
        db.query(models.MealConsumption)
        .filter(
            models.MealConsumption.date < before_date,
            models.MealConsumption.meal_type == meal_type,
        )
        .order_by(models.MealConsumption.date.desc())
        .limit(limit)
        .all()
    )


def upsert_prediction(db: Session, prediction_date: date, meal_type: str, predicted_meals: float, model_version: str):
    existing = (
        db.query(models.Prediction)
        .filter(
            models.Prediction.prediction_date == prediction_date,
            models.Prediction.meal_type == meal_type,
        )
        .first()
    )
    if existing:
        existing.predicted_meals = predicted_meals
        existing.model_version = model_version
        record = existing
    else:
        record = models.Prediction(
            prediction_date=prediction_date,
            meal_type=meal_type,
            predicted_meals=predicted_meals,
            model_version=model_version,
        )
        db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_predictions(db: Session, skip: int = 0, limit: int = 100, on_date: date | None = None):
    query = db.query(models.Prediction)
    if on_date:
        query = query.filter(models.Prediction.prediction_date == on_date)
    return query.order_by(models.Prediction.prediction_date.desc()).offset(skip).limit(limit).all()


def get_prediction_for_date_meal(db: Session, on_date: date, meal_type: str):
    return (
        db.query(models.Prediction)
        .filter(
            models.Prediction.prediction_date == on_date,
            models.Prediction.meal_type == meal_type,
        )
        .first()
    )


def create_actual_consumption(
    db: Session,
    on_date: date,
    meal_type: str,
    prepared_quantity: float,
    actual_consumption: float,
    predicted_meals: float | None,
):
    if prepared_quantity < actual_consumption:
        raise ValueError("prepared_quantity must be greater than or equal to actual_consumption")

    wastage = prepared_quantity - actual_consumption
    absolute_error = None
    percentage_error = None
    direction = None

    if predicted_meals is not None:
        absolute_error = abs(predicted_meals - actual_consumption)
        if actual_consumption > 0:
            percentage_error = (absolute_error / actual_consumption) * 100
        if predicted_meals > actual_consumption:
            direction = "overprediction"
        elif predicted_meals < actual_consumption:
            direction = "underprediction"
        else:
            direction = "exact"

    meal = (
        db.query(models.MealConsumption)
        .filter(models.MealConsumption.date == on_date, models.MealConsumption.meal_type == meal_type)
        .first()
    )
    if meal:
        meal.prepared_quantity = prepared_quantity
        meal.actual_consumption = actual_consumption
        meal.wastage_quantity = wastage
        if actual_consumption > 0 and meal.present_students:
            meal.consumption_rate = actual_consumption / meal.present_students
    else:
        meal = models.MealConsumption(
            date=on_date,
            meal_type=meal_type,
            prepared_quantity=prepared_quantity,
            actual_consumption=actual_consumption,
            wastage_quantity=wastage,
            data_source="manual_entry",
        )
        db.add(meal)

    actual = (
        db.query(models.PredictionActual)
        .filter(models.PredictionActual.date == on_date, models.PredictionActual.meal_type == meal_type)
        .first()
    )
    if actual:
        actual.prepared_quantity = prepared_quantity
        actual.actual_consumption = actual_consumption
        actual.wastage_quantity = wastage
        actual.predicted_meals = predicted_meals
        actual.absolute_error = absolute_error
        actual.percentage_error = percentage_error
        actual.prediction_direction = direction
        record = actual
    else:
        record = models.PredictionActual(
            date=on_date,
            meal_type=meal_type,
            prepared_quantity=prepared_quantity,
            actual_consumption=actual_consumption,
            wastage_quantity=wastage,
            predicted_meals=predicted_meals,
            absolute_error=absolute_error,
            percentage_error=percentage_error,
            prediction_direction=direction,
        )
        db.add(record)

    db.commit()
    db.refresh(record)
    return record

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    batch_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    course: Mapped[str | None] = mapped_column(String(100), nullable=True)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)
    hostel_block: Mapped[str | None] = mapped_column(String(50), nullable=True)
    room_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    join_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expected_graduation_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    hostel_join_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    hostel_exit_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    student_status: Mapped[str | None] = mapped_column(String(50), nullable=True)


class Attendance(Base):
    __tablename__ = "attendance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[str] = mapped_column(String(50), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    breakfast_presence: Mapped[str | None] = mapped_column(String(20), nullable=True)
    lunch_presence: Mapped[str | None] = mapped_column(String(20), nullable=True)
    dinner_presence: Mapped[str | None] = mapped_column(String(20), nullable=True)

    __table_args__ = (
        UniqueConstraint("student_id", "date", name="uq_attendance_student_date"),
        Index("ix_attendance_date_student", "date", "student_id"),
    )


class LeaveRecord(Base):
    __tablename__ = "leave_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    leave_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    student_id: Mapped[str] = mapped_column(String(50), index=True)
    leave_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, index=True)
    end_date: Mapped[date] = mapped_column(Date, index=True)
    duration_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    approval_status: Mapped[str] = mapped_column(String(30), default="PENDING")


class CalendarEvent(Base):
    __tablename__ = "calendar"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    event_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    event_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_holiday: Mapped[bool] = mapped_column(Boolean, default=False)


class AcademicSchedule(Base):
    __tablename__ = "academic_schedule"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    event_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    event_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)


class MenuItem(Base):
    __tablename__ = "menu"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    meal_type: Mapped[str] = mapped_column(String(20), index=True)
    menu_item: Mapped[str | None] = mapped_column(Text, nullable=True)
    special_menu_flag: Mapped[bool] = mapped_column(Boolean, default=False)

    __table_args__ = (
        UniqueConstraint("date", "meal_type", name="uq_menu_date_meal"),
        Index("ix_menu_date_meal", "date", "meal_type"),
    )


class MealConsumption(Base):
    __tablename__ = "meal_consumption"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    meal_id: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    meal_type: Mapped[str] = mapped_column(String(20), index=True)
    eligible_students: Mapped[int | None] = mapped_column(Integer, nullable=True)
    present_students: Mapped[int | None] = mapped_column(Integer, nullable=True)
    actual_consumption: Mapped[float | None] = mapped_column(Float, nullable=True)
    prepared_quantity: Mapped[float | None] = mapped_column(Float, nullable=True)
    wastage_quantity: Mapped[float | None] = mapped_column(Float, nullable=True)
    consumption_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    special_menu_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    data_source: Mapped[str | None] = mapped_column(String(50), nullable=True)

    __table_args__ = (
        UniqueConstraint("date", "meal_type", name="uq_meal_date_type"),
        Index("ix_meal_date_type", "date", "meal_type"),
    )


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    prediction_date: Mapped[date] = mapped_column(Date, index=True)
    meal_type: Mapped[str] = mapped_column(String(20), index=True)
    predicted_meals: Mapped[float] = mapped_column(Float)
    model_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("prediction_date", "meal_type", name="uq_prediction_date_meal"),
        Index("ix_prediction_date_meal", "prediction_date", "meal_type"),
    )


class PredictionActual(Base):
    __tablename__ = "prediction_actuals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    meal_type: Mapped[str] = mapped_column(String(20), index=True)
    predicted_meals: Mapped[float | None] = mapped_column(Float, nullable=True)
    actual_consumption: Mapped[float] = mapped_column(Float)
    prepared_quantity: Mapped[float] = mapped_column(Float)
    wastage_quantity: Mapped[float] = mapped_column(Float)
    absolute_error: Mapped[float | None] = mapped_column(Float, nullable=True)
    percentage_error: Mapped[float | None] = mapped_column(Float, nullable=True)
    prediction_direction: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("date", "meal_type", name="uq_actual_date_meal"),
        Index("ix_actual_date_meal", "date", "meal_type"),
    )


class ModelMetadataRecord(Base):
    __tablename__ = "model_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    feature_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    best_iteration: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metrics_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_updated: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

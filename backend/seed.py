"""
Seed the local database from CSV files in data/ or model/model_ready_dataset.csv.

Does not fabricate student-level records when raw datasets are unavailable.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

import models
from config import DATA_DIR, DEMO_MODE, METRICS_FILE, MODEL_READY_DATASET
from database import Base, SessionLocal, engine
from ml.model_metadata import load_metrics


def _read_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path)


def _parse_date(value):
    if pd.isna(value):
        return None
    return pd.to_datetime(value).date()


def seed_students(db: Session) -> int:
    path = DATA_DIR / "student_master.csv"
    df = _read_csv(path)
    if df is None:
        return 0

    count = 0
    for _, row in df.iterrows():
        existing = db.query(models.Student).filter(models.Student.student_id == str(row["student_id"])).first()
        if existing:
            continue
        db.add(
            models.Student(
                student_id=str(row["student_id"]),
                batch_year=int(row["batch_year"]) if pd.notna(row.get("batch_year")) else None,
                course=row.get("course"),
                department=row.get("department"),
                gender=row.get("gender"),
                hostel_block=row.get("hostel_block"),
                room_number=str(row.get("room_number")) if pd.notna(row.get("room_number")) else None,
                join_date=_parse_date(row.get("join_date")),
                expected_graduation_date=_parse_date(row.get("expected_graduation_date")),
                hostel_join_date=_parse_date(row.get("hostel_join_date")),
                hostel_exit_date=_parse_date(row.get("hostel_exit_date")),
                student_status=row.get("student_status"),
            )
        )
        count += 1
    db.commit()
    return count


def seed_attendance(db: Session) -> int:
    path = DATA_DIR / "attendance.csv"
    df = _read_csv(path)
    if df is None:
        return 0

    count = 0
    for _, row in df.iterrows():
        sid = str(row["student_id"])
        on_date = _parse_date(row["date"])
        existing = (
            db.query(models.Attendance)
            .filter(models.Attendance.student_id == sid, models.Attendance.date == on_date)
            .first()
        )
        if existing:
            continue
        db.add(
            models.Attendance(
                student_id=sid,
                date=on_date,
                breakfast_presence=row.get("breakfast_presence"),
                lunch_presence=row.get("lunch_presence"),
                dinner_presence=row.get("dinner_presence"),
            )
        )
        count += 1
    db.commit()
    return count


def seed_leave(db: Session) -> int:
    path = DATA_DIR / "leave.csv"
    df = _read_csv(path)
    if df is None:
        return 0

    count = 0
    for _, row in df.iterrows():
        lid = str(row["leave_id"])
        if db.query(models.LeaveRecord).filter(models.LeaveRecord.leave_id == lid).first():
            continue
        db.add(
            models.LeaveRecord(
                leave_id=lid,
                student_id=str(row["student_id"]),
                leave_type=row.get("leave_type"),
                start_date=_parse_date(row["start_date"]),
                end_date=_parse_date(row["end_date"]),
                duration_days=int(row["duration_days"]) if pd.notna(row.get("duration_days")) else None,
                approval_status=str(row.get("approval_status", "PENDING")).upper(),
            )
        )
        count += 1
    db.commit()
    return count


def seed_menu(db: Session) -> int:
    path = DATA_DIR / "menu.csv"
    df = _read_csv(path)
    if df is None:
        return 0

    count = 0
    for _, row in df.iterrows():
        on_date = _parse_date(row["date"])
        meal_type = str(row["meal_type"]).upper()
        existing = (
            db.query(models.MenuItem)
            .filter(models.MenuItem.date == on_date, models.MenuItem.meal_type == meal_type)
            .first()
        )
        if existing:
            continue
        db.add(
            models.MenuItem(
                date=on_date,
                meal_type=meal_type,
                menu_item=row.get("menu_item"),
                special_menu_flag=bool(row.get("special_menu_flag", False)),
            )
        )
        count += 1
    db.commit()
    return count


def seed_meals_from_csv(db: Session, path: Path, source: str) -> int:
    df = _read_csv(path)
    if df is None:
        return 0

    count = 0
    for _, row in df.iterrows():
        on_date = _parse_date(row.get("date"))
        meal_type = str(row.get("meal_type", "")).upper()
        if not on_date or meal_type not in {"BREAKFAST", "LUNCH", "DINNER"}:
            continue

        existing = (
            db.query(models.MealConsumption)
            .filter(models.MealConsumption.date == on_date, models.MealConsumption.meal_type == meal_type)
            .first()
        )
        if existing:
            continue

        actual = row.get("actual_consumption")
        if pd.isna(actual) and "target" in row:
            actual = row.get("target")

        db.add(
            models.MealConsumption(
                meal_id=str(row.get("meal_id")) if pd.notna(row.get("meal_id")) else None,
                date=on_date,
                meal_type=meal_type,
                eligible_students=int(row["eligible_students"]) if pd.notna(row.get("eligible_students")) else None,
                present_students=int(row["present_students"]) if pd.notna(row.get("present_students")) else None,
                actual_consumption=float(actual) if pd.notna(actual) else None,
                prepared_quantity=float(row["prepared_quantity"]) if pd.notna(row.get("prepared_quantity")) else None,
                wastage_quantity=float(row["wastage_quantity"]) if pd.notna(row.get("wastage_quantity")) else None,
                consumption_rate=float(row["consumption_rate"]) if pd.notna(row.get("consumption_rate")) else None,
                special_menu_flag=bool(row.get("special_menu_flag", False)),
                data_source=source,
            )
        )
        count += 1
    db.commit()
    return count


def seed_model_metadata(db: Session) -> int:
    metrics = load_metrics()
    if not metrics:
        return 0

    existing = db.query(models.ModelMetadataRecord).first()
    payload = json.dumps(metrics)
    if existing:
        existing.metrics_json = payload
        existing.last_updated = datetime.utcnow()
    else:
        db.add(
            models.ModelMetadataRecord(
                model_name=metrics.get("model_name"),
                model_type=metrics.get("model_type"),
                model_version=metrics.get("model_version"),
                feature_count=metrics.get("number_of_features"),
                best_iteration=metrics.get("best_iteration"),
                metrics_json=payload,
            )
        )
    db.commit()
    return 1


def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    summary = {}

    try:
        summary["students"] = seed_students(db)
        summary["attendance"] = seed_attendance(db)
        summary["leave"] = seed_leave(db)
        summary["menu"] = seed_menu(db)
        summary["meal_consumption_raw"] = seed_meals_from_csv(db, DATA_DIR / "meal_consumption.csv", "raw_csv")
        summary["meal_consumption_demo"] = seed_meals_from_csv(db, MODEL_READY_DATASET, "demo_dataset")
        summary["model_metadata"] = seed_model_metadata(db)
    finally:
        db.close()

    print("Seed complete:")
    for key, value in summary.items():
        print(f"  {key}: {value} records")
    if DEMO_MODE:
        print("  demo_mode: ENABLED — historical data may be sourced from model_ready_dataset.csv")


if __name__ == "__main__":
    run_seed()

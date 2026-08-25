"""Calendar-driven demo simulator using calendar_raw.csv and student_master."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Any

from sqlalchemy.orm import Session

import crud
import models
from calendar_service import detect_scenario, get_calendar_df, get_calendar_row, load_calendar

DEMO_PREFIX = "DEMO-"
RANDOM_SEED = 42

_simulated_dates: set[str] = set()
_last_applied: dict[str, dict[str, Any]] = {}

# Fixed, configurable scenario rates (reproducible with RANDOM_SEED)
SCENARIO_RATES: dict[str, dict[str, Any]] = {
    "NORMAL WORKING DAY": {
        "leave_rate": 0.05,
        "meal_presence": {"BREAKFAST": 0.85, "LUNCH": 0.90, "DINNER": 0.88},
        "description": "Typical working day with higher normal meal attendance.",
    },
    "WEEKEND": {
        "leave_rate": 0.10,
        "meal_presence": {"BREAKFAST": 0.40, "LUNCH": 0.35, "DINNER": 0.45},
        "description": "Weekend pattern with reduced student presence and lower demand.",
    },
    "HOLIDAY": {
        "leave_rate": 0.15,
        "meal_presence": {"BREAKFAST": 0.55, "LUNCH": 0.50, "DINNER": 0.52},
        "description": "Holiday with reduced hostel meal participation.",
    },
    "FESTIVAL": {
        "leave_rate": 0.20,
        "meal_presence": {"BREAKFAST": 0.50, "LUNCH": 0.55, "DINNER": 0.48},
        "description": "Festival day with variable/reduced meal participation.",
    },
    "VACATION": {
        "leave_rate": 0.35,
        "meal_presence": {"BREAKFAST": 0.25, "LUNCH": 0.22, "DINNER": 0.28},
        "description": "Vacation period with significantly reduced hostel presence.",
    },
    "OTHER": {
        "leave_rate": 0.12,
        "meal_presence": {"BREAKFAST": 0.60, "LUNCH": 0.55, "DINNER": 0.58},
        "description": "Other calendar condition with moderate attendance.",
    },
}


def list_scenarios() -> list[dict[str, Any]]:
    """Return calendar-derived scenario types (not manually invented dates)."""
    load_calendar()
    return [
        {
            "id": key.lower().replace(" ", "_"),
            "name": key,
            "description": cfg["description"],
        }
        for key, cfg in SCENARIO_RATES.items()
    ]


def list_calendar_dates() -> list[str]:
    load_calendar()
    return [d.isoformat() for d in get_calendar_df()["date"].tolist()]


def preview_date(on_date: date) -> dict[str, Any]:
    """Return calendar row and detected scenario for a date."""
    calendar = get_calendar_row(on_date)
    scenario = calendar["scenario"]
    rates = SCENARIO_RATES.get(scenario, SCENARIO_RATES["OTHER"])
    return {
        **calendar,
        "description": rates["description"],
        "leave_rate": rates["leave_rate"],
        "meal_presence": rates["meal_presence"],
    }


def has_simulated_data(db: Session, on_date: date) -> bool:
    return on_date.isoformat() in _simulated_dates


def _clear_demo_data(db: Session, on_date: date) -> None:
    db.query(models.Attendance).filter(models.Attendance.date == on_date).delete(
        synchronize_session=False
    )
    db.query(models.LeaveRecord).filter(
        models.LeaveRecord.leave_id.like(f"{DEMO_PREFIX}LEAVE-%"),
        models.LeaveRecord.start_date == on_date,
    ).delete(synchronize_session=False)
    db.commit()
    _simulated_dates.discard(on_date.isoformat())
    _last_applied.pop(on_date.isoformat(), None)


def _get_all_students(db: Session) -> list[models.Student]:
    return (
        db.query(models.Student)
        .filter(~models.Student.student_id.like(f"{DEMO_PREFIX}%"))
        .all()
    )


def _active_students_for_date(db: Session, on_date: date) -> list[models.Student]:
    students = _get_all_students(db)
    active = []
    for student in students:
        join = student.hostel_join_date
        exit_ = student.hostel_exit_date
        if join and join > on_date:
            continue
        if exit_ and exit_ < on_date:
            continue
        if student.student_status == "INACTIVE":
            continue
        active.append(student)
    return active


def _presence_value(is_present: bool) -> str:
    return "PRESENT" if is_present else "OUTSIDE"


def apply_scenario(db: Session, on_date: date | None = None, scenario_id: str | None = None) -> dict[str, Any]:
    """Apply calendar-driven scenario for the selected date."""
    if on_date is None:
        raise ValueError("date is required and must exist in calendar_raw.csv")

    calendar = get_calendar_row(on_date)
    scenario = calendar["scenario"]
    rates = SCENARIO_RATES.get(scenario, SCENARIO_RATES["OTHER"])

    all_students = _get_all_students(db)
    if not all_students:
        raise ValueError(
            "No students found in database. Run demo_seed.py or seed student_master.csv first."
        )

    active_students = _active_students_for_date(db, on_date)
    if not active_students:
        raise ValueError(f"No active hostel students found for {on_date.isoformat()}.")

    _clear_demo_data(db, on_date)

    leave_count = int(round(len(active_students) * rates["leave_rate"]))
    rng = random.Random(RANDOM_SEED + hash(on_date.isoformat()))
    leave_ids = set(
        rng.sample(
            [s.student_id for s in active_students],
            min(leave_count, len(active_students)),
        )
    )
    inside_students = [s for s in active_students if s.student_id not in leave_ids]

    attendance_rows: list[dict[str, Any]] = []
    leave_rows: list[dict[str, Any]] = []

    for student in active_students:
        on_leave = student.student_id in leave_ids
        if on_leave:
            leave_rows.append(
                {
                    "leave_id": f"{DEMO_PREFIX}LEAVE-{student.student_id}-{on_date}",
                    "student_id": student.student_id,
                    "leave_type": "HOME",
                    "start_date": on_date,
                    "end_date": on_date + timedelta(days=2),
                    "duration_days": 3,
                    "approval_status": "APPROVED",
                }
            )
            breakfast = lunch = dinner = "OUTSIDE"
        else:
            student_rng = random.Random(RANDOM_SEED + hash(student.student_id + str(on_date)))
            meal_rates = rates["meal_presence"]
            breakfast = _presence_value(student_rng.random() < meal_rates["BREAKFAST"])
            lunch = _presence_value(student_rng.random() < meal_rates["LUNCH"])
            dinner = _presence_value(student_rng.random() < meal_rates["DINNER"])

        attendance_rows.append(
            {
                "student_id": student.student_id,
                "date": on_date,
                "breakfast_presence": breakfast,
                "lunch_presence": lunch,
                "dinner_presence": dinner,
            }
        )

    if leave_rows:
        db.bulk_insert_mappings(models.LeaveRecord, leave_rows, render_nulls=True)
    if attendance_rows:
        db.bulk_insert_mappings(models.Attendance, attendance_rows, render_nulls=True)
    db.commit()

    def count_present(field: str) -> int:
        return sum(1 for r in attendance_rows if r[field] == "PRESENT")

    breakfast_present = count_present("breakfast_presence")
    lunch_present = count_present("lunch_presence")
    dinner_present = count_present("dinner_presence")

    result = {
        "scenario_id": calendar["scenario_id"],
        "scenario_name": scenario,
        "scenario": scenario,
        "date": on_date.isoformat(),
        "source": "DEMO",
        "calendar": calendar,
        "total_students": len(all_students),
        "active_hostel_students": len(active_students),
        "students_inside": len(inside_students),
        "students_on_leave": leave_count,
        "breakfast_presence": breakfast_present,
        "lunch_presence": lunch_present,
        "dinner_presence": dinner_present,
        "breakfast_expected_presence": breakfast_present,
        "lunch_expected_presence": lunch_present,
        "dinner_expected_presence": dinner_present,
        "simulated_data": True,
        "debug": {
            "selected_date": on_date.isoformat(),
            "detected_scenario": scenario,
            "total_students": len(all_students),
            "active_hostel_students": len(active_students),
            "breakfast_expected_presence": breakfast_present,
            "lunch_expected_presence": lunch_present,
            "dinner_expected_presence": dinner_present,
        },
    }
    _simulated_dates.add(on_date.isoformat())
    _last_applied[on_date.isoformat()] = result
    return result


def get_simulation_status(db: Session, on_date: date | None = None) -> dict[str, Any] | None:
    if on_date is None:
        return None

    key = on_date.isoformat()
    if key in _last_applied:
        return _last_applied[key]

    if not has_simulated_data(db, on_date):
        return None

    rows = db.query(models.Attendance).filter(models.Attendance.date == on_date).all()
    if not rows:
        return None

    leave = crud.count_approved_leave_on_date(db, on_date)
    all_students = _get_all_students(db)
    active = _active_students_for_date(db, on_date)

    def count_present(field: str) -> int:
        return sum(1 for r in rows if getattr(r, field) == "PRESENT")

    try:
        calendar = get_calendar_row(on_date)
        scenario = calendar["scenario"]
    except ValueError:
        calendar = {}
        scenario = "UNKNOWN"

    return {
        "date": key,
        "source": "DEMO",
        "scenario_id": calendar.get("scenario_id"),
        "scenario_name": scenario,
        "scenario": scenario,
        "calendar": calendar,
        "total_students": len(all_students),
        "active_hostel_students": len(active),
        "students_on_leave": leave,
        "breakfast_presence": count_present("breakfast_presence"),
        "lunch_presence": count_present("lunch_presence"),
        "dinner_presence": count_present("dinner_presence"),
        "simulated_data": True,
    }

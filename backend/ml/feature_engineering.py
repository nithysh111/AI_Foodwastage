"""Build the 25-feature prediction vector from database or demo dataset."""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
from sqlalchemy.orm import Session

import crud
import models
from config import DEMO_MODE, MEAL_TYPE_ENCODING, MODEL_READY_DATASET


class InsufficientDataError(Exception):
    pass


_demo_cache: pd.DataFrame | None = None


def _load_demo_dataset() -> pd.DataFrame:
    global _demo_cache
    if _demo_cache is not None:
        return _demo_cache

    if not MODEL_READY_DATASET.exists():
        raise InsufficientDataError(
            "Insufficient data for prediction. Historical meal data and model_ready_dataset.csv are unavailable."
        )

    df = pd.read_csv(MODEL_READY_DATASET)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"]).dt.date
    _demo_cache = df
    return df


def _active_students_from_meals(db: Session, on_date: date) -> int:
    students = crud.count_active_students(db, on_date)
    if students > 0:
        return students

    record = (
        db.query(models.MealConsumption)
        .filter(
            models.MealConsumption.date <= on_date,
            models.MealConsumption.eligible_students.isnot(None),
        )
        .order_by(models.MealConsumption.date.desc())
        .first()
    )
    return int(record.eligible_students) if record and record.eligible_students else 0


def _present_students_from_meals(db: Session, on_date: date, meal_type: str) -> int:
    present = _count_present_students(db, on_date, meal_type)
    if present > 0:
        return present

    same_day = (
        db.query(models.MealConsumption)
        .filter(
            models.MealConsumption.date == on_date,
            models.MealConsumption.meal_type == meal_type.upper(),
            models.MealConsumption.present_students.isnot(None),
        )
        .first()
    )
    if same_day and same_day.present_students:
        return int(same_day.present_students)

    record = (
        db.query(models.MealConsumption)
        .filter(
            models.MealConsumption.date <= on_date,
            models.MealConsumption.meal_type == meal_type.upper(),
            models.MealConsumption.present_students.isnot(None),
        )
        .order_by(models.MealConsumption.date.desc())
        .first()
    )
    return int(record.present_students) if record and record.present_students else 0


def _approved_leave_from_meals_or_db(db: Session, on_date: date) -> int:
    leave = crud.count_approved_leave_on_date(db, on_date)
    if leave > 0:
        return leave

    record = (
        db.query(models.MealConsumption)
        .filter(models.MealConsumption.date <= on_date)
        .order_by(models.MealConsumption.date.desc())
        .first()
    )
    if record:
        demo_row = _demo_row_for_date_meal(on_date, record.meal_type)
        if demo_row is not None and pd.notna(demo_row.get("approved_leave_students")):
            return int(demo_row["approved_leave_students"])
    return 0


def _demo_row_for_date_meal(on_date: date, meal_type: str) -> pd.Series | None:
    if not MODEL_READY_DATASET.exists():
        return None
    df = _load_demo_dataset()
    subset = df[(df["date"] == on_date) & (df["meal_type"].str.upper() == meal_type.upper())]
    if subset.empty:
        return None
    return subset.iloc[0]


def _academic_events(db: Session, on_date: date) -> int:
    count = (
        db.query(models.AcademicSchedule).filter(models.AcademicSchedule.date == on_date).count()
        + db.query(models.CalendarEvent).filter(models.CalendarEvent.date == on_date).count()
    )
    if count > 0:
        return count

    demo_row = _demo_row_for_date_meal(on_date, "LUNCH")
    if demo_row is not None and pd.notna(demo_row.get("academic_event_count")):
        return int(demo_row["academic_event_count"])
    return 0


def _meal_presence_column(meal_type: str) -> str:
    mapping = {
        "BREAKFAST": "breakfast_presence",
        "LUNCH": "lunch_presence",
        "DINNER": "dinner_presence",
    }
    return mapping[meal_type.upper()]


def _count_present_students(db: Session, on_date: date, meal_type: str) -> int:
    col = _meal_presence_column(meal_type)
    records = db.query(models.Attendance).filter(models.Attendance.date == on_date).all()
    if not records:
        return 0

    present = 0
    for row in records:
        value = getattr(row, col, None)
        if value and str(value).upper() in {"PRESENT", "IN", "YES", "1"}:
            present += 1
    return present


def _get_consumption_series(db: Session, before_date: date, meal_type: str) -> pd.Series:
    history = crud.get_meal_history(db, before_date, meal_type, limit=30)
    if not history:
        return pd.Series(dtype=float)

    rows = []
    for item in reversed(history):
        if item.actual_consumption is not None:
            rows.append({"date": item.date, "value": float(item.actual_consumption)})
    if not rows:
        return pd.Series(dtype=float)

    df = pd.DataFrame(rows).sort_values("date")
    return df.set_index("date")["value"]


def _compute_lag_rolling_features(series: pd.Series, target_date: date) -> dict[str, float]:
    if series.empty:
        raise InsufficientDataError(
            f"Insufficient historical meal consumption data before {target_date} for lag/rolling features."
        )

    full_index = pd.date_range(series.index.min(), target_date - timedelta(days=1), freq="D")
    aligned = series.reindex(full_index, method=None)

    values = aligned.dropna()
    if values.empty:
        raise InsufficientDataError("Insufficient non-null historical consumption values for feature engineering.")

    last_values = values.tolist()

    def lag(n: int) -> float:
        if len(last_values) < n:
            raise InsufficientDataError(f"Need at least {n} historical points for lag_{n}.")
        return float(last_values[-n])

    def rolling_mean(n: int) -> float:
        if len(last_values) < n:
            raise InsufficientDataError(f"Need at least {n} historical points for rolling_mean_{n}.")
        return float(pd.Series(last_values[-n:]).mean())

    trend_7 = float(pd.Series(last_values[-7:]).diff().mean()) if len(last_values) >= 7 else 0.0

    return {
        "lag_1": lag(1),
        "lag_7": lag(7) if len(last_values) >= 7 else lag(1),
        "lag_14": lag(14) if len(last_values) >= 14 else lag(min(7, len(last_values))),
        "rolling_mean_3": rolling_mean(3),
        "rolling_mean_7": rolling_mean(7) if len(last_values) >= 7 else rolling_mean(3),
        "rolling_mean_14": rolling_mean(14) if len(last_values) >= 14 else rolling_mean(min(7, len(last_values))),
        "consumption_trend_7": trend_7,
    }


def _wastage_features(db: Session, before_date: date, meal_type: str) -> dict[str, float]:
    history = crud.get_meal_history(db, before_date, meal_type, limit=14)
    wastage = [h.wastage_quantity for h in reversed(history) if h.wastage_quantity is not None]
    if not wastage:
        return {"wastage_lag_1": 0.0, "wastage_rolling_mean_7": 0.0}

    return {
        "wastage_lag_1": float(wastage[-1]),
        "wastage_rolling_mean_7": float(pd.Series(wastage[-7:]).mean()) if len(wastage) >= 1 else 0.0,
    }


def _consumption_rate_features(db: Session, before_date: date, meal_type: str) -> dict[str, float]:
    history = crud.get_meal_history(db, before_date, meal_type, limit=14)
    rates = [h.consumption_rate for h in reversed(history) if h.consumption_rate is not None]
    if not rates:
        return {"consumption_rate_lag_1": 0.0, "consumption_rate_rolling_7": 0.0}

    return {
        "consumption_rate_lag_1": float(rates[-1]),
        "consumption_rate_rolling_7": float(pd.Series(rates[-7:]).mean()) if len(rates) >= 1 else 0.0,
    }


def _calendar_features(on_date: date) -> dict[str, float | int]:
    try:
        from calendar_service import calendar_features_for_date

        return calendar_features_for_date(on_date)
    except (ValueError, FileNotFoundError):
        dt = pd.Timestamp(on_date)
        return {
            "year": on_date.year,
            "month": on_date.month,
            "day": on_date.day,
            "day_of_week": on_date.weekday(),
            "week_of_year": int(dt.isocalendar().week),
            "day_of_year": int(dt.dayofyear),
            "is_weekend": 1 if on_date.weekday() >= 5 else 0,
        }


def build_features_from_db(db: Session, on_date: date, meal_type: str) -> dict[str, float | int]:
    meal_type = meal_type.upper()
    active = _active_students_from_meals(db, on_date)
    if active == 0:
        raise InsufficientDataError("No active hostel students found for the selected date.")

    present = _present_students_from_meals(db, on_date, meal_type)
    approved_leave = _approved_leave_from_meals_or_db(db, on_date)
    presence_rate = present / active if active else 0.0
    leave_rate = approved_leave / active if active else 0.0
    academic_events = _academic_events(db, on_date)

    series = _get_consumption_series(db, on_date, meal_type)
    lag_roll = _compute_lag_rolling_features(series, on_date)
    wastage = _wastage_features(db, on_date, meal_type)
    rate = _consumption_rate_features(db, on_date, meal_type)

    features = {
        **_calendar_features(on_date),
        "meal_type_encoded": MEAL_TYPE_ENCODING[meal_type],
        "active_hostel_students": active,
        "students_present_from_attendance": present,
        "approved_leave_students": approved_leave,
        "presence_rate": presence_rate,
        "leave_rate": leave_rate,
        "academic_event_count": academic_events,
        **lag_roll,
        **wastage,
        **rate,
    }
    return features


def build_features_from_demo(on_date: date, meal_type: str) -> dict[str, float | int]:
    df = _load_demo_dataset()
    meal_type = meal_type.upper()

    subset = df[(df["date"] == on_date) & (df["meal_type"].str.upper() == meal_type)]
    if subset.empty:
        nearest = df[df["meal_type"].str.upper() == meal_type].copy()
        if nearest.empty:
            raise InsufficientDataError(f"No demo data available for meal type {meal_type}.")
        nearest["date"] = pd.to_datetime(nearest["date"])
        target = pd.Timestamp(on_date)
        nearest["delta"] = (nearest["date"] - target).abs()
        subset = nearest.nsmallest(1, "delta")

    row = subset.iloc[0]
    feature_cols = [
        "year", "month", "day", "day_of_week", "week_of_year", "day_of_year", "is_weekend",
        "meal_type_encoded", "active_hostel_students", "students_present_from_attendance",
        "approved_leave_students", "presence_rate", "leave_rate", "academic_event_count",
        "lag_1", "lag_7", "lag_14", "rolling_mean_3", "rolling_mean_7", "rolling_mean_14",
        "consumption_trend_7", "wastage_lag_1", "wastage_rolling_mean_7",
        "consumption_rate_lag_1", "consumption_rate_rolling_7",
    ]

    missing = [c for c in feature_cols if c not in row.index]
    if missing:
        raise InsufficientDataError(f"Demo dataset missing columns: {missing}")

    return {col: row[col] for col in feature_cols}


def build_features(db: Session, on_date: date, meal_type: str) -> tuple[dict[str, float | int], bool]:
    from demo_simulator import has_simulated_data

    if has_simulated_data(db, on_date):
        return build_features_from_db(db, on_date, meal_type), False

    demo_row = _demo_row_for_date_meal(on_date, meal_type)
    if demo_row is not None and DEMO_MODE:
        feature_cols = [
            "year", "month", "day", "day_of_week", "week_of_year", "day_of_year", "is_weekend",
            "meal_type_encoded", "active_hostel_students", "students_present_from_attendance",
            "approved_leave_students", "presence_rate", "leave_rate", "academic_event_count",
            "lag_1", "lag_7", "lag_14", "rolling_mean_3", "rolling_mean_7", "rolling_mean_14",
            "consumption_trend_7", "wastage_lag_1", "wastage_rolling_mean_7",
            "consumption_rate_lag_1", "consumption_rate_rolling_7",
        ]
        return {col: demo_row[col] for col in feature_cols}, True

    try:
        return build_features_from_db(db, on_date, meal_type), False
    except InsufficientDataError:
        if DEMO_MODE and MODEL_READY_DATASET.exists():
            return build_features_from_demo(on_date, meal_type), True
        raise

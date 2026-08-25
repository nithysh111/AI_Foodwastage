"""Load and query calendar_raw.csv as the authoritative calendar source."""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd

from config import CALENDAR_RAW_FILE

DAY_NAME_TO_NUM = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}

_calendar_df: pd.DataFrame | None = None


def load_calendar() -> pd.DataFrame:
    """Load calendar_raw.csv at application startup."""
    global _calendar_df
    if _calendar_df is not None:
        return _calendar_df

    if not CALENDAR_RAW_FILE.exists():
        raise FileNotFoundError(f"Calendar file not found: {CALENDAR_RAW_FILE}")

    df = pd.read_csv(CALENDAR_RAW_FILE)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df = df.sort_values("date").drop_duplicates(subset=["date"], keep="first").reset_index(drop=True)

    for col in ("is_weekend", "is_holiday", "is_festival", "is_vacation", "is_working_day"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    _calendar_df = df
    return _calendar_df


def get_calendar_df() -> pd.DataFrame:
    if _calendar_df is None:
        return load_calendar()
    return _calendar_df


def list_calendar_dates() -> list[str]:
    df = get_calendar_df()
    return [d.isoformat() for d in df["date"].tolist()]


def _day_of_week_num(value: Any) -> int:
    if isinstance(value, (int, float)) and not pd.isna(value):
        return int(value) % 7
    text = str(value).strip().lower()
    if text.isdigit():
        return int(text) % 7
    return DAY_NAME_TO_NUM.get(text, 0)


def detect_scenario(row: pd.Series) -> str:
    """Determine scenario from calendar flags (priority order)."""
    if int(row.get("is_festival", 0)) == 1:
        return "FESTIVAL"
    if int(row.get("is_holiday", 0)) == 1:
        return "HOLIDAY"
    if int(row.get("is_vacation", 0)) == 1:
        return "VACATION"
    if int(row.get("is_weekend", 0)) == 1:
        return "WEEKEND"
    if int(row.get("is_working_day", 0)) == 1:
        return "NORMAL WORKING DAY"
    return "OTHER"


def get_calendar_row(on_date: date) -> dict[str, Any]:
    """Return the complete calendar row for a date; raises if date is missing."""
    df = get_calendar_df()
    match = df[df["date"] == on_date]
    if match.empty:
        raise ValueError(
            f"Date {on_date.isoformat()} is not in calendar_raw.csv. "
            "Select a date from the calendar dataset."
        )

    row = match.iloc[0]
    scenario = detect_scenario(row)
    dow = _day_of_week_num(row.get("day_of_week"))

    return {
        "date": on_date.isoformat(),
        "day_of_week": int(dow),
        "day_of_week_name": str(row.get("day_of_week", "")),
        "day_of_month": int(row.get("day_of_month", on_date.day)),
        "month": int(row.get("month", on_date.month)),
        "week_of_year": int(float(row.get("week_of_year", 1))),
        "is_weekend": int(row.get("is_weekend", 0)),
        "is_holiday": int(row.get("is_holiday", 0)),
        "is_festival": int(row.get("is_festival", 0)),
        "is_vacation": int(row.get("is_vacation", 0)),
        "is_working_day": int(row.get("is_working_day", 0)),
        "semester": str(row.get("semester", "")) if pd.notna(row.get("semester")) else "",
        "scenario": scenario,
        "scenario_id": scenario.lower().replace(" ", "_"),
        "scenario_name": scenario,
    }


def calendar_features_for_date(on_date: date) -> dict[str, int]:
    """Calendar feature subset aligned with the trained model."""
    row = get_calendar_row(on_date)
    dt = pd.Timestamp(on_date)
    return {
        "year": on_date.year,
        "month": int(row["month"]),
        "day": on_date.day,
        "day_of_week": int(row["day_of_week"]),
        "week_of_year": int(row["week_of_year"]),
        "day_of_year": int(dt.dayofyear),
        "is_weekend": int(row["is_weekend"]),
    }

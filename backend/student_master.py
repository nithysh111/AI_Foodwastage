"""Generate student_master.csv when the authoritative file is not provided."""

from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from config import DATA_DIR, STUDENT_MASTER_COUNT, STUDENT_MASTER_FILE

DEPARTMENTS = ["CSE", "ECE", "MECH", "CIVIL", "CHEM", "BIO", "IT", "EEE"]
COURSES = ["BTech", "MTech", "Integrated"]
BLOCKS = ["A", "B", "C", "D", "E", "F"]
GENDERS = ["M", "F"]


def ensure_student_master(count: int = STUDENT_MASTER_COUNT) -> Path:
    """Create student_master.csv with the configured student count if missing."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if STUDENT_MASTER_FILE.exists():
        existing = pd.read_csv(STUDENT_MASTER_FILE)
        if len(existing) >= count * 0.9:
            return STUDENT_MASTER_FILE

    rng = random.Random(1642)
    rows = []
    base_join = date(2020, 6, 1)

    for i in range(1, count + 1):
        student_id = f"STU{i:06d}"
        batch_year = 2018 + (i % 6)
        department = DEPARTMENTS[i % len(DEPARTMENTS)]
        course = COURSES[i % len(COURSES)]
        gender = GENDERS[i % 2]
        block = BLOCKS[i % len(BLOCKS)]
        room = f"{(i % 120) + 1:03d}"
        join_date = base_join + timedelta(days=rng.randint(0, 900))
        hostel_join = join_date + timedelta(days=rng.randint(0, 120))

        hostel_exit = None
        if rng.random() < 0.08:
            hostel_exit = hostel_join + timedelta(days=rng.randint(365, 1400))

        status = "ACTIVE"
        if hostel_exit and hostel_exit < date.today():
            status = "INACTIVE"

        rows.append(
            {
                "student_id": student_id,
                "batch_year": batch_year,
                "course": course,
                "department": department,
                "gender": gender,
                "hostel_block": block,
                "room_number": room,
                "join_date": join_date.isoformat(),
                "expected_graduation_date": date(batch_year + 4, 5, 31).isoformat(),
                "hostel_join_date": hostel_join.isoformat(),
                "hostel_exit_date": hostel_exit.isoformat() if hostel_exit else "",
                "student_status": status,
            }
        )

    df = pd.DataFrame(rows)
    df.to_csv(STUDENT_MASTER_FILE, index=False)
    return STUDENT_MASTER_FILE

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import crud
from database import get_db
from schemas import AttendanceResponse

router = APIRouter(prefix="/api/attendance", tags=["attendance"])


@router.get("", response_model=list[AttendanceResponse])
def list_attendance(
    skip: int = 0,
    limit: int = Query(default=500, le=1000),
    on_date: date | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_attendance(db, skip=skip, limit=limit, on_date=on_date)

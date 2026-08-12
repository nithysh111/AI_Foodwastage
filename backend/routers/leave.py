from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import crud
from database import get_db
from schemas import LeaveResponse

router = APIRouter(prefix="/api/leave", tags=["leave"])


@router.get("", response_model=list[LeaveResponse])
def list_leave(
    skip: int = 0,
    limit: int = Query(default=500, le=1000),
    status: str | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_leave_records(db, skip=skip, limit=limit, status=status)

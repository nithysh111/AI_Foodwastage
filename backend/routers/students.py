from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import crud
from database import get_db
from schemas import StudentResponse

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("", response_model=list[StudentResponse])
def list_students(
    skip: int = 0,
    limit: int = Query(default=500, le=1000),
    search: str | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_students(db, skip=skip, limit=limit, search=search)

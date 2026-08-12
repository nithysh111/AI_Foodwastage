from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import crud
from database import get_db
from schemas import MenuResponse

router = APIRouter(prefix="/api/menu", tags=["menu"])


@router.get("", response_model=list[MenuResponse])
def list_menu(
    skip: int = 0,
    limit: int = Query(default=500, le=1000),
    db: Session = Depends(get_db),
):
    return crud.get_menu(db, skip=skip, limit=limit)

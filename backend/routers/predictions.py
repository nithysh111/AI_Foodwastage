from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import crud
from database import get_db
from ml.predictor import PredictionError, predict_all_meals
from schemas import PredictionRecordResponse, PredictionRequest, PredictionResponse

router = APIRouter(prefix="/api/predictions", tags=["predictions"])


@router.post("", response_model=PredictionResponse)
def create_predictions(payload: PredictionRequest, db: Session = Depends(get_db)):
    try:
        result = predict_all_meals(db, payload.date)
    except PredictionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return PredictionResponse(**result)


@router.get("", response_model=list[PredictionRecordResponse])
def list_predictions(
    skip: int = 0,
    limit: int = Query(default=100, le=500),
    on_date: date | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_predictions(db, skip=skip, limit=limit, on_date=on_date)

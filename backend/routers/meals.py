from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import crud
from database import get_db
from schemas import ActualConsumptionRequest, ActualConsumptionResponse, MealConsumptionResponse

router = APIRouter(tags=["meals"])


@router.get("/api/meals", response_model=list[MealConsumptionResponse])
def list_meals(
    skip: int = 0,
    limit: int = Query(default=500, le=1000),
    db: Session = Depends(get_db),
):
    return crud.get_meals(db, skip=skip, limit=limit)


@router.post("/api/actual-consumption", response_model=ActualConsumptionResponse)
def record_actual_consumption(payload: ActualConsumptionRequest, db: Session = Depends(get_db)):
    if payload.prepared_quantity < payload.actual_consumption:
        raise HTTPException(
            status_code=400,
            detail="prepared_quantity must be greater than or equal to actual_consumption",
        )

    prediction = crud.get_prediction_for_date_meal(db, payload.date, payload.meal_type)
    predicted = prediction.predicted_meals if prediction else None

    try:
        record = crud.create_actual_consumption(
            db,
            on_date=payload.date,
            meal_type=payload.meal_type,
            prepared_quantity=payload.prepared_quantity,
            actual_consumption=payload.actual_consumption,
            predicted_meals=predicted,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ActualConsumptionResponse(
        date=record.date,
        meal_type=record.meal_type,
        prepared_quantity=record.prepared_quantity,
        actual_consumption=record.actual_consumption,
        wastage_quantity=record.wastage_quantity,
        predicted_meals=record.predicted_meals,
        absolute_error=record.absolute_error,
        percentage_error=record.percentage_error,
        prediction_direction=record.prediction_direction,
    )

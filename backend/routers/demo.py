import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from demo_simulator import (
    apply_scenario,
    get_simulation_status,
    list_calendar_dates,
    list_scenarios,
    preview_date,
)
from ml.predictor import PredictionError, predict_all_meals
from schemas import PredictionResponse

router = APIRouter(prefix="/api/demo", tags=["demo"])


class ApplyScenarioRequest(BaseModel):
    date: datetime.date
    scenario_id: str | None = None  # ignored; scenario is auto-detected from calendar


class ApplyAndPredictRequest(BaseModel):
    date: datetime.date
    scenario_id: str | None = None


@router.get("/scenarios")
def get_scenarios():
    return list_scenarios()


@router.get("/calendar-dates")
def get_calendar_dates():
    return list_calendar_dates()


@router.get("/calendar")
def get_calendar_for_date(on_date: datetime.date = Query(...)):
    try:
        return preview_date(on_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/status")
def simulation_status(on_date: datetime.date | None = None, db: Session = Depends(get_db)):
    status = get_simulation_status(db, on_date)
    return status or {"simulated_data": False, "source": None}


@router.post("/apply-scenario")
def apply_demo_scenario(payload: ApplyScenarioRequest, db: Session = Depends(get_db)):
    try:
        return apply_scenario(db, payload.date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/apply-and-predict")
def apply_and_predict(payload: ApplyAndPredictRequest, db: Session = Depends(get_db)):
    try:
        applied = apply_scenario(db, payload.date)
        target_date = datetime.date.fromisoformat(applied["date"])
        result = predict_all_meals(db, target_date, applied)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except PredictionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    result["message"] = (
        f"Scenario '{applied['scenario_name']}' applied from calendar (DEMO). "
        + (result.get("message") or "")
    ).strip()
    return PredictionResponse(**result)

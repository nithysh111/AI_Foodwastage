from datetime import date

import numpy as np
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import models
from config import DEMO_MODE
from database import get_db
from demo_simulator import get_simulation_status
from schemas import AnalyticsDemandPoint, DashboardStats, PredictionPerformanceItem, PredictionPerformanceSummary

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard_stats(on_date: date | None = None, db: Session = Depends(get_db)):
    from datetime import date as dt_date
    import crud

    target = on_date or dt_date.today()
    active = crud.count_active_students(db, target)
    leave = crud.count_approved_leave_on_date(db, target)

    attendance = crud.get_attendance(db, limit=5000, on_date=target)
    expected = 0
    for row in attendance:
        for field in ("breakfast_presence", "lunch_presence", "dinner_presence"):
            val = getattr(row, field)
            if val and str(val).upper() in {"PRESENT", "IN", "YES", "1"}:
                expected += 1

    preds = crud.get_predictions(db, on_date=target)
    total_pred = int(sum(p.predicted_meals for p in preds)) if preds else 0

    sim = get_simulation_status(db, target)

    breakfast_presence = lunch_presence = dinner_presence = None
    if sim:
        for row in attendance:
            if sim.get("simulated_data") and not row.student_id.startswith("DEMO-"):
                continue
        breakfast_presence = sim.get("breakfast_presence")
        lunch_presence = sim.get("lunch_presence")
        dinner_presence = sim.get("dinner_presence")

    if sim and sim.get("simulated_data"):
        active = sim.get("active_hostel_students", active)
        leave = sim.get("students_on_leave", leave)
        expected = (breakfast_presence or 0) + (lunch_presence or 0) + (dinner_presence or 0)

    return DashboardStats(
        active_hostel_students=active,
        expected_meal_attendance=expected,
        approved_leave=leave,
        todays_predicted_meals=total_pred,
        demo_mode=DEMO_MODE,
        total_students=sim.get("total_students") if sim else None,
        students_inside=sim.get("students_inside") if sim else None,
        students_on_leave=sim.get("students_on_leave") if sim else None,
        breakfast_presence=breakfast_presence,
        lunch_presence=lunch_presence,
        dinner_presence=dinner_presence,
        simulated_data=bool(sim and sim.get("simulated_data")),
        simulation_source=sim.get("source") if sim else None,
        active_scenario=sim.get("scenario_name") if sim else None,
    )


@router.get("/demand", response_model=list[AnalyticsDemandPoint])
def demand_analytics(
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.MealConsumption)
    if start_date:
        query = query.filter(models.MealConsumption.date >= start_date)
    if end_date:
        query = query.filter(models.MealConsumption.date <= end_date)

    rows = query.order_by(models.MealConsumption.date).all()
    return [
        AnalyticsDemandPoint(
            date=str(r.date),
            meal_type=r.meal_type,
            value=float(r.actual_consumption or 0),
        )
        for r in rows
    ]


@router.get("/wastage", response_model=list[AnalyticsDemandPoint])
def wastage_analytics(db: Session = Depends(get_db)):
    rows = db.query(models.MealConsumption).order_by(models.MealConsumption.date).all()
    return [
        AnalyticsDemandPoint(
            date=str(r.date),
            meal_type=r.meal_type,
            value=float(r.wastage_quantity or 0),
        )
        for r in rows
    ]


@router.get("/prediction-performance", response_model=PredictionPerformanceSummary)
def prediction_performance(db: Session = Depends(get_db)):
    rows = db.query(models.PredictionActual).order_by(models.PredictionActual.date.desc()).all()

    records: list[PredictionPerformanceItem] = []
    abs_errors: list[float] = []
    pct_errors: list[float] = []
    by_meal: dict[str, dict[str, list[float]]] = {
        "BREAKFAST": {"abs": [], "pct": []},
        "LUNCH": {"abs": [], "pct": []},
        "DINNER": {"abs": [], "pct": []},
    }

    for row in rows:
        records.append(
            PredictionPerformanceItem(
                date=str(row.date),
                meal_type=row.meal_type,
                predicted=row.predicted_meals,
                actual=row.actual_consumption,
                absolute_error=row.absolute_error,
                percentage_error=row.percentage_error,
                direction=row.prediction_direction,
            )
        )
        if row.absolute_error is not None:
            abs_errors.append(row.absolute_error)
            meal = row.meal_type.upper()
            if meal in by_meal:
                by_meal[meal]["abs"].append(row.absolute_error)
        if row.percentage_error is not None:
            pct_errors.append(row.percentage_error)
            meal = row.meal_type.upper()
            if meal in by_meal:
                by_meal[meal]["pct"].append(row.percentage_error)

    mae = float(np.mean(abs_errors)) if abs_errors else None
    rmse = float(np.sqrt(np.mean(np.square(abs_errors)))) if abs_errors else None
    mape = float(np.mean(pct_errors)) if pct_errors else None

    meal_summary = {}
    for meal, data in by_meal.items():
        meal_summary[meal] = {
            "mae": float(np.mean(data["abs"])) if data["abs"] else None,
            "mape": float(np.mean(data["pct"])) if data["pct"] else None,
        }

    return PredictionPerformanceSummary(
        mae=mae,
        rmse=rmse,
        mape=mape,
        by_meal=meal_summary,
        records=records,
    )

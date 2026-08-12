"""Run XGBoost inference for breakfast, lunch, and dinner."""

from __future__ import annotations

from datetime import date

import pandas as pd
import xgboost as xgb
from sqlalchemy.orm import Session

import crud
from ml.feature_engineering import InsufficientDataError, build_features
from ml.model_loader import get_feature_names, get_model, is_model_loaded
from ml.model_metadata import get_model_version
from ml.validation import FeatureValidationError, validate_model_features


class PredictionError(Exception):
    pass


def _round_prediction(value: float) -> int:
    return max(0, int(round(value)))


def predict_meal(db: Session, on_date: date, meal_type: str) -> tuple[int, bool]:
    if not is_model_loaded():
        raise PredictionError("Model is not loaded. Upload model artifacts to model/ and restart the backend.")

    model = get_model()
    feature_names = get_feature_names()
    if not feature_names:
        raise PredictionError("Feature names not loaded.")

    try:
        features, demo_used = build_features(db, on_date, meal_type)
    except InsufficientDataError as exc:
        raise PredictionError(str(exc)) from exc

    df = pd.DataFrame([features])
    try:
        validated = validate_model_features(df, feature_names)
    except FeatureValidationError as exc:
        raise PredictionError(str(exc)) from exc

    raw = float(model.predict(xgb.DMatrix(validated, feature_names=feature_names))[0])
    if raw < 0:
        raw = 0.0

    return _round_prediction(raw), demo_used


def predict_all_meals(db: Session, on_date: date) -> dict:
    predictions = []
    demo_used_any = False

    for meal_type in ["BREAKFAST", "LUNCH", "DINNER"]:
        value, demo_used = predict_meal(db, on_date, meal_type)
        demo_used_any = demo_used_any or demo_used
        predictions.append({"meal_type": meal_type, "predicted_meals": value})

        crud.upsert_prediction(
            db,
            prediction_date=on_date,
            meal_type=meal_type,
            predicted_meals=value,
            model_version=get_model_version(),
        )

    total = sum(p["predicted_meals"] for p in predictions)
    message = None
    if demo_used_any:
        message = "DEMO DATA: Some features were sourced from model_ready_dataset.csv due to insufficient live database history."

    return {
        "date": on_date,
        "predictions": predictions,
        "total_predicted_meals": total,
        "demo_data_used": demo_used_any,
        "message": message,
    }

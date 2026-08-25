"""Run XGBoost inference for breakfast, lunch, and dinner."""

from __future__ import annotations

import logging
import traceback
from datetime import date
from typing import Any

import pandas as pd
import xgboost as xgb
from sqlalchemy.orm import Session

import crud
from ml.feature_engineering import InsufficientDataError, build_features
from ml.model_loader import get_feature_names, get_model, is_model_loaded
from ml.model_metadata import get_model_version
from ml.validation import FeatureValidationError, validate_model_features

logger = logging.getLogger(__name__)

MEAL_TYPES = ["BREAKFAST", "LUNCH", "DINNER"]
PREDICTION_UNAVAILABLE = "Prediction unavailable — feature generation error"


class PredictionError(Exception):
    pass


def _round_prediction(value: float) -> int:
    return max(0, int(round(value)))


def predict_meal(db: Session, on_date: date, meal_type: str) -> tuple[int | None, bool, str | None]:
    if not is_model_loaded():
        raise PredictionError("Model is not loaded. Upload model artifacts to model/ and restart the backend.")

    model = get_model()
    feature_names = get_feature_names()
    if not feature_names:
        raise PredictionError("Feature names not loaded.")

    try:
        features, demo_used = build_features(db, on_date, meal_type)
    except InsufficientDataError as exc:
        logger.error(f"InsufficientDataError for {meal_type} on {on_date}: {exc}")
        return None, False, str(exc)
    except Exception as exc:
        logger.error(f"Unexpected error in build_features for {meal_type} on {on_date}: {exc}\n{traceback.format_exc()}")
        return None, False, f"Feature engineering failed: {str(exc)}"

    logger.debug(f"Built features for {meal_type}: {len(features)} features")
    df = pd.DataFrame([features])
    
    try:
        validated = validate_model_features(df, feature_names)
    except FeatureValidationError as exc:
        logger.error(f"FeatureValidationError for {meal_type} on {on_date}: {exc}")
        return None, False, str(exc)
    except Exception as exc:
        logger.error(f"Unexpected error in validate_model_features for {meal_type} on {on_date}: {exc}\n{traceback.format_exc()}")
        return None, False, f"Feature validation failed: {str(exc)}"

    try:
        raw = float(model.predict(xgb.DMatrix(validated, feature_names=feature_names))[0])
    except Exception as exc:
        logger.error(f"Model prediction failed for {meal_type} on {on_date}: {exc}\n{traceback.format_exc()}")
        return None, False, f"Model prediction failed: {str(exc)}"
    
    # Validate the raw prediction value
    if not pd.notna(raw):
        logger.warning(f"Prediction is NaN for {meal_type} on {on_date}")
        return None, demo_used, PREDICTION_UNAVAILABLE

    # Clamp negative values to 0 (model can predict negatives for extrapolation)
    result = _round_prediction(raw)
    logger.info(f"Prediction for {meal_type} on {on_date}: raw={raw:.2f} -> rounded={result}")
    return result, demo_used, None


def predict_all_meals(
    db: Session,
    on_date: date,
    simulation_context: dict[str, Any] | None = None,
) -> dict:
    predictions = []
    demo_used_any = False
    errors: list[str] = []
    presence_map = {
        "BREAKFAST": simulation_context.get("breakfast_expected_presence") if simulation_context else None,
        "LUNCH": simulation_context.get("lunch_expected_presence") if simulation_context else None,
        "DINNER": simulation_context.get("dinner_expected_presence") if simulation_context else None,
    }

    feature_names = get_feature_names() or []
    model_input_shape = (len(MEAL_TYPES), len(feature_names))
    prediction_values: list[int | None] = []

    for meal_type in MEAL_TYPES:
        value, demo_used, error = predict_meal(db, on_date, meal_type)
        demo_used_any = demo_used_any or demo_used
        prediction_values.append(value)

        item: dict[str, Any] = {
            "meal_type": meal_type,
            "expected_presence": presence_map.get(meal_type),
            "predicted_meals": value if value is not None else 0,
            "error": error,
        }
        if error:
            item["predicted_meals"] = None
            errors.append(f"{meal_type}: {error}")
        elif value is not None:
            crud.upsert_prediction(
                db,
                prediction_date=on_date,
                meal_type=meal_type,
                predicted_meals=value,
                model_version=get_model_version(),
            )

        predictions.append(item)

    if len(predictions) != 3:
        raise PredictionError("Expected exactly 3 meal predictions (BREAKFAST, LUNCH, DINNER).")

    missing_meals = [p["meal_type"] for p in predictions if p.get("error")]
    if missing_meals:
        raise PredictionError(
            f"{PREDICTION_UNAVAILABLE} ({', '.join(missing_meals)})"
        )

    total = sum(p["predicted_meals"] for p in predictions if p["predicted_meals"] is not None)

    message = None
    if demo_used_any:
        message = "DEMO DATA: Some lag/rolling features sourced from historical model_ready_dataset.csv."

    debug = {
        "selected_date": on_date.isoformat(),
        "detected_scenario": simulation_context.get("scenario") if simulation_context else None,
        "total_students": simulation_context.get("total_students") if simulation_context else None,
        "active_hostel_students": simulation_context.get("active_hostel_students") if simulation_context else None,
        "breakfast_expected_presence": presence_map.get("BREAKFAST"),
        "lunch_expected_presence": presence_map.get("LUNCH"),
        "dinner_expected_presence": presence_map.get("DINNER"),
        "model_input_shape": list(model_input_shape),
        "prediction_output_shape": [len(prediction_values)],
    }

    return {
        "date": on_date,
        "predictions": predictions,
        "total_predicted_meals": total,
        "demo_data_used": demo_used_any,
        "message": message,
        "scenario": simulation_context.get("scenario") if simulation_context else None,
        "scenario_name": simulation_context.get("scenario_name") if simulation_context else None,
        "total_students": simulation_context.get("total_students") if simulation_context else None,
        "active_hostel_students": simulation_context.get("active_hostel_students") if simulation_context else None,
        "debug": debug,
    }

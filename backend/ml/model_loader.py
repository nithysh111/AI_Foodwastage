"""Load and validate the XGBoost model at application startup."""

from __future__ import annotations

import pickle
from typing import Any

import xgboost as xgb

from config import FEATURE_NAMES_FILE, MODEL_FILE

_model: xgb.Booster | None = None
_feature_names: list[str] | None = None
_load_error: str | None = None


def load_feature_names() -> list[str]:
    global _feature_names
    if _feature_names is not None:
        return _feature_names

    if not FEATURE_NAMES_FILE.exists():
        raise FileNotFoundError(f"Feature names file not found: {FEATURE_NAMES_FILE}")

    with open(FEATURE_NAMES_FILE, "rb") as f:
        names = pickle.load(f)

    if isinstance(names, (list, tuple)):
        _feature_names = [str(n) for n in names]
    else:
        raise ValueError("feature_names.pkl must contain a list of feature names")

    return _feature_names


def load_model() -> xgb.Booster:
    global _model, _load_error

    if _model is not None:
        return _model

    if not MODEL_FILE.exists():
        _load_error = f"Model file not found: {MODEL_FILE}"
        raise FileNotFoundError(_load_error)

    if MODEL_FILE.stat().st_size == 0:
        _load_error = f"Model file is empty: {MODEL_FILE}"
        raise ValueError(_load_error)

    booster = xgb.Booster()
    booster.load_model(str(MODEL_FILE))

    feature_names = load_feature_names()
    if len(feature_names) != 25:
        _load_error = f"Model requires 25 features but feature_names.pkl has {len(feature_names)}."
        raise ValueError(_load_error)

    _model = booster
    _load_error = None
    return _model


def get_model() -> xgb.Booster | None:
    return _model


def get_feature_names() -> list[str] | None:
    return _feature_names


def is_model_loaded() -> bool:
    return _model is not None


def get_load_error() -> str | None:
    return _load_error


def get_model_state() -> dict[str, Any]:
    return {
        "loaded": is_model_loaded(),
        "feature_count": len(_feature_names) if _feature_names else None,
        "error": _load_error,
        "model_path": str(MODEL_FILE),
    }

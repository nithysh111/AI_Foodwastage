"""Load and expose model metrics from metrics.json."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from config import METRICS_FILE
from ml.model_loader import get_feature_names, get_model, is_model_loaded

_metrics_cache: dict[str, Any] | None = None


def load_metrics() -> dict[str, Any]:
    global _metrics_cache
    if _metrics_cache is not None:
        return _metrics_cache

    if not METRICS_FILE.exists():
        return {}

    with open(METRICS_FILE, "r", encoding="utf-8") as f:
        _metrics_cache = json.load(f)
    return _metrics_cache


def get_model_version() -> str:
    metrics = load_metrics()
    return (
        metrics.get("model_version")
        or metrics.get("version")
        or metrics.get("model_name")
        or "xgboost-v1"
    )


def get_model_info() -> dict[str, Any]:
    metrics = load_metrics()
    feature_names = get_feature_names()

    return {
        "model_name": metrics.get("model_name", "Tuned XGBoost Regressor"),
        "model_type": metrics.get("model_type", "XGBRegressor"),
        "feature_count": len(feature_names) if feature_names else metrics.get("number_of_features"),
        "best_iteration": metrics.get("best_iteration"),
        "hyperparameters": metrics.get("hyperparameters", {}),
        "validation_metrics": metrics.get("validation_metrics", metrics.get("validation", {})),
        "test_metrics": metrics.get("test_metrics", metrics.get("test", {})),
        "training_configuration": metrics.get(
            "training_configuration",
            {
                "regularization": metrics.get("regularization_enabled", True),
                "early_stopping": metrics.get("early_stopping_enabled", True),
                "hyperparameter_tuning": metrics.get("hyperparameter_tuning_enabled", True),
                "time_based_split": metrics.get("time_based_split_enabled", True),
            },
        ),
        "model_version": get_model_version(),
        "last_updated": metrics.get("last_updated", datetime.utcnow().isoformat()),
        "model_loaded": is_model_loaded(),
    }


def get_feature_importance(limit: int = 10) -> list[dict[str, float | str]]:
    if not is_model_loaded():
        return []

    model = get_model()
    feature_names = get_feature_names() or []
    scores = model.get_score(importance_type="gain")

    pairs: list[tuple[str, float]] = []
    for i, name in enumerate(feature_names):
        key = name if name in scores else f"f{i}"
        if key in scores:
            pairs.append((name, float(scores[key])))

    pairs.sort(key=lambda x: x[1], reverse=True)
    return [{"feature": name, "importance": score} for name, score in pairs[:limit]]

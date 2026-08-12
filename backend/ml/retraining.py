"""
Future retraining architecture (not executed automatically).

Periodic retraining workflow:
1. Collect actual consumption entries from prediction_actuals and meal_consumption.
2. Accumulate new observations over a configured window (e.g., 30 days).
3. Rebuild the model-ready training dataset using the original feature pipeline.
4. Train a candidate XGBoost model with time-based validation split.
5. Evaluate candidate against hold-out test metrics (MAE, RMSE, R², MAPE).
6. Compare candidate metrics with the currently deployed model metrics.json.
7. Deploy only if candidate improves validation/test performance thresholds.
8. Version the new model artifact and update model_metadata records.

This module documents the integration points only. Automatic retraining is disabled
for the hackathon demo to protect the validated Colab-trained model.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class RetrainingPlan:
    enabled: bool = False
    min_new_records: int = 90
    evaluation_metrics: tuple[str, ...] = ("mae", "rmse", "mape")
    deployment_policy: str = "deploy_if_improved"


def get_retraining_status() -> dict[str, Any]:
    plan = RetrainingPlan()
    return {
        "automatic_retraining": plan.enabled,
        "min_new_records_required": plan.min_new_records,
        "evaluation_metrics": list(plan.evaluation_metrics),
        "deployment_policy": plan.deployment_policy,
        "message": "Retraining pipeline is architected but disabled in demo mode.",
    }

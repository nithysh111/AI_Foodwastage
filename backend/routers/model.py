from fastapi import APIRouter

from config import DEMO_MODE, MODEL_FILE
from ml.model_loader import get_feature_names, is_model_loaded
from ml.model_metadata import get_feature_importance, get_model_info
from ml.retraining import get_retraining_status
from schemas import FeatureImportanceItem, ModelInfoResponse

router = APIRouter(prefix="/api/model", tags=["model"])


@router.get("/info", response_model=ModelInfoResponse)
def model_info():
    info = get_model_info()
    info["demo_mode"] = DEMO_MODE
    return ModelInfoResponse(**info)


@router.get("/feature-importance", response_model=list[FeatureImportanceItem])
def feature_importance():
    return get_feature_importance(limit=10)


@router.get("/retraining")
def retraining_info():
    return get_retraining_status()


@router.get("/settings")
def settings_status():
    names = get_feature_names()
    return {
        "model_loaded": is_model_loaded(),
        "model_path": str(MODEL_FILE),
        "feature_count": len(names) if names else None,
        "demo_mode": DEMO_MODE,
    }

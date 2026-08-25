import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{BACKEND_DIR / 'hostel_food_ai.db'}",
)

MODEL_DIR = Path(os.getenv("MODEL_DIR", str(BASE_DIR / "model"))).resolve()
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data"))).resolve()

DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() in ("true", "1", "yes")

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
]

MODEL_FILE = MODEL_DIR / "final_xgboost_model.json"
FEATURE_NAMES_FILE = MODEL_DIR / "feature_names.pkl"
METRICS_FILE = MODEL_DIR / "metrics.json"
MODEL_READY_DATASET = MODEL_DIR / "model_ready_dataset.csv"
CALENDAR_RAW_FILE = DATA_DIR / "calendar_raw.csv"
STUDENT_MASTER_FILE = DATA_DIR / "student_master.csv"
STUDENT_MASTER_COUNT = 1642

MEAL_TYPES = ["BREAKFAST", "LUNCH", "DINNER"]
MEAL_TYPE_ENCODING = {"BREAKFAST": 0, "LUNCH": 1, "DINNER": 2}

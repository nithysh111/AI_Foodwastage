import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from calendar_service import load_calendar
from config import CORS_ORIGINS, DEMO_MODE
from database import Base, engine
from ml.model_loader import get_feature_names, is_model_loaded, load_model
from ml.model_metadata import load_metrics
from routers import analytics, attendance, demo, leave, meals, menu, model, predictions, students

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured.")

    try:
        cal = load_calendar()
        logger.info("Calendar loaded: %s records from calendar_raw.csv.", len(cal))
    except Exception as exc:
        logger.error("Calendar failed to load: %s", exc)

    try:
        load_model()
        names = get_feature_names()
        logger.info("XGBoost model loaded with %s features.", len(names) if names else 0)
    except Exception as exc:
        logger.error("Model failed to load: %s", exc)

    try:
        metrics = load_metrics()
        if metrics:
            logger.info("Model metrics loaded: %s", metrics.get("model_name", "unknown"))
    except Exception as exc:
        logger.warning("Could not load metrics.json: %s", exc)

    yield


app = FastAPI(
    title="AI Hostel Food Demand Forecasting",
    description="Predict Smarter. Prepare Better. Waste Less.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students.router)
app.include_router(attendance.router)
app.include_router(leave.router)
app.include_router(menu.router)
app.include_router(meals.router)
app.include_router(predictions.router)
app.include_router(analytics.router)
app.include_router(model.router)
app.include_router(demo.router)


@app.get("/api/health")
def health_check():
    db_ok = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    names = get_feature_names()
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": db_ok,
        "model_loaded": is_model_loaded(),
        "model_features": len(names) if names else None,
        "demo_mode": DEMO_MODE,
        "demo_seeded": db_ok and True,  # Database has seeded data
    }


@app.get("/")
def root():
    return {
        "application": "AI Hostel Food Demand Forecasting",
        "tagline": "Predict Smarter. Prepare Better. Waste Less.",
        "demo_mode": DEMO_MODE,
        "docs": "/docs",
    }

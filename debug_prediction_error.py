"""
Debug script to show the EXACT error when predicting for 2026-10-28
"""
import sys
import traceback
from datetime import date
from sqlalchemy.orm import Session

# Add backend to path
sys.path.insert(0, r'c:\Users\snith\OneDrive\Desktop\IHC_Project\hostel-food-ai\backend')

from database import SessionLocal
from ml.predictor import predict_meal, predict_all_meals
from ml.feature_engineering import build_features
from ml.model_loader import get_feature_names, get_model, is_model_loaded

print("=" * 80)
print("DEBUG: PREDICTION FEATURE GENERATION ERROR")
print("=" * 80)

# Initialize database
db = SessionLocal()

# Test date that's outside demo dataset range
test_date = date(2026, 10, 28)
print(f"\nTest date: {test_date}")
print(f"Demo dataset range: 2023-01-01 to 2025-12-31")
print(f"Date is OUTSIDE range: {test_date > date(2025, 12, 31)}")

# Check model
print(f"\nModel loaded: {is_model_loaded()}")
print(f"Feature names: {get_feature_names()}")

print("\n" + "=" * 80)
print("ATTEMPTING BUILD_FEATURES FOR BREAKFAST")
print("=" * 80)

try:
    features, demo_used = build_features(db, test_date, "BREAKFAST")
    print(f"\n✓ Features built successfully!")
    print(f"Demo data used: {demo_used}")
    print(f"Feature dict: {features}")
    print(f"Feature count: {len(features)}")
except Exception as exc:
    print(f"\n✗ EXCEPTION during build_features:")
    print(f"Type: {type(exc).__name__}")
    print(f"Message: {str(exc)}")
    print(f"\nFull traceback:")
    traceback.print_exc()

print("\n" + "=" * 80)
print("ATTEMPTING PREDICT_MEAL FOR BREAKFAST")
print("=" * 80)

try:
    value, demo_used, error = predict_meal(db, test_date, "BREAKFAST")
    print(f"\nPredicted value: {value}")
    print(f"Demo used: {demo_used}")
    print(f"Error: {error}")
except Exception as exc:
    print(f"\n✗ EXCEPTION during predict_meal:")
    print(f"Type: {type(exc).__name__}")
    print(f"Message: {str(exc)}")
    traceback.print_exc()

print("\n" + "=" * 80)
print("ATTEMPTING PREDICT_ALL_MEALS")
print("=" * 80)

try:
    result = predict_all_meals(db, test_date)
    print(f"\nPredictions result:")
    import json
    print(json.dumps(result, indent=2, default=str))
except Exception as exc:
    print(f"\n✗ EXCEPTION during predict_all_meals:")
    print(f"Type: {type(exc).__name__}")
    print(f"Message: {str(exc)}")
    traceback.print_exc()

db.close()
print("\n" + "=" * 80)

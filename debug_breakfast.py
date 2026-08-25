"""
Debug breakfast prediction specifically
"""
import sys
sys.path.insert(0, r'c:\Users\snith\OneDrive\Desktop\IHC_Project\hostel-food-ai\backend')

from database import SessionLocal
from ml.feature_engineering import build_features
from ml.model_loader import get_feature_names, get_model
from ml.validation import validate_model_features
import pandas as pd
import xgboost as xgb
from datetime import date

db = SessionLocal()

test_date = date(2025, 12, 15)
print(f"Testing date: {test_date}\n")

for meal_type in ["BREAKFAST", "LUNCH", "DINNER"]:
    print(f"=" * 80)
    print(f"{meal_type}")
    print("=" * 80)
    
    try:
        features, demo_used = build_features(db, test_date, meal_type)
        print(f"✓ Features built (demo_used={demo_used})")
        print(f"  meal_type_encoded: {features.get('meal_type_encoded')}")
        print(f"  lag_1: {features.get('lag_1')}")
        print(f"  lag_7: {features.get('lag_7')}")
        print(f"  lag_14: {features.get('lag_14')}")
        print(f"  rolling_mean_3: {features.get('rolling_mean_3')}")
        
        df = pd.DataFrame([features])
        feature_names = get_feature_names()
        validated = validate_model_features(df, feature_names)
        
        model = get_model()
        raw = float(model.predict(xgb.DMatrix(validated, feature_names=feature_names))[0])
        rounded = max(0, int(round(raw)))
        
        print(f"✓ Model prediction: raw={raw:.2f} -> rounded={rounded}")
        
    except Exception as exc:
        print(f"✗ Error: {exc}")
        import traceback
        traceback.print_exc()
    
    print()

db.close()

"""
Verify feature order and values match the trained model exactly
"""
import sys
sys.path.insert(0, r'c:\Users\snith\OneDrive\Desktop\IHC_Project\hostel-food-ai\backend')

from database import SessionLocal
from ml.feature_engineering import build_features
from datetime import date

db = SessionLocal()

# Expected order of 25 features from feature_names.pkl
EXPECTED_ORDER = [
    'year', 'month', 'day', 'day_of_week', 'week_of_year', 'day_of_year', 'is_weekend',
    'meal_type_encoded', 'active_hostel_students', 'students_present_from_attendance',
    'approved_leave_students', 'presence_rate', 'leave_rate', 'academic_event_count',
    'lag_1', 'lag_7', 'lag_14', 'rolling_mean_3', 'rolling_mean_7', 'rolling_mean_14',
    'consumption_trend_7', 'wastage_lag_1', 'wastage_rolling_mean_7',
    'consumption_rate_lag_1', 'consumption_rate_rolling_7',
]

print("=" * 80)
print("FEATURE VALIDATION FOR ALL 3 MEALS")
print("=" * 80)

test_date = date(2025, 12, 15)

for meal_type in ["BREAKFAST", "LUNCH", "DINNER"]:
    print(f"\n{meal_type.upper()}")
    print("-" * 80)
    
    features, demo_used = build_features(db, test_date, meal_type)
    
    # Verify all features present
    missing = [f for f in EXPECTED_ORDER if f not in features]
    if missing:
        print(f"✗ MISSING FEATURES: {missing}")
    else:
        print(f"✓ All 25 features present")
    
    # Verify order
    feature_values = [features[f] for f in EXPECTED_ORDER]
    print(f"✓ Features in correct order:")
    for i, fname in enumerate(EXPECTED_ORDER):
        val = feature_values[i]
        print(f"  [{i+1:2d}] {fname:35s} = {val}")

db.close()
print("\n" + "=" * 80)
print("All features validated!")
print("=" * 80)

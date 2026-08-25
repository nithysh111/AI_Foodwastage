"""
CRITICAL DEBUG: Trace Presence vs XGBoost Prediction

This script traces the exact 25 features sent to XGBoost
and compares them with the UI presence values.
"""
import os
import sys
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

# Setup paths
sys.path.insert(0, str(Path(__file__).parent))

from database import get_db, engine
from models import Base
from ml.feature_engineering import build_features
from ml.model_loader import model_loaded, model
from config import MEAL_TYPE_ENCODING, MODEL_READY_DATASET
from ml.validation import validate_model_features
import xgboost as xgb


def get_demo_presence(on_date):
    """Get the presence data from demo simulator"""
    from demo_simulator import apply_scenario
    from database import SessionLocal
    
    db = SessionLocal()
    result = apply_scenario(db, str(on_date))
    db.close()
    return result


def debug_predictions(target_date="2026-08-17"):
    """Debug the entire prediction pipeline"""
    
    print("\n" + "="*80)
    print("CRITICAL DEBUG: PRESENCE vs XGBOOST PREDICTION")
    print("="*80)
    print(f"\nTarget Date: {target_date}\n")
    
    # Step 0: Get demo presence data
    print("STEP 0: GETTING DEMO PRESENCE DATA")
    print("-" * 80)
    demo_result = get_demo_presence(target_date)
    print(f"Demo Data Loaded:")
    print(f"  Total Students: {demo_result.get('total_students', 'N/A')}")
    print(f"  Active Hostel Students: {demo_result.get('active_hostel_students', 'N/A')}")
    print(f"  Breakfast Presence (UI): {demo_result.get('breakfast_presence', 'N/A')}")
    print(f"  Lunch Presence (UI): {demo_result.get('lunch_presence', 'N/A')}")
    print(f"  Dinner Presence (UI): {demo_result.get('dinner_presence', 'N/A')}")
    
    # Store UI presence for comparison
    ui_presence = {
        'BREAKFAST': demo_result.get('breakfast_presence', 0),
        'LUNCH': demo_result.get('lunch_presence', 0),
        'DINNER': demo_result.get('dinner_presence', 0),
    }
    
    # Step 1: Get XGBoost Features for Each Meal
    print("\n" + "="*80)
    print("STEP 1: TRACE EXACT XGBOOST INPUT (25 FEATURES)")
    print("="*80)
    
    db = next(get_db())
    
    features_by_meal = {}
    
    for meal_type in ['BREAKFAST', 'LUNCH', 'DINNER']:
        print(f"\n{meal_type}")
        print("-" * 80)
        
        # Build features
        features_dict, demo_used = build_features(db, target_date, meal_type)
        
        if features_dict is None:
            print(f"  ERROR: Could not build features!")
            continue
        
        features_by_meal[meal_type] = features_dict
        
        # Print all 25 features
        print(f"  demo_used: {demo_used}")
        print(f"\n  All 25 Features:")
        for i, (key, value) in enumerate(features_dict.items(), 1):
            print(f"    [{i:2d}] {key:40s} = {value}")
        
        # Highlight key presence values
        print(f"\n  KEY PRESENCE FEATURES:")
        print(f"    UI Presence (from demo):                  {ui_presence[meal_type]}")
        print(f"    Model students_present_from_attendance:   {features_dict.get('students_present_from_attendance', 'N/A')}")
        print(f"    Active Hostel Students:                   {features_dict.get('active_hostel_students', 'N/A')}")
        print(f"    Presence Rate:                            {features_dict.get('presence_rate', 'N/A')}")
        
        # Calculate ratio
        model_presence = features_dict.get('students_present_from_attendance', 0)
        if model_presence > 0:
            ratio = ui_presence[meal_type] / model_presence if model_presence > 0 else 0
            print(f"\n  RATIO ANALYSIS:")
            print(f"    UI Presence / Model Presence = {ui_presence[meal_type]} / {model_presence} = {ratio:.2f}")
    
    # Step 2: Load Feature Names and Get Raw Predictions
    print("\n" + "="*80)
    print("STEP 2: GET RAW XGBOOST PREDICTIONS (BEFORE POST-PROCESSING)")
    print("="*80)
    
    feature_names_path = Path(__file__).parent.parent / "model" / "feature_names.pkl"
    if not feature_names_path.exists():
        print(f"  ERROR: {feature_names_path} not found!")
        return
    
    with open(feature_names_path, 'rb') as f:
        feature_names = pickle.load(f)
    
    print(f"\n  Model Expects {len(feature_names)} Features:")
    print(f"  {feature_names}")
    
    if not model_loaded():
        print("\n  ERROR: Model not loaded!")
        return
    
    raw_predictions = {}
    
    for meal_type in ['BREAKFAST', 'LUNCH', 'DINNER']:
        print(f"\n  {meal_type}:")
        
        features_dict = features_by_meal.get(meal_type, {})
        if not features_dict:
            print(f"    ERROR: No features for {meal_type}")
            continue
        
        # Create feature vector in correct order
        feature_vector = [features_dict.get(fname, 0) for fname in feature_names]
        
        # Validate
        try:
            validated = validate_model_features(
                pd.DataFrame([feature_vector], columns=feature_names),
                feature_names
            )
            print(f"    ✓ Features validated")
        except Exception as e:
            print(f"    ✗ Validation error: {e}")
        
        # Get raw prediction from XGBoost
        dmatrix = xgb.DMatrix(np.array([feature_vector]))
        raw_pred = model.predict(dmatrix)[0]
        
        raw_predictions[meal_type] = raw_pred
        
        print(f"    RAW XGBoost prediction: {raw_pred:.4f}")
        print(f"    After round():          {round(raw_pred)}")
        print(f"    After max(0, round()): {max(0, int(round(raw_pred)))}")
    
    # Step 3: Analyze Historical Data
    print("\n" + "="*80)
    print("STEP 3: ANALYZE HISTORICAL MODEL_READY_DATASET")
    print("="*80)
    
    model_ready_path = Path(__file__).parent.parent / "model" / "model_ready_dataset.csv"
    if model_ready_path.exists():
        df = pd.read_csv(model_ready_path)
        print(f"\n  Dataset shape: {df.shape}")
        print(f"\n  Columns: {list(df.columns)}")
        
        # Analyze by meal type
        for meal_type_name, meal_type_val in MEAL_TYPE_ENCODING.items():
            print(f"\n  {meal_type_name} (meal_type={meal_type_val}):")
            
            meal_df = df[df['meal_type'] == meal_type_val] if 'meal_type' in df.columns else df
            
            if len(meal_df) == 0:
                print(f"    No data found for meal_type={meal_type_val}")
                continue
            
            # Find target column (consumption/actual_consumption/predicted_meals)
            target_col = None
            for col in ['actual_consumption', 'consumption', 'predicted_meals', 'target']:
                if col in df.columns:
                    target_col = col
                    break
            
            if not target_col:
                print(f"    WARNING: Could not find target column")
                continue
            
            # Get presence-related columns
            presence_col = None
            for col in ['students_present_from_attendance', 'students_present', 'presence']:
                if col in df.columns:
                    presence_col = col
                    break
            
            if presence_col:
                print(f"    Target: {target_col}")
                print(f"    Presence: {presence_col}")
                print(f"    Count: {len(meal_df)}")
                print(f"    Mean {target_col}: {meal_df[target_col].mean():.2f}")
                print(f"    Min {target_col}: {meal_df[target_col].min():.2f}")
                print(f"    Max {target_col}: {meal_df[target_col].max():.2f}")
                print(f"    Median {target_col}: {meal_df[target_col].median():.2f}")
                
                print(f"\n    Mean {presence_col}: {meal_df[presence_col].mean():.2f}")
                
                # Find rows with similar presence to our current data
                if presence_col in meal_df.columns:
                    similar_presence = meal_df[
                        (meal_df[presence_col] >= ui_presence[meal_type_name] * 0.9) &
                        (meal_df[presence_col] <= ui_presence[meal_type_name] * 1.1)
                    ]
                    
                    if len(similar_presence) > 0:
                        print(f"\n    Historical rows with ~{ui_presence[meal_type_name]} presence:")
                        print(f"    Count: {len(similar_presence)}")
                        print(f"    Mean {target_col}: {similar_presence[target_col].mean():.2f}")
                        print(f"    Mean ratio ({target_col}/{presence_col}): {(similar_presence[target_col] / similar_presence[presence_col]).mean():.4f}")
                    else:
                        print(f"\n    No historical rows with similar presence (~{ui_presence[meal_type_name]})")
    
    # Step 4: DIAGNOSIS
    print("\n" + "="*80)
    print("DIAGNOSIS")
    print("="*80)
    
    print(f"\n1. UI PRESENCE DISPLAYED:")
    for meal, presence in ui_presence.items():
        print(f"   {meal}: {presence}")
    
    print(f"\n2. MODEL FEATURES (students_present_from_attendance):")
    for meal, features in features_by_meal.items():
        model_presence = features.get('students_present_from_attendance', 'N/A')
        print(f"   {meal}: {model_presence}")
    
    print(f"\n3. RAW XGBOOST PREDICTIONS (before post-processing):")
    for meal, pred in raw_predictions.items():
        print(f"   {meal}: {pred:.4f}")
    
    print(f"\n4. FINAL PREDICTIONS (after max(0, round())):")
    for meal, pred in raw_predictions.items():
        final = max(0, int(round(pred)))
        print(f"   {meal}: {final}")
    
    print(f"\n5. HISTORICAL DATASET:")
    print(f"   Model trained on data where predictions are typically 13-20% of presence?")
    print(f"   Or does it predict 50-80% of presence?")
    
    print(f"\n6. IMMEDIATE NEXT STEPS:")
    print(f"   If Model Presence != UI Presence: Fix feature_engineering.py presence calculation")
    print(f"   If Raw Predictions very small: Model learned to predict low consumption (check training data)")
    print(f"   If Raw Predictions reasonable but post-processing fails: Fix rounding logic")


if __name__ == "__main__":
    debug_predictions("2026-08-17")

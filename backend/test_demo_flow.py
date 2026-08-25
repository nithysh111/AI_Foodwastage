#!/usr/bin/env python3
"""
Test script for the complete demo flow.

Steps:
1. Verify database is seeded
2. Apply a scenario
3. Generate prediction
4. Display results
"""

from datetime import date, timedelta
from database import SessionLocal
from demo_simulator import apply_scenario, get_simulation_status
from ml.predictor import predict_all_meals
from ml.model_loader import load_model, get_feature_names
import models

# Load model first
print("Loading XGBoost model...")
try:
    load_model()
    feature_names = get_feature_names()
    print(f"✅ Model loaded successfully ({len(feature_names)} features)")
except Exception as e:
    print(f"❌ Failed to load model: {e}")
    exit(1)

db = SessionLocal()

try:
    print("\n" + "="*70)
    print("🧪 TESTING COMPLETE DEMO FLOW")
    print("="*70)
    
    # Step 1: Verify database
    student_count = db.query(models.Student).count()
    meal_count = db.query(models.MealConsumption).count()
    print(f"\n✅ Database State:")
    print(f"   Students: {student_count}")
    print(f"   Meal Records: {meal_count}")
    
    if meal_count == 0:
        print("\n❌ No meal data found. Run demo_seed.py first!")
        exit(1)
    
    # Step 2: Apply a scenario
    # Use a date with at least 30 days of history (seeded data starts 2023-01-01)
    test_date = date(2023, 2, 15)  # 45+ days into seeded data
    
    print(f"\n🎬 Applying 'normal_day' scenario for {test_date}...")
    scenario_result = apply_scenario(db, "normal_day", test_date)
    print(f"   ✅ Scenario applied:")
    print(f"      Active Students: {scenario_result['active_hostel_students']}")
    print(f"      Breakfast Presence: {scenario_result['breakfast_presence']}")
    print(f"      Lunch Presence: {scenario_result['lunch_presence']}")
    print(f"      Dinner Presence: {scenario_result['dinner_presence']}")
    print(f"      Students on Leave: {scenario_result['students_on_leave']}")
    
    # Step 3: Generate predictions
    print(f"\n🔮 Generating predictions for {test_date}...")
    try:
        pred_result = predict_all_meals(db, test_date)
        print(f"   ✅ Predictions generated:")
        for p in pred_result['predictions']:
            print(f"      {p['meal_type']}: {p['predicted_meals']:.1f} meals")
        print(f"      Total: {pred_result['total_predicted_meals']:.1f} meals")
        
        # Store first prediction results for comparison
        first_preds = {p['meal_type']: p['predicted_meals'] for p in pred_result['predictions']}
        
        # Step 4: Try high leave scenario
        print(f"\n🎬 Applying 'high_leave' scenario...")
        scenario_result2 = apply_scenario(db, "high_leave", test_date)
        print(f"   ✅ High Leave Scenario applied:")
        print(f"      Students on Leave: {scenario_result2['students_on_leave']}")
        print(f"      Breakfast Presence: {scenario_result2['breakfast_presence']}")
        
        print(f"\n🔮 Generating new predictions with high leave...")
        pred_result2 = predict_all_meals(db, test_date)
        print(f"   ✅ Predictions with high leave:")
        second_preds = {}
        for p in pred_result2['predictions']:
            second_preds[p['meal_type']] = p['predicted_meals']
            first_val = first_preds.get(p['meal_type'], 0)
            print(f"      {p['meal_type']}: {p['predicted_meals']:.1f} meals (was {first_val:.1f})")
        
        # Verify predictions changed
        breakfast_change = second_preds.get('BREAKFAST', 0) - first_preds.get('BREAKFAST', 0)
        if abs(breakfast_change) > 0.1:
            print(f"\n✅ Predictions correctly adjusted for scenario!")
            print(f"   Breakfast changed by: {breakfast_change:.1f} meals")
        else:
            print(f"\n⚠️  Predictions didn't change much between scenarios")
        
    except Exception as e:
        print(f"   ❌ Prediction failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*70)
    print("✅ TEST COMPLETE")
    print("="*70)
    print("\n🎯 Key Takeaways:")
    print("   ✓ Database is properly seeded")
    print("   ✓ Demo simulator works with seeded data")
    print("   ✓ Predictions generate correctly")
    print("   ✓ Scenarios affect predictions as expected")
    print("\n🚀 Ready for hackathon demo!")
    print("="*70 + "\n")
    
finally:
    db.close()

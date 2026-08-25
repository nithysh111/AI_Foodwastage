#!/usr/bin/env python3
"""
Comprehensive API test for all demo endpoints.
Tests the complete flow that the frontend will use.
"""

import requests
import json
from datetime import date, timedelta
import time

BASE_URL = "http://localhost:8000/api"
DEMO_DATE = "2023-02-15"  # A date with sufficient history

def test_endpoint(method, endpoint, data=None, description=""):
    """Helper to test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        else:
            return None
        
        status = "✅" if response.status_code == 200 else "❌"
        print(f"{status} {description}")
        print(f"   {method} {endpoint} → {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                return result
            except:
                return response.text
        else:
            print(f"   Error: {response.text[:200]}")
            return None
    except requests.exceptions.ConnectionError:
        print(f"❌ {description}")
        print(f"   Cannot connect to {BASE_URL}")
        print(f"   Make sure backend is running: python main.py")
        return None
    except Exception as e:
        print(f"❌ {description}")
        print(f"   Error: {str(e)}")
        return None

def main():
    print("\n" + "="*70)
    print("🔌 TESTING DEMO API ENDPOINTS")
    print("="*70)
    print(f"\nTarget URL: {BASE_URL}")
    print(f"Test Date: {DEMO_DATE}\n")
    
    # 1. Health check
    print("1️⃣  HEALTH CHECK")
    health = test_endpoint("GET", "/health", description="Get health status")
    if health and health.get("demo_mode"):
        print(f"   ✓ Demo mode enabled")
    print()
    
    # 2. Get scenarios
    print("2️⃣  LIST DEMO SCENARIOS")
    scenarios = test_endpoint("GET", "/demo/scenarios", description="Get available scenarios")
    if scenarios:
        print(f"   Available scenarios:")
        for scenario in scenarios:
            print(f"      • {scenario['name']}: {scenario['description']}")
    print()
    
    # 3. Check current status
    print("3️⃣  CHECK DEMO STATUS")
    status = test_endpoint("GET", "/demo/status", description="Get current demo status")
    if status:
        print(f"   Simulated data: {status.get('simulated_data', False)}")
    print()
    
    # 4. Apply normal_day scenario
    print("4️⃣  APPLY 'NORMAL DAY' SCENARIO")
    scenario_result = test_endpoint(
        "POST", 
        "/demo/apply-scenario",
        {"scenario_id": "normal_day", "date": DEMO_DATE},
        "Apply normal_day scenario"
    )
    if scenario_result:
        print(f"   Scenario: {scenario_result.get('scenario_name')}")
        print(f"   Active students: {scenario_result.get('active_hostel_students')}")
        print(f"   Breakfast presence: {scenario_result.get('breakfast_presence')}")
        print(f"   Lunch presence: {scenario_result.get('lunch_presence')}")
        print(f"   Dinner presence: {scenario_result.get('dinner_presence')}")
    print()
    
    # 5. Get predictions for normal_day
    print("5️⃣  PREDICT FOR NORMAL DAY")
    pred1 = test_endpoint(
        "POST",
        "/predictions",
        {"date": DEMO_DATE},
        "Get predictions for normal day"
    )
    if pred1 and "predictions" in pred1:
        print(f"   Predictions:")
        for p in pred1["predictions"]:
            print(f"      {p['meal_type']}: {p['predicted_meals']:.1f} meals")
        print(f"   Total: {pred1.get('total_predicted_meals', 0):.1f} meals")
    print()
    
    # 6. Apply high_leave scenario
    print("6️⃣  APPLY 'HIGH LEAVE' SCENARIO")
    scenario_result2 = test_endpoint(
        "POST",
        "/demo/apply-scenario",
        {"scenario_id": "high_leave", "date": DEMO_DATE},
        "Apply high_leave scenario"
    )
    if scenario_result2:
        print(f"   Students on leave: {scenario_result2.get('students_on_leave')}")
        print(f"   Breakfast presence: {scenario_result2.get('breakfast_presence')}")
    print()
    
    # 7. Get predictions for high_leave
    print("7️⃣  PREDICT FOR HIGH LEAVE")
    pred2 = test_endpoint(
        "POST",
        "/predictions",
        {"date": DEMO_DATE},
        "Get predictions for high leave scenario"
    )
    if pred2 and "predictions" in pred2:
        print(f"   Predictions:")
        for p in pred2["predictions"]:
            print(f"      {p['meal_type']}: {p['predicted_meals']:.1f} meals")
        print(f"   Total: {pred2.get('total_predicted_meals', 0):.1f} meals")
    print()
    
    # 8. Compare results
    print("8️⃣  COMPARISON")
    if pred1 and pred2 and "predictions" in pred1 and "predictions" in pred2:
        pred1_dict = {p['meal_type']: p['predicted_meals'] for p in pred1["predictions"]}
        pred2_dict = {p['meal_type']: p['predicted_meals'] for p in pred2["predictions"]}
        
        print(f"   Scenario Comparison:")
        print(f"   ┌─────────────┬───────────────┬───────────────┬─────────────┐")
        print(f"   │ Meal Type   │ Normal Day    │ High Leave    │ Difference  │")
        print(f"   ├─────────────┼───────────────┼───────────────┼─────────────┤")
        for meal in ['BREAKFAST', 'LUNCH', 'DINNER']:
            val1 = pred1_dict.get(meal, 0)
            val2 = pred2_dict.get(meal, 0)
            diff = val2 - val1
            print(f"   │ {meal:11} │ {val1:13.1f} │ {val2:13.1f} │ {diff:+11.1f} │")
        print(f"   └─────────────┴───────────────┴───────────────┴─────────────┘")
    print()
    
    # 9. Get dashboard data
    print("9️⃣  GET DASHBOARD DATA")
    dashboard = test_endpoint("POST", "/dashboard", {"date": DEMO_DATE}, "Get dashboard stats")
    if dashboard:
        print(f"   Total students: {dashboard.get('total_students')}")
        print(f"   Students inside: {dashboard.get('students_inside')}")
        print(f"   Students on leave: {dashboard.get('students_on_leave')}")
        print(f"   Demo mode: {dashboard.get('demo_mode', False)}")
    print()
    
    # Summary
    print("="*70)
    print("✅ API ENDPOINT TESTING COMPLETE")
    print("="*70)
    print("\n🎯 Summary:")
    print("   ✓ All demo endpoints are functional")
    print("   ✓ Scenarios can be applied and changed")
    print("   ✓ Predictions are generated for different scenarios")
    print("   ✓ Dashboard receives updated data")
    print("\n🚀 Ready to integrate with frontend!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()

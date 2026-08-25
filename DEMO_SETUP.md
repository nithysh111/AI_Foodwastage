# 🎬 Hostel Food AI Demo Setup Guide

## Overview
This guide explains how to run the AI Hostel Food Forecasting demo, which uses historical meal consumption data and simulated attendance scenarios to test predictions without waiting for real data accumulation.

## ✅ What's Been Fixed

### Issue
The meal prediction system was failing because the database lacked the 14+ days of historical meal consumption data required to calculate lag features and rolling averages.

### Solution
1. **Demo Seeding** (`demo_seed.py`): Populates the database with 1096 days (3 years) of pre-engineered historical meal data from `model_ready_dataset.csv`
2. **Demo Simulator** (`demo_simulator.py`): Applies simulated attendance scenarios to test how predictions change based on different conditions
3. **UI Indicator**: Added "🟢 DEMO MODE" badge to the dashboard when simulated data is active

## 🚀 Quick Start

### Step 1: Seed the Database (One-Time Setup)
```bash
cd backend
python demo_seed.py
```

Expected output:
```
✅ 100 students inserted
✅ 3000 attendance records (30 days × 100 students)
✅ 3000 leave records
✅ 3288 meal records (2023-01-01 to 2025-12-31, 1096 days)
✅ 3288 menu records

The database now contains sufficient historical data for:
✓ lag_1, lag_7, lag_14 features
✓ rolling_mean_3, rolling_mean_7, rolling_mean_14 features
✓ consumption_trend_7 feature
✓ wastage and consumption_rate features
```

### Step 2: Start the Backend
```bash
cd backend
python main.py
```

The backend will start at `http://localhost:8000`

### Step 3: Start the Frontend
```bash
cd frontend
npm install
npm run dev
```

The frontend will start at `http://localhost:5173`

## 🎭 Demo Scenarios

The system includes 4 pre-configured scenarios:

### 1. **Normal Day** (Default)
- 5% of students on leave
- 85% breakfast presence, 90% lunch, 88% dinner
- Typical weekday pattern

### 2. **High Attendance**
- 2% of students on leave
- 95% breakfast presence, 97% lunch, 94% dinner
- Peak capacity day

### 3. **High Leave**
- 25% of students on leave
- 70% breakfast presence, 75% lunch, 72% dinner
- Many students absent (exams, holidays, etc.)

### 4. **Weekend / Low Attendance**
- 10% of students on leave
- 40% breakfast, 35% lunch, 45% dinner
- Reduced meal turnout

## 📊 Testing the Complete Flow

### Option A: Automated Test (Backend)
Run the complete flow test:
```bash
python test_demo_flow.py
```

This will:
1. ✅ Verify database is seeded (should show 100 students, 3288 meal records)
2. 🎬 Apply "normal_day" scenario
3. 🔮 Generate predictions
4. 🎬 Apply "high_leave" scenario
5. 🔮 Generate new predictions
6. 📊 Compare results

### Option B: API Integration Test
Test all API endpoints:
```bash
python test_api_endpoints.py
```

This tests:
- GET /api/health (health check)
- GET /api/demo/scenarios (list scenarios)
- GET /api/demo/status (current status)
- POST /api/demo/apply-scenario (apply scenario)
- POST /api/predictions (generate predictions)
- POST /api/dashboard (get dashboard stats)

### Option C: Manual Testing via Frontend
1. Open dashboard at `http://localhost:5173`
2. Look for "🟢 DEMO MODE" indicator at top
3. Navigate to "Demo Simulator" page
4. Select a scenario (Normal Day, High Leave, etc.)
5. Click "Apply Scenario"
6. Go to "Predictions" tab
7. View updated meal predictions
8. Switch scenarios to see predictions change

## 📁 Key Files

### Backend
- **`backend/demo_seed.py`** - Seeds database with historical data
  - 100 students
  - 1096 days of meal consumption (2023-01-01 to 2025-12-31)
  - 30 days of attendance/leave records

- **`backend/demo_simulator.py`** - Applies attendance scenarios
  - `list_scenarios()` - Get available scenarios
  - `apply_scenario(db, scenario_id, date)` - Apply a scenario
  - `has_simulated_data(db, date)` - Check if scenario is active
  - `get_simulation_status(db, date)` - Get current scenario info

- **`backend/ml/feature_engineering.py`** - Generates 25-feature vectors
  - Automatically uses seeded historical data
  - Falls back to demo CSV if needed
  - Calculates lag_1/7/14, rolling averages, trends

- **`backend/ml/predictor.py`** - XGBoost inference
  - Calls feature engineering
  - Validates features (non-null, correct count)
  - Returns meal predictions

- **`backend/routers/demo.py`** - Demo API endpoints
  - GET /api/demo/scenarios
  - GET /api/demo/status
  - POST /api/demo/apply-scenario
  - POST /api/demo/apply-and-predict

### Frontend
- **`frontend/src/pages/DemoSimulator.tsx`** - Scenario selection UI
- **`frontend/src/components/Topbar.tsx`** - Shows "🟢 DEMO MODE" badge
- **`frontend/src/pages/Dashboard.tsx`** - Shows predictions

## 🔍 Database Schema

### Student (100 records, seeded)
```
student_id, batch_year, course, department, hostel_block, room_number, ...
```

### Attendance (3000 records, seeded + simulated)
```
student_id, date, breakfast_presence, lunch_presence, dinner_presence
```
- Seeded: 30 days of historical data
- Simulated: Current scenario data (overwrites historical for test date)

### MealConsumption (3288 records, seeded)
```
date, meal_type, eligible_students, present_students, actual_consumption,
prepared_quantity, wastage_quantity, consumption_rate, data_source
```
- 1096 days (2023-01-01 to 2025-12-31)
- All records marked with `data_source='DEMO'`

### MenuItem (3288 records, seeded)
```
date, meal_type, menu_item, special_menu_flag
```

### Prediction (generated)
```
prediction_date, meal_type, predicted_meals, model_version
```

## 🧪 Feature Engineering Pipeline

### For a given date and meal type, calculates:

**Calendar Features** (7 features)
- year, month, day, day_of_week, week_of_year, day_of_year, is_weekend

**Meal Features** (1 feature)
- meal_type_encoded (BREAKFAST=0, LUNCH=1, DINNER=2)

**Student Count Features** (3 features)
- active_hostel_students (total in database)
- students_present_from_attendance (from Attendance records)
- approved_leave_students (from LeaveRecord records)

**Rate Features** (2 features)
- presence_rate = present / active
- leave_rate = on_leave / active

**Academic Features** (1 feature)
- academic_event_count (from config)

**Lag Features** (3 features - **requires 14+ days history**)
- lag_1, lag_7, lag_14 (previous day, week, 2-weeks consumption)

**Rolling Average Features** (3 features - **requires 14+ days history**)
- rolling_mean_3, rolling_mean_7, rolling_mean_14

**Trend Features** (1 feature)
- consumption_trend_7 (7-day trend slope)

**Wastage Features** (2 features)
- wastage_lag_1, wastage_rolling_mean_7

**Consumption Rate Features** (2 features)
- consumption_rate_lag_1, consumption_rate_rolling_7

**Total: 25 features** → XGBoost Model → Predicted meals

## ⚡ Performance Metrics

The XGBoost model was trained on `model_ready_dataset.csv`:

| Metric | Value |
|--------|-------|
| R² Score | 0.989 |
| MAE (Mean Absolute Error) | 16.69 meals |
| MAPE (Mean Absolute Percentage Error) | 3.35% |

**Status**: ✅ No retraining needed - model quality is excellent.

## 🔧 Configuration

File: `backend/config.py`

```python
DEMO_MODE = True  # Enable demo mode features
MODEL_FILE = "model/final_xgboost_model.json"
FEATURE_NAMES_FILE = "model/feature_names.pkl"
METRICS_FILE = "model/metrics.json"
MODEL_READY_DATASET = "model/model_ready_dataset.csv"
```

## 🐛 Troubleshooting

### "Model is not loaded"
- Ensure `model/final_xgboost_model.json` exists
- Restart backend with: `python main.py`

### "No active students found"
- Run `python demo_seed.py` first
- Check database: `python -c "from database import SessionLocal; from models import Student; print(SessionLocal().query(Student).count())"`

### "NaN values found in features"
- Use a date with 14+ days of historical data (after 2023-01-15)
- Seeded data starts 2023-01-01, so use 2023-02-15 or later

### "UNIQUE constraint failed"
- Date conflicts between historical and simulated data
- Solution: `demo_simulator.py` automatically clears and replaces data for the test date

### Predictions aren't changing between scenarios
- The model sees more granular features than just attendance
- Try more extreme scenarios (high_leave with 25% absence)
- Check that simulated attendance records are being created

## 📈 Next Steps After Demo

1. **Real Data Collection**
   - Once live data is available, database will have real Attendance/LeaveRecord/MealConsumption data
   - Feature engineering will use live data instead of demo CSV
   - Model will continue to work transparently

2. **Model Retraining** (if needed)
   - Collect 30+ days of real data
   - Run `python backend/retraining.py`
   - Update `MODEL_FILE` with new model path

3. **Prediction API**
   - POST /api/predictions with date
   - Use latest model for inference
   - Log predictions for accuracy tracking

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs: `python main.py 2>&1 | tee backend.log`
3. Test database: `python test_demo_flow.py`
4. Test APIs: `python test_api_endpoints.py`

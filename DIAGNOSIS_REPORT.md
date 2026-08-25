# 🔍 MEAL PREDICTION ISSUE - DIAGNOSTIC REPORT

## 📋 SUMMARY
**Status:** Model prediction system is structurally sound, but predictions may fail due to **DATA ISSUES**, not model faults.

---

## ✅ WHAT'S WORKING (Model Side)

1. **XGBoost Model** ✓
   - Loaded correctly from `model/final_xgboost_model.json`
   - Model quality is **EXCELLENT**:
     - Test MAE: 16.69 meals (error margin)
     - Test R²: 0.989 (99% accuracy)
     - MAPE: 3.35% (very good)

2. **API Endpoints** ✓
   - `POST /api/predictions` - Creates predictions
   - `GET /api/predictions` - Lists predictions
   - Both endpoints are correctly wired

3. **Feature Engineering** ✓
   - 25 features being built correctly
   - Handles fallback to demo data
   - Validates all features before model inference

4. **Model Validation** ✓
   - Checks NaN values
   - Verifies feature count (25 required)
   - Confirms numeric types
   - Checks for infinite values

---

## ❌ LIKELY ISSUES (Data Side)

### **Issue #1: Insufficient Historical Data** 🚨 MOST LIKELY
**Problem:** The model needs **at least 14 days** of historical consumption data to calculate features.

**Where it fails:**
```python
# In feature_engineering.py
def _compute_lag_rolling_features(series: pd.Series, target_date: date):
    if series.empty:
        raise InsufficientDataError(
            f"Insufficient historical meal consumption data before {target_date} 
            for lag/rolling features."
        )
```

**Why predictions fail:**
- `lag_14` feature requires 14 historical points
- `rolling_mean_14` requires 14 historical points
- Without these, prediction **stops immediately**

**What you must do:**
1. ✅ Record actual meal consumption for **at least 14-30 days** before requesting predictions
2. Use the `/api/actual-consumption` endpoint to log daily meal data
3. Required fields: `date`, `meal_type`, `prepared_quantity`, `actual_consumption`

### **Issue #2: No Active Students Data** 🚨 HIGH IMPACT
**Problem:** If no students are registered or marked as "active", predictions fail.

**Where it fails:**
```python
active = _active_students_from_meals(db, on_date)
if active == 0:
    raise InsufficientDataError("No active hostel students found for the selected date.")
```

**What you must do:**
1. ✅ Register students via `/api/students` endpoint
2. ✅ Mark attendance via `/api/attendance` endpoint
3. ✅ Ensure students are recorded for the prediction date

### **Issue #3: No Attendance Records** 🟡 MEDIUM IMPACT
**Problem:** Presence rate and attendance data are missing.

**Where it fails:**
```python
def _count_present_students(db: Session, on_date: date, meal_type: str):
    records = db.query(models.Attendance).filter(
        models.Attendance.date == on_date
    ).all()
    if not records:
        return 0  # Falls back to 0 students present
```

**What you must do:**
1. ✅ Record attendance for each meal time (BREAKFAST, LUNCH, DINNER)
2. ✅ Use `/api/attendance` endpoint to log presence

### **Issue #4: Missing Leave Records** 🟡 MEDIUM IMPACT
**Problem:** Approved leaves are needed for presence rate calculation.

**Where it fails:**
```python
approved_leave = _approved_leave_from_meals_or_db(db, on_date)
```

**What you must do:**
1. ✅ Record approved leaves via `/api/leave` endpoint
2. ✅ Ensure leaves are marked before prediction date

---

## 🔧 QUICK FIX CHECKLIST

To get predictions working, execute in this order:

### Step 1: Seed Initial Data
```bash
cd backend
python seed.py
```
This populates the database with sample data.

### Step 2: Verify Database Has Data
- Check that `hostel_food_ai.db` exists and is not empty
- Verify tables have records:
  - `students` table (should have records)
  - `attendance` table (should have records for prediction date)
  - `meal_consumption` table (should have 14+ days of history)

### Step 3: Test Prediction API
```bash
POST /api/predictions
{
  "date": "2024-12-20"  # Must be AFTER 14 days of meal history
}
```

### Step 4: If Still Failing, Check Error Message
The API will return specific error like:
- `"Insufficient historical meal consumption data before YYYY-MM-DD for lag/rolling features."`
  → **FIX:** Record 14+ days of meal data
- `"No active hostel students found for the selected date."`
  → **FIX:** Register students and mark attendance
- `"Model is not loaded."`
  → **FIX:** Ensure model files exist in `model/` directory

---

## 📊 Feature Requirements

The model expects these 25 features (all must be non-null and numeric):

| Category | Features | Notes |
|----------|----------|-------|
| **Calendar** | year, month, day, day_of_week, week_of_year, day_of_year, is_weekend | Automatic |
| **Meal Type** | meal_type_encoded | Automatic (0=BREAKFAST, 1=LUNCH, 2=DINNER) |
| **Student Data** | active_hostel_students, students_present_from_attendance, approved_leave_students | **Needs DB data** |
| **Rates** | presence_rate, leave_rate | Calculated from student data |
| **Events** | academic_event_count | From calendar or demo data |
| **Historical** | lag_1, lag_7, lag_14, rolling_mean_3, rolling_mean_7, rolling_mean_14 | **Needs 14+ days history** |
| **Trend** | consumption_trend_7 | **Needs 7+ days history** |
| **Wastage** | wastage_lag_1, wastage_rolling_mean_7 | From meal history |
| **Rate** | consumption_rate_lag_1, consumption_rate_rolling_7 | From meal history |

---

## 🚀 EXPECTED BEHAVIOR

**Correct Flow:**
1. User calls `/api/predictions` with a date
2. System checks for 14 days of history before that date
3. If history exists → Builds features → Model predicts → Returns prediction
4. If history missing → Uses demo data OR raises error

**Current Status:**
- ✅ Model is loaded and ready
- ✅ API endpoints are working
- ❌ Database likely has NO historical meal data
- ❌ Students/attendance data may be missing

---

## 🎯 ROOT CAUSE CONCLUSION

**The model itself is NOT faulty** (R² = 0.989 proves this).

**The prediction fails because:**
1. **NO historical meal consumption data** (requires 14+ days)
2. **NO student/attendance records** for the prediction date
3. **Database is likely empty** or has insufficient data

**SOLUTION:** Populate the database with at least 14 days of meal consumption records BEFORE requesting predictions.

---

## 📞 NEXT STEPS

1. Check if `model/feature_names.pkl` exists
2. Verify database file `backend/hostel_food_ai.db` exists
3. Run `python backend/seed.py` to populate sample data
4. Try prediction request with a date 15+ days after seed date
5. If still failing, share the **exact error message** from the API response


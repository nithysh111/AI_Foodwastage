# 🔍 DASHBOARD PREDICTION DISPLAY BUG — ROOT CAUSE ANALYSIS

## Problem Statement
Dashboard displays BREAKFAST=0, LUNCH=0, DINNER=0, TOTAL=0 even though:
- Predictions API working correctly
- XGBoost model loaded and generating values
- Demo Simulator displaying predictions correctly
- Predictions page displaying predictions correctly

---

## Root Cause: WRONG API ENDPOINT CALLED

### Backend Endpoints (backend/routers/predictions.py)

**1. POST /api/predictions** (Line 14-19)
```python
@router.post("", response_model=PredictionResponse)
def create_predictions(payload: PredictionRequest, db: Session = Depends(get_db)):
    result = predict_all_meals(db, payload.date)  # ✓ GENERATES fresh predictions
    return PredictionResponse(**result)
```

**Returns:**
```typescript
PredictionResponse {
  date: "2026-10-28"
  predictions: [
    { meal_type: "BREAKFAST", predicted_meals: 0 },
    { meal_type: "LUNCH", predicted_meals: 242 },
    { meal_type: "DINNER", predicted_meals: 230 }
  ]
  total_predicted_meals: 472
}
```

✅ This endpoint **GENERATES** fresh predictions on demand

---

**2. GET /api/predictions** (Line 22-30)
```python
@router.get("", response_model=list[PredictionRecordResponse])
def list_predictions(
    skip: int = 0,
    limit: int = Query(default=100, le=500),
    on_date: date | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_predictions(db, skip=skip, limit=limit, on_date=on_date)
```

**Returns:**
```typescript
PredictionRecord[] {
  // Only returns records that were previously SAVED to database
  // If no predictions saved for today → returns []
}
```

❌ This endpoint only **RETRIEVES** stored records (empty if nothing saved)

---

## Data Flow Comparison

### ✅ WORKING: Predictions Page (frontend/src/pages/Predictions.tsx)
```typescript
// Line 24-28
const generate = async () => {
    setLoading(true)
    try {
      const data = await api.generatePrediction(date)  // ← POST /api/predictions
      setResult(data)
    }
}

// Line 52-56: Renders predictions
{result.predictions.map((p) => (
  <PredictionCard 
    predicted={p.predicted_meals}  // ← Gets value from response
  />
))}
```

**Result:** Shows correct predictions ✅

---

### ✅ WORKING: Demo Simulator (frontend/src/pages/DemoSimulator.tsx)
```typescript
// Line 77-88
const applyAndPredict = async () => {
    const result = await api.applyAndPredict(date)  // ← POST /api/demo/apply-and-predict
    setPrediction(result)
}

// Line 316-322: Renders predictions
{prediction.predictions.map((p) => (
  <PredictionCard
    predicted={p.predicted_meals}  // ← Gets value from response
  />
))}
```

**Result:** Shows correct predictions ✅

---

### ❌ BROKEN: Dashboard (frontend/src/pages/Dashboard.tsx)
```typescript
// Line 17 - THE BUG IS HERE!
const { data: predictions, reload: reloadPreds } = useApi(
  () => api.predictions(today),  // ← GET /api/predictions (wrong endpoint!)
  [today]
)

// Line 20: Tries to extract predictions
const predMap = Object.fromEntries(
  (predictions || []).map((p) => [p.meal_type, p.predicted_meals])
)
const total = (predictions || []).reduce((s, p) => s + p.predicted_meals, 0)

// Line 71: Displays values
{['BREAKFAST', 'LUNCH', 'DINNER'].map((m) => (
  <PredictionCard 
    predicted={Math.round(predMap[m] || 0)}  // ← predMap is empty, so shows 0
  />
))}
```

**Problem:**
- Calls GET /api/predictions which returns empty array (no stored records)
- `predictions` = [] (empty)
- `predMap` = {} (empty)
- All values default to 0
- Total shows 0

**Result:** Shows all zeros ❌

---

## The Fix

### Current Code (WRONG)
```typescript
const { data: predictions, reload: reloadPreds } = useApi(
  () => api.predictions(today),  // ← GET endpoint (historical records only)
  [today]
)
```

### Fixed Code (CORRECT)
```typescript
const { data: predictions, reload: reloadPreds } = useApi(
  () => api.generatePrediction(today),  // ← POST endpoint (generates fresh)
  [today]
)
```

---

## Type Change

### Before (GET /api/predictions)
```typescript
predictions: PredictionRecord[]
// Each element: { id, prediction_date, meal_type, predicted_meals, ... }
// Array only has data if records were previously saved
```

### After (POST /api/predictions)
```typescript
predictions: PredictionResponse
// { date, predictions[], total_predicted_meals, ... }
// Always generates fresh predictions
```

### Handling the Type Change

The code accessing `predictions` needs slight adjustment:

**Before:**
```typescript
const predMap = Object.fromEntries(
  (predictions || []).map((p) => [p.meal_type, p.predicted_meals])
)
const total = (predictions || []).reduce((s, p) => s + p.predicted_meals, 0)
```

**After:**
```typescript
const predMap = Object.fromEntries(
  (predictions?.predictions || []).map((p) => [p.meal_type, p.predicted_meals])
)
const total = predictions?.total_predicted_meals ?? 0
```

---

## Impact Analysis

| Component | Affected? | Fix Required |
|-----------|-----------|-------------|
| Predictions page | NO | ✓ Already working |
| Demo Simulator | NO | ✓ Already working |
| Dashboard | YES | ✓ Need to fix |
| Backend model | NO | ✓ No changes needed |
| Frontend API | NO | ✓ Already correct |

---

## Why This Happened

1. Dashboard was written to show "stored prediction records"
2. But in production, users want to see **generated predictions**
3. The code never calls the POST endpoint (which generates predictions)
4. So it only retrieves empty historical records

**Comparison:**
- Predictions page: Always generates fresh predictions ✓
- Demo Simulator: Always generates fresh predictions ✓
- Dashboard: Never generates - only retrieves stale records ✗

---

## Files to Change

- **frontend/src/pages/Dashboard.tsx**
  - Line 17: Change API call
  - Lines 20-21: Adjust data extraction
  - No other changes needed

---

## Verification After Fix

After applying the fix, Dashboard will:
1. Call `generatePrediction(today)` on mount and when date changes
2. Receive fresh predictions from backend
3. Display correct BREAKFAST, LUNCH, DINNER values
4. Calculate TOTAL correctly as sum of three meals
5. Update when predictions are generated via Demo Simulator

---

## Test Scenarios

After fix, test with:
1. **Regular weekday** - Shows realistic B/L/D values
2. **Weekend** - Shows realistic B/L/D values
3. **Holiday** - Shows realistic B/L/D values
4. **After Demo Simulator** - Shows generated predictions
5. **After Predictions page** - Shows same predictions (if same date)

All should display actual values, not zeros.

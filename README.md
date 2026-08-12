# AI Hostel Food Demand Forecasting & Management System

**Tagline:** Predict Smarter. Prepare Better. Waste Less.

A hackathon-ready local web platform for hostel food demand forecasting using a pre-trained XGBoost model. The system predicts breakfast, lunch, and dinner demand, supports kitchen preparation planning, tracks actual consumption and wastage, and provides analytics and model performance insights.

> **Important:** This demo uses a **local database** and **DEMO DATA** from `model/model_ready_dataset.csv`. It is **not** connected to a live hostel management system.

## Architecture

```
React Dashboard (localhost:5173)
        ↓
FastAPI Backend (localhost:8000)
        ↓
┌───────┴───────┬──────────────┐
│   SQLite/     │  XGBoost     │  Analytics
│  PostgreSQL   │  Model (25   │
│               │  features)   │
└───────────────┴──────────────┘
```

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | Python, FastAPI, SQLAlchemy, Pydantic, XGBoost, Pandas |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Recharts |
| Database | PostgreSQL (production) / SQLite (local fallback) |
| ML | Pre-trained XGBoost Regressor (Colab) |

## Folder Structure

```
hostel-food-ai/
├── backend/          # FastAPI application
├── frontend/         # React dashboard
├── model/            # ML artifacts (DO NOT MODIFY)
│   ├── final_xgboost_model.json
│   ├── feature_names.pkl
│   ├── metrics.json
│   └── model_ready_dataset.csv
├── data/             # Optional raw CSV datasets for seeding
├── docker-compose.yml
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- (Optional) Docker for PostgreSQL

## Model Installation

Place your four Colab-trained artifacts in `model/`:

1. `final_xgboost_model.json`
2. `feature_names.pkl`
3. `metrics.json`
4. `model_ready_dataset.csv`

The application **reads** these files only — it never retrains or overwrites them.

## Environment Setup

```bash
cp .env.example .env
```

Default uses SQLite (`backend/hostel_food_ai.db`). For PostgreSQL:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/hostel_food_ai
```

Start PostgreSQL (optional):

```bash
docker-compose up -d
```

## Backend Setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
python seed.py
uvicorn main:app --reload
```

API docs: http://localhost:8000/docs

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Dashboard: http://localhost:5173

## Database Seeding

```bash
cd backend
python seed.py
```

The seed script loads:
- Raw CSVs from `data/` if available (student_master, attendance, leave, menu, meal_consumption)
- Historical meal data from `model/model_ready_dataset.csv` for demo analytics
- Model metadata from `model/metrics.json`

It does **not** fabricate student-level records when raw data is missing.

## Generate a Prediction

1. Open http://localhost:5173/predictions
2. Select a date
3. Click **Generate Prediction**
4. View breakfast, lunch, dinner, and total meal counts

Or via API:

```bash
curl -X POST http://localhost:8000/api/predictions \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-08-12"}'
```

## Enter Actual Consumption

1. Open http://localhost:5173/meals
2. Fill in date, meal type, prepared quantity, actual consumption
3. Wastage is calculated automatically
4. Compare predictions vs actuals in Analytics

## Demo Mode

When `DEMO_MODE=true` (default):
- UI shows a **DEMO DATA** badge
- Feature engineering falls back to `model_ready_dataset.csv` when live DB history is insufficient
- Clearly labeled — not presented as live hostel data

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System health check |
| GET | `/api/students` | List students |
| GET | `/api/attendance` | List attendance |
| GET | `/api/leave` | List leave records |
| GET | `/api/menu` | List menu items |
| GET | `/api/meals` | List meal consumption |
| POST | `/api/predictions` | Generate predictions |
| GET | `/api/predictions` | List stored predictions |
| POST | `/api/actual-consumption` | Record actual consumption |
| GET | `/api/analytics/demand` | Demand analytics |
| GET | `/api/analytics/wastage` | Wastage analytics |
| GET | `/api/analytics/prediction-performance` | Prediction vs actual |
| GET | `/api/model/info` | Model metadata from metrics.json |
| GET | `/api/model/feature-importance` | Top 10 features |

## ML Integration

- **25 features** loaded from `feature_names.pkl` (authoritative order)
- Feature validation before every prediction (count, order, numeric, no NaN/inf)
- Model loaded once at startup — not per request
- Negative predictions clamped to 0 and rounded to integers

## Future Real-Time Integration

```
HOSTEL MANAGEMENT SYSTEM
         ↓ REST API
    PostgreSQL
         ↓
 Feature Engineering
         ↓
   XGBoost Model
         ↓
 Food Prediction
         ↓
 Kitchen Dashboard
```

## Future Retraining

Architecture documented in `backend/ml/retraining.py`:
1. Collect actual consumption
2. Accumulate new observations
3. Rebuild training dataset
4. Train candidate model
5. Evaluate and compare
6. Deploy only if improved

Automatic retraining is **disabled** in demo mode.

## Hackathon Demo Flow (3 minutes)

1. **Dashboard** — KPIs, today's predicted meals, charts
2. **Food Prediction** — select date, generate forecast
3. **Kitchen** — large preparation plan for staff
4. **Analytics** — demand trends, wastage, prediction error
5. **Model Performance** — validation/test metrics, feature importance
6. **Meals** — enter actual consumption, show prediction vs actual

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Model not loaded | Ensure 4 files exist in `model/` and restart backend |
| Prediction fails | Run `python seed.py` to load historical meal data |
| Database error | Check `DATABASE_URL` in `.env` |
| CORS error | Ensure frontend proxy or `CORS_ORIGINS` includes localhost:5173 |
| Empty student pages | Add raw CSVs to `data/` and re-run seed |

## Known Limitations

- Not connected to live hostel management system
- Student/attendance/leave pages empty unless raw CSVs provided
- Demo mode may use historical features from model_ready_dataset.csv
- Retraining pipeline is architected but not executed automatically

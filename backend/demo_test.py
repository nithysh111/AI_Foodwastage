"""Test script for Demo Simulator: apply scenarios and run predictions.

Usage: run from project root with the backend venv activated.
"""
from datetime import date
from database import SessionLocal
from demo_simulator import apply_scenario, list_scenarios, get_simulation_status
from ml.predictor import predict_all_meals
from ml.model_loader import load_model, get_load_error, is_model_loaded


def run_test(scenario_id: str, target_date: date | None = None):
    db = SessionLocal()
    try:
        # Ensure model is loaded (when running standalone tests)
        try:
            load_model()
        except Exception:
            err = get_load_error()
            print("Model failed to load:", err)
        if not is_model_loaded():
            print("Warning: model not loaded. Predictions will fail.")

        print(f"Applying scenario: {scenario_id}")
        applied = apply_scenario(db, scenario_id, target_date)
        print("Applied result:")
        for k, v in applied.items():
            print(f"  {k}: {v}")

        status = get_simulation_status(db, applied.get("date"))
        print("Simulation status:")
        print(status)

        target = date.fromisoformat(applied.get("date"))
        print(f"Running prediction for {target}")
        preds = predict_all_meals(db, target)
        print("Prediction result:")
        print(preds)

    finally:
        db.close()


if __name__ == "__main__":
    print("Available scenarios:")
    for s in list_scenarios():
        print(f" - {s['id']}: {s['name']}")
    print('\n--- Running Normal Day test ---')
    run_test('normal_day')
    print('\n--- Running High Leave test ---')
    run_test('high_leave')

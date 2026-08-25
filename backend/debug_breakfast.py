#!/usr/bin/env python3
"""
Debug script to trace food prediction pipeline for all three meals.
Logs raw feature values, model input, and raw predictions.
"""

import logging
import sys
from datetime import date

import pandas as pd
from sqlalchemy.orm import Session

# Setup detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('breakfast_debug.log'),
    ]
)
logger = logging.getLogger(__name__)

def debug_predictions(target_date: str = "2026-08-17"):
    """Debug all meal predictions for a specific date."""
    from database import SessionLocal
    from ml.feature_engineering import build_features
    from ml.model_loader import get_model, get_feature_names, is_model_loaded
    from ml.validation import validate_model_features
    import xgboost as xgb
    
    if not is_model_loaded():
        logger.error("❌ Model not loaded!")
        return
    
    logger.info("=" * 80)
    logger.info(f"DEBUGGING PREDICTIONS FOR {target_date}")
    logger.info("=" * 80)
    
    on_date = date.fromisoformat(target_date)
    db = SessionLocal()
    model = get_model()
    feature_names = get_feature_names()
    
    logger.info(f"✓ Model loaded with {len(feature_names)} features")
    logger.info(f"Feature names: {feature_names}")
    
    for meal_type in ["BREAKFAST", "LUNCH", "DINNER"]:
        logger.info("\n" + "=" * 80)
        logger.info(f"ANALYZING {meal_type}")
        logger.info("=" * 80)
        
        try:
            # Build features
            features, demo_used = build_features(db, on_date, meal_type)
            logger.info(f"Demo data used: {demo_used}")
            logger.info(f"Features dict keys ({len(features)}): {list(features.keys())}")
            
            # Log all feature values
            logger.info(f"\nAll 25 feature values for {meal_type}:")
            for i, fname in enumerate(feature_names, 1):
                value = features.get(fname, "MISSING")
                logger.info(f"  {i:2d}. {fname:30s} = {value}")
            
            # Create DataFrame and validate
            df = pd.DataFrame([features])
            logger.info(f"\nDataFrame shape: {df.shape}")
            logger.info(f"DataFrame dtypes:\n{df.dtypes}")
            logger.info(f"DataFrame nulls:\n{df.isnull().sum()}")
            
            validated = validate_model_features(df, feature_names)
            logger.info(f"✓ Validation passed")
            logger.info(f"Validated shape: {validated.shape}")
            
            # Get raw prediction
            dmatrix = xgb.DMatrix(validated, feature_names=feature_names)
            raw_pred = float(model.predict(dmatrix)[0])
            
            logger.info(f"\n{'='*40}")
            logger.info(f"RAW PREDICTION: {raw_pred:.2f}")
            logger.info(f"ROUNDED (max(0, round)): {max(0, int(round(raw_pred)))}")
            logger.info(f"{'='*40}")
            
            # Compare features across meals
            if meal_type == "BREAKFAST":
                logger.info(f"\n💾 Stored BREAKFAST features for comparison")
                breakfast_features = features.copy()
                breakfast_raw = raw_pred
            elif meal_type == "LUNCH":
                logger.info(f"\nDIFFERENCES: BREAKFAST vs LUNCH")
                for fname in feature_names:
                    bf_val = breakfast_features.get(fname)
                    lf_val = features.get(fname)
                    if bf_val != lf_val:
                        logger.info(f"  {fname:30s}: {bf_val} → {lf_val} (DIFFERENT)")
                logger.info(f"Raw prediction change: {breakfast_raw:.2f} → {raw_pred:.2f}")
            
        except Exception as e:
            logger.error(f"❌ Error processing {meal_type}: {e}", exc_info=True)
    
    db.close()
    logger.info("\n" + "=" * 80)
    logger.info("DEBUG COMPLETE")
    logger.info("=" * 80)

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "2026-08-17"
    debug_predictions(target)

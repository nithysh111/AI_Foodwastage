"""
Debug model loading to see what's failing
"""
import sys
import traceback
from pathlib import Path

sys.path.insert(0, r'c:\Users\snith\OneDrive\Desktop\IHC_Project\hostel-food-ai\backend')

from config import MODEL_FILE, FEATURE_NAMES_FILE

print("=" * 80)
print("MODEL LOADING DEBUG")
print("=" * 80)

print(f"\nExpected model file: {MODEL_FILE}")
print(f"File exists: {MODEL_FILE.exists()}")
if MODEL_FILE.exists():
    print(f"File size: {MODEL_FILE.stat().st_size} bytes")

print(f"\nExpected feature names file: {FEATURE_NAMES_FILE}")
print(f"File exists: {FEATURE_NAMES_FILE.exists()}")
if FEATURE_NAMES_FILE.exists():
    print(f"File size: {FEATURE_NAMES_FILE.stat().st_size} bytes")

print("\n" + "=" * 80)
print("ATTEMPTING TO LOAD FEATURE NAMES")
print("=" * 80)

try:
    from ml.model_loader import load_feature_names
    names = load_feature_names()
    print(f"✓ Feature names loaded successfully")
    print(f"Count: {len(names)}")
    print(f"Names: {names}")
except Exception as exc:
    print(f"✗ EXCEPTION:")
    traceback.print_exc()

print("\n" + "=" * 80)
print("ATTEMPTING TO LOAD MODEL")
print("=" * 80)

try:
    from ml.model_loader import load_model, get_model, is_model_loaded
    
    print("Before loading:")
    print(f"  is_model_loaded(): {is_model_loaded()}")
    print(f"  get_model(): {get_model()}")
    
    model = load_model()
    
    print("\nAfter loading:")
    print(f"✓ Model loaded successfully")
    print(f"  is_model_loaded(): {is_model_loaded()}")
    print(f"  Model type: {type(model)}")
    
except Exception as exc:
    print(f"✗ EXCEPTION:")
    print(f"Type: {type(exc).__name__}")
    print(f"Message: {str(exc)}")
    traceback.print_exc()

print("\n" + "=" * 80)

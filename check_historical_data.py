"""
Check historical meal data in database
"""
import sys
sys.path.insert(0, r'c:\Users\snith\OneDrive\Desktop\IHC_Project\hostel-food-ai\backend')

from database import SessionLocal
from models import MealConsumption

db = SessionLocal()

# Check meal consumption records
count = db.query(MealConsumption).count()
print(f"Total MealConsumption records: {count}")

if count > 0:
    # Get date range
    min_record = db.query(MealConsumption).order_by(MealConsumption.date).first()
    max_record = db.query(MealConsumption).order_by(MealConsumption.date.desc()).first()
    
    if min_record and max_record:
        print(f"Date range: {min_record.date} to {max_record.date}")
    
    # Sample records
    print("\nSample records:")
    for rec in db.query(MealConsumption).limit(5).all():
        print(f"  {rec.date} {rec.meal_type}: consumption={rec.actual_consumption}, prepared={rec.prepared_quantity}")

db.close()

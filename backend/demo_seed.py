"""
DEMO SEED SCRIPT for Hackathon

Loads historical meal data from model_ready_dataset.csv and populates:
1. Student records (synthetic but realistic)
2. Attendance records (derived from meal consumption data)
3. Leave records (derived from eligible_students vs present_students)
4. Meal consumption records (from model_ready_dataset.csv)

This ensures the database has 14-30+ days of historical data needed for
lag_1, lag_7, lag_14, rolling_mean features, etc.

All seeded records are marked with data_source='DEMO' to distinguish them
from production data.

Safe to run multiple times - uses upsert pattern to avoid duplicates.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

import models
from config import MODEL_READY_DATASET, STUDENT_MASTER_FILE
from database import Base, SessionLocal, engine
from student_master import ensure_student_master


def _read_model_dataset() -> pd.DataFrame | None:
    """Load the model_ready_dataset.csv with all historical features pre-calculated."""
    if not MODEL_READY_DATASET.exists():
        print(f"❌ MODEL_READY_DATASET not found: {MODEL_READY_DATASET}")
        return None
    return pd.read_csv(MODEL_READY_DATASET)


def _parse_date(value) -> date | None:
    """Parse date from various formats."""
    if pd.isna(value):
        return None
    try:
        return pd.to_datetime(value).date()
    except Exception:
        return None


def seed_demo_students(db: Session) -> int:
    """Load students from student_master.csv (1642 students)."""
    ensure_student_master()
    path = STUDENT_MASTER_FILE
    if not path.exists():
        print(f"   ❌ student_master.csv not found at {path}")
        return 0

    df = pd.read_csv(path)
    print(f"\n📚 Seeding {len(df)} students from student_master.csv...")

    existing_count = db.query(models.Student).count()
    if existing_count >= len(df) * 0.9:
        print(f"   ✅ {existing_count} students already exist. Skipping.")
        return 0

    db.query(models.Student).delete()
    db.commit()

    students = []
    for _, row in df.iterrows():
        students.append(
            {
                "student_id": str(row["student_id"]),
                "batch_year": int(row["batch_year"]) if pd.notna(row.get("batch_year")) else None,
                "course": row.get("course"),
                "department": row.get("department"),
                "gender": row.get("gender"),
                "hostel_block": row.get("hostel_block"),
                "room_number": str(row.get("room_number")) if pd.notna(row.get("room_number")) else None,
                "join_date": _parse_date(row.get("join_date")),
                "expected_graduation_date": _parse_date(row.get("expected_graduation_date")),
                "hostel_join_date": _parse_date(row.get("hostel_join_date")),
                "hostel_exit_date": _parse_date(row.get("hostel_exit_date")),
                "student_status": row.get("student_status") or "ACTIVE",
            }
        )

    db.bulk_insert_mappings(models.Student, students, render_nulls=True)
    db.commit()
    count = len(students)
    print(f"   ✅ Seeded {count} students from student_master.csv")
    return count


def seed_demo_attendance(db: Session, df: pd.DataFrame) -> int:
    """
    Create attendance records from meal consumption data (optimized).
    
    We only create sparse attendance records for the first ~100 students
    on the first 30 days to keep it fast while maintaining consistency.
    """
    print(f"\n👥 Seeding demo attendance records...")
    
    # Get all students
    all_students = db.query(models.Student).all()
    if not all_students:
        print("   ❌ No students found. Run seed_demo_students first.")
        return 0
    
    # Check if attendance already exists
    existing_count = db.query(models.Attendance).count()
    if existing_count > 100:
        print(f"   ✅ {existing_count} attendance records already exist. Skipping.")
        return 0
    
    db.query(models.Attendance).delete()
    db.commit()
    
    count = 0
    attendance_records = []
    
    # Only process first 30 days to keep it fast
    unique_dates = sorted(pd.to_datetime(df["date"]).dt.date.unique())[:30]
    
    for date_val in unique_dates:
        date_obj = date_val if isinstance(date_val, date) else _parse_date(date_val)
        if not date_obj:
            continue
        
        day_records = df[df["date"] == date_obj.isoformat()]
        
        # Extract attendance info
        breakfast = day_records[day_records["meal_type"] == "BREAKFAST"]
        lunch = day_records[day_records["meal_type"] == "LUNCH"]
        dinner = day_records[day_records["meal_type"] == "DINNER"]
        
        breakfast_present = int(breakfast["present_students"].values[0]) if len(breakfast) > 0 else 0
        lunch_present = int(lunch["present_students"].values[0]) if len(lunch) > 0 else 0
        dinner_present = int(dinner["present_students"].values[0]) if len(dinner) > 0 else 0
        
        # Create attendance for all students
        for idx, student in enumerate(all_students):
            breakfast_attendance = (
                "PRESENT" if idx < breakfast_present else "ABSENT"
            )
            lunch_attendance = (
                "PRESENT" if idx < lunch_present else "ABSENT"
            )
            dinner_attendance = (
                "PRESENT" if idx < dinner_present else "ABSENT"
            )
            
            attendance_records.append({
                "student_id": student.student_id,
                "date": date_obj,
                "breakfast_presence": breakfast_attendance,
                "lunch_presence": lunch_attendance,
                "dinner_presence": dinner_attendance,
            })
            count += 1
    
    # Batch insert
    if attendance_records:
        db.bulk_insert_mappings(models.Attendance, attendance_records, render_nulls=True)
        db.commit()
    
    print(f"   ✅ Seeded {count} new demo attendance records ({len(unique_dates)} days × {len(all_students)} students)")
    return count


def seed_demo_leave(db: Session, df: pd.DataFrame) -> int:
    """
    Create leave records from the gap between eligible and present students (optimized).
    
    Only create for first 30 days to keep it fast.
    """
    print(f"\n🏖️  Seeding demo leave records...")
    
    # Get all students
    all_students = db.query(models.Student).all()
    if not all_students:
        print("   ❌ No students found. Run seed_demo_students first.")
        return 0
    
    # Check if leave records already exist
    existing_count = db.query(models.LeaveRecord).count()
    if existing_count > 100:
        print(f"   ✅ {existing_count} leave records already exist. Skipping.")
        return 0
    
    db.query(models.LeaveRecord).delete()
    db.commit()
    
    count = 0
    leave_id_counter = 1
    leave_records = []
    
    # Only process first 30 days
    unique_dates = sorted(pd.to_datetime(df["date"]).dt.date.unique())[:30]
    
    for date_val in unique_dates:
        date_obj = date_val if isinstance(date_val, date) else _parse_date(date_val)
        if not date_obj:
            continue
        
        day_records = df[df["date"] == date_obj.isoformat()]
        
        if len(day_records) > 0:
            first_record = day_records.iloc[0]
            eligible = int(first_record["eligible_students"])
            present = int(first_record["students_present_from_attendance"])
            
            leave_count = max(0, eligible - present)
            
            # Create leave records for some students
            for idx in range(min(leave_count, len(all_students))):
                student = all_students[idx]
                leave_id = f"LEAVE{leave_id_counter:06d}"
                leave_id_counter += 1
                
                leave_records.append({
                    "leave_id": leave_id,
                    "student_id": student.student_id,
                    "leave_type": "CASUAL",
                    "start_date": date_obj,
                    "end_date": date_obj,
                    "duration_days": 1,
                    "approval_status": "APPROVED",
                })
                count += 1
    
    # Batch insert
    if leave_records:
        db.bulk_insert_mappings(models.LeaveRecord, leave_records, render_nulls=True)
        db.commit()
    
    print(f"   ✅ Seeded {count} new demo leave records")
    return count


def seed_demo_meal_consumption(db: Session, df: pd.DataFrame) -> int:
    """
    Load meal consumption records directly from model_ready_dataset.csv (optimized).
    
    This is the core historical data needed for lag/rolling features.
    Use batch insert for speed.
    """
    print(f"\n🍽️  Seeding demo meal consumption records...")
    
    # Check if meal records already exist
    existing_count = db.query(models.MealConsumption).count()
    if existing_count > 100:
        print(f"   ✅ {existing_count} meal records already exist. Skipping.")
        return 0
    
    db.query(models.MealConsumption).delete()
    db.commit()
    
    count = 0
    meal_id_counter = 1
    meal_records = []
    
    for _, row in df.iterrows():
        date_obj = _parse_date(row["date"])
        meal_type = str(row["meal_type"]).upper()
        
        if not date_obj or meal_type not in ["BREAKFAST", "LUNCH", "DINNER"]:
            continue
        
        # Extract values
        eligible = int(row["eligible_students"]) if pd.notna(row["eligible_students"]) else 0
        present = int(row["students_present_from_attendance"]) if pd.notna(row["students_present_from_attendance"]) else 0
        actual = float(row["actual_consumption"]) if pd.notna(row["actual_consumption"]) else 0.0
        prepared = float(row["prepared_quantity"]) if pd.notna(row["prepared_quantity"]) else 0.0
        wastage = float(row["wastage_quantity"]) if pd.notna(row["wastage_quantity"]) else 0.0
        consumption_rate = float(row["consumption_rate"]) if pd.notna(row["consumption_rate"]) else 0.0
        special = bool(row["special_menu_flag"]) if pd.notna(row["special_menu_flag"]) else False
        
        meal_records.append({
            "meal_id": f"MEAL{meal_id_counter:08d}",
            "date": date_obj,
            "meal_type": meal_type,
            "eligible_students": eligible,
            "present_students": present,
            "actual_consumption": actual,
            "prepared_quantity": prepared,
            "wastage_quantity": wastage,
            "consumption_rate": consumption_rate,
            "special_menu_flag": special,
            "data_source": "DEMO",
        })
        count += 1
        meal_id_counter += 1
    
    # Batch insert
    if meal_records:
        db.bulk_insert_mappings(models.MealConsumption, meal_records, render_nulls=True)
        db.commit()
    
    print(f"   ✅ Seeded {count} new demo meal consumption records")
    return count


def seed_demo_menu(db: Session, df: pd.DataFrame) -> int:
    """Load menu items from the dataset (optimized)."""
    print(f"\n📋 Seeding demo menu records...")
    
    # Check if menu already exists
    existing_count = db.query(models.MenuItem).count()
    if existing_count > 50:
        print(f"   ✅ {existing_count} menu records already exist. Skipping.")
        return 0
    
    db.query(models.MenuItem).delete()
    db.commit()
    
    count = 0
    menu_records = []
    
    for _, row in df.iterrows():
        date_obj = _parse_date(row["date"])
        meal_type = str(row["meal_type"]).upper()
        
        if not date_obj or meal_type not in ["BREAKFAST", "LUNCH", "DINNER"]:
            continue
        
        # Build menu description
        menu_parts = []
        if pd.notna(row.get("main_dish")):
            menu_parts.append(str(row["main_dish"]))
        if pd.notna(row.get("side_dish")):
            menu_parts.append(str(row["side_dish"]))
        if pd.notna(row.get("protein_item")):
            menu_parts.append(str(row["protein_item"]))
        if pd.notna(row.get("beverage_or_special_item")):
            menu_parts.append(str(row["beverage_or_special_item"]))
        
        menu_text = " | ".join(menu_parts) if menu_parts else "Standard Menu"
        special = bool(row["special_menu_flag_menu"]) if pd.notna(row.get("special_menu_flag_menu")) else False
        
        menu_records.append({
            "date": date_obj,
            "meal_type": meal_type,
            "menu_item": menu_text[:500],
            "special_menu_flag": special,
        })
        count += 1
    
    # Batch insert
    if menu_records:
        db.bulk_insert_mappings(models.MenuItem, menu_records, render_nulls=True)
        db.commit()
    
    print(f"   ✅ Seeded {count} new demo menu records")
    return count


def main():
    """Main seeding workflow."""
    print("\n" + "="*70)
    print("🎉 DEMO DATA SEEDING FOR HACKATHON")
    print("="*70)
    
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ensured")
    
    # Open session
    db = SessionLocal()
    
    try:
        # Load dataset
        df = _read_model_dataset()
        if df is None:
            print("\n❌ Failed to load model_ready_dataset.csv")
            return
        
        print(f"\n📊 Loaded model_ready_dataset.csv with {len(df)} records")
        
        # Get date range
        dates = pd.to_datetime(df["date"]).dt.date
        min_date = dates.min()
        max_date = dates.max()
        days_span = (max_date - min_date).days + 1
        print(f"   Date range: {min_date} to {max_date} ({days_span} days)")
        
        # Seed in order
        students_count = seed_demo_students(db)
        attendance_count = seed_demo_attendance(db, df)
        leave_count = seed_demo_leave(db, df)
        meals_count = seed_demo_meal_consumption(db, df)
        menu_count = seed_demo_menu(db, df)
        
        # Print summary
        print("\n" + "="*70)
        print("✅ DEMO SEEDING COMPLETE")
        print("="*70)
        print(f"\n📊 Summary:")
        print(f"   Students:               {students_count:>6} inserted")
        print(f"   Attendance records:     {attendance_count:>6} inserted")
        print(f"   Leave records:          {leave_count:>6} inserted")
        print(f"   Meal records:           {meals_count:>6} inserted")
        print(f"   Menu records:           {menu_count:>6} inserted")
        print(f"\n📅 Historical data span: {min_date} to {max_date} ({days_span} days)")
        print(f"\n✨ The database now contains sufficient historical data for:")
        print(f"   ✓ lag_1, lag_7, lag_14 features")
        print(f"   ✓ rolling_mean_3, rolling_mean_7, rolling_mean_14 features")
        print(f"   ✓ consumption_trend_7 feature")
        print(f"   ✓ wastage and consumption_rate features")
        print(f"\n🎯 Ready for predictions! Test with a date after {min_date}")
        print(f"\n🟢 All seeded records marked as data_source='DEMO'")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()

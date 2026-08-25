import streamlit as st
import pandas as pd
import numpy as np
import xgboost as xgb
import pickle
import os


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Hostel Food Demand Prediction",
    page_icon="🍽️",
    layout="wide"
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "final_xgboost_model.json"
)

FEATURE_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "feature_names.pkl"
)

CALENDAR_PATH = os.path.join(
    BASE_DIR,
    "data",
    "calendar_raw.csv"
)

STUDENT_PATH = os.path.join(
    BASE_DIR,
    "data",
    "student_master_raw.csv"
)


# ============================================================
# HEADER
# ============================================================

st.title("🍽️ AI Hostel Food Demand Prediction")
st.caption(
    "AI-driven hostel meal demand forecasting using "
    "Calendar + Student + Attendance information + XGBoost"
)


# ============================================================
# CHECK FILES
# ============================================================

st.sidebar.header("System Status")

required_files = {
    "XGBoost Model": MODEL_PATH,
    "Feature Names": FEATURE_PATH,
    "Calendar Dataset": CALENDAR_PATH,
    "Student Master": STUDENT_PATH
}

all_files_available = True

for name, path in required_files.items():

    if os.path.exists(path):
        st.sidebar.success(f"✅ {name}")
    else:
        st.sidebar.error(f"❌ {name}")
        all_files_available = False


if not all_files_available:

    st.error(
        "Some required files are missing. "
        "Check the paths shown in the sidebar."
    )

    st.stop()


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def load_model():

    model = xgb.XGBRegressor()

    model.load_model(MODEL_PATH)

    return model


@st.cache_data
def load_features():

    with open(FEATURE_PATH, "rb") as f:
        return pickle.load(f)


@st.cache_data
def load_calendar():

    df = pd.read_csv(CALENDAR_PATH)

    df["date"] = pd.to_datetime(
        df["date"]
    )

    return df.sort_values("date")


@st.cache_data
def load_students():

    return pd.read_csv(STUDENT_PATH)


model = load_model()
MODEL_FEATURES = load_features()
calendar_df = load_calendar()
student_df = load_students()


st.sidebar.success("✅ XGBoost Model Loaded")
st.sidebar.success(
    f"✅ {len(MODEL_FEATURES)} features loaded"
)


# ============================================================
# DATASET INFORMATION
# ============================================================

st.header("📊 Hostel Data")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Students",
        len(student_df)
    )

with col2:
    st.metric(
        "Calendar Records",
        len(calendar_df)
    )

with col3:
    st.metric(
        "Model Features",
        len(MODEL_FEATURES)
    )


# ============================================================
# DATE SELECTION
# ============================================================

st.header("📅 Select Prediction Date")

min_date = calendar_df["date"].min().date()
max_date = calendar_df["date"].max().date()

selected_date = st.date_input(
    "Prediction Date",
    value=min_date,
    min_value=min_date,
    max_value=max_date
)

selected_date = pd.Timestamp(selected_date)


# ============================================================
# FIND CALENDAR RECORD
# ============================================================

calendar_row = calendar_df[
    calendar_df["date"] == selected_date
]


if calendar_row.empty:

    st.error(
        "Selected date is not available in calendar_raw.csv."
    )

    st.stop()


calendar_row = calendar_row.iloc[0]


# ============================================================
# SCENARIO DETECTION
# ============================================================

if int(calendar_row["is_festival"]) == 1:

    scenario = "FESTIVAL"

elif int(calendar_row["is_holiday"]) == 1:

    scenario = "HOLIDAY"

elif int(calendar_row["is_vacation"]) == 1:

    scenario = "VACATION"

elif int(calendar_row["is_weekend"]) == 1:

    scenario = "WEEKEND"

elif int(calendar_row["is_working_day"]) == 1:

    scenario = "NORMAL WORKING DAY"

else:

    scenario = "OTHER"


# ============================================================
# CALENDAR DISPLAY
# ============================================================

st.header("📅 Calendar Information")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Day",
        calendar_row["day_of_week"]
    )

with col2:
    st.metric(
        "Scenario",
        scenario
    )

with col3:
    st.metric(
        "Weekend",
        "Yes" if calendar_row["is_weekend"] else "No"
    )

with col4:
    st.metric(
        "Holiday",
        "Yes" if calendar_row["is_holiday"] else "No"
    )


st.write(
    f"**Festival:** "
    f"{'Yes' if calendar_row['is_festival'] else 'No'}"
)

st.write(
    f"**Vacation:** "
    f"{'Yes' if calendar_row['is_vacation'] else 'No'}"
)

st.write(
    f"**Working Day:** "
    f"{'Yes' if calendar_row['is_working_day'] else 'No'}"
)

st.write(
    f"**Semester:** "
    f"{calendar_row['semester']}"
)


# ============================================================
# STUDENT INFORMATION
# ============================================================

st.header("👨‍🎓 Student Information")

total_students = len(student_df)

st.metric(
    "Total Hostel Students",
    total_students
)


# ============================================================
# ACTIVE STUDENT CALCULATION
# ============================================================

student_df["hostel_join_date"] = pd.to_datetime(
    student_df["hostel_join_date"],
    errors="coerce"
)

if "hostel_exit_date" in student_df.columns:

    student_df["hostel_exit_date"] = pd.to_datetime(
        student_df["hostel_exit_date"],
        errors="coerce"
    )

    active_mask = (
        (student_df["hostel_join_date"] <= selected_date)
        &
        (
            student_df["hostel_exit_date"].isna()
            |
            (student_df["hostel_exit_date"] >= selected_date)
        )
    )

else:

    active_mask = (
        student_df["hostel_join_date"] <= selected_date
    )


active_students = int(
    active_mask.sum()
)


st.metric(
    "Active Hostel Students",
    active_students
)


# ============================================================
# DEMO PRESENCE SIMULATION
# ============================================================

scenario_factor = {

    "NORMAL WORKING DAY": 0.92,

    "WEEKEND": 0.78,

    "HOLIDAY": 0.60,

    "FESTIVAL": 0.55,

    "VACATION": 0.35,

    "OTHER": 0.80
}


base_presence = scenario_factor.get(
    scenario,
    0.80
)


meal_factor = {

    "BREAKFAST": 0.80,

    "LUNCH": 0.95,

    "DINNER": 0.90
}


presence_data = []

for meal in [
    "BREAKFAST",
    "LUNCH",
    "DINNER"
]:

    presence = int(
        active_students
        * base_presence
        * meal_factor[meal]
    )

    presence = min(
        presence,
        active_students
    )

    presence_data.append({

        "meal_type": meal,

        "expected_presence": presence
    })


presence_df = pd.DataFrame(
    presence_data
)


# ============================================================
# DISPLAY PRESENCE
# ============================================================

st.header("👥 Expected Meal Presence")

st.dataframe(
    presence_df,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# BUILD MODEL FEATURES
# ============================================================

def create_features(
    meal_type,
    expected_presence
):

    day_of_week = selected_date.dayofweek

    week_of_year = int(
        selected_date.isocalendar().week
    )

    day_of_year = selected_date.dayofyear

    meal_encoding = {

        "BREAKFAST": 0,

        "LUNCH": 1,

        "DINNER": 2

    }

    presence_rate = (

        expected_presence / active_students

        if active_students > 0

        else 0
    )

    features = {

        "year": selected_date.year,

        "month": selected_date.month,

        "day": selected_date.day,

        "day_of_week": day_of_week,

        "week_of_year": week_of_year,

        "day_of_year": day_of_year,

        "is_weekend":
            int(calendar_row["is_weekend"]),

        "meal_type_encoded":
            meal_encoding[meal_type],

        "active_hostel_students":
            active_students,

        "students_present_from_attendance":
            expected_presence,

        "approved_leave_students":
            max(
                0,
                active_students - expected_presence
            ),

        "presence_rate":
            presence_rate,

        "leave_rate":
            1 - presence_rate,

        "academic_event_count":
            0,

        "lag_1":
            expected_presence,

        "lag_7":
            expected_presence,

        "lag_14":
            expected_presence,

        "rolling_mean_3":
            expected_presence,

        "rolling_mean_7":
            expected_presence,

        "rolling_mean_14":
            expected_presence,

        "consumption_trend_7":
            0,

        "wastage_lag_1":
            0,

        "wastage_rolling_mean_7":
            0,

        "consumption_rate_lag_1":
            0.9,

        "consumption_rate_rolling_7":
            0.9
    }

    return pd.DataFrame(
        [[features[f] for f in MODEL_FEATURES]],
        columns=MODEL_FEATURES
    )


# ============================================================
# PREDICTION
# ============================================================

st.header("🤖 AI Food Demand Prediction")


if st.button(
    "🚀 Generate Food Demand Prediction",
    type="primary"
):

    predictions = []

    for _, row in presence_df.iterrows():

        meal = row["meal_type"]

        presence = int(
            row["expected_presence"]
        )

        X = create_features(
            meal,
            presence
        )

        # Validate features
        if X.shape != (1, len(MODEL_FEATURES)):

            st.error(
                f"Invalid feature shape for {meal}"
            )

            st.stop()

        if X.isna().any().any():

            st.error(
                f"Missing feature values for {meal}"
            )

            st.stop()

        prediction = float(
            model.predict(X)[0]
        )

        prediction = max(
            0,
            round(prediction)
        )

        predictions.append({

            "Meal": meal,

            "Expected Presence": presence,

            "Predicted Meals": prediction
        })


    result_df = pd.DataFrame(
        predictions
    )


    # ========================================================
    # RESULTS
    # ========================================================

    st.subheader("🍽️ Predicted Food Demand")

    col1, col2, col3 = st.columns(3)

    for col, meal in zip(
        [col1, col2, col3],
        ["BREAKFAST", "LUNCH", "DINNER"]
    ):

        row = result_df[
            result_df["Meal"] == meal
        ].iloc[0]

        with col:

            st.metric(
                f"🍽️ {meal}",
                f"{int(row['Predicted Meals'])} meals"
            )

            st.write(
                f"Expected presence: "
                f"{int(row['Expected Presence'])}"
            )


    # ========================================================
    # TOTAL
    # ========================================================

    total_prediction = int(
        result_df["Predicted Meals"].sum()
    )

    st.divider()

    st.metric(
        "🍛 TOTAL PREDICTED MEALS",
        f"{total_prediction} meals"
    )


    # ========================================================
    # TABLE
    # ========================================================

    st.dataframe(
        result_df,
        use_container_width=True,
        hide_index=True
    )


    st.success(
        "✅ Prediction generated successfully using XGBoost."
    )
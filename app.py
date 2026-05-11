import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import math
import random

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="AI Smart Study Planner", page_icon="📚", layout="wide")

# ---------------- STYLING ----------------
st.markdown("""
<style>
.main { background-color: #f5f7f9; }
.stButton>button {
    width: 100%;
    border-radius: 6px;
    height: 3em;
    background-color: #4CAF50;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- MOTIVATION ----------------
def generate_motivation():
    quotes = [
        "Believe you can and you're halfway there.",
        "Don't stop until you're proud.",
        "The secret of getting ahead is getting started.",
        "Your future depends on what you do today."
    ]
    return random.choice(quotes)

# ---------------- STUDY PLAN LOGIC ----------------
def create_study_plan(subjects_data, daily_hours):
    df = pd.DataFrame(subjects_data)

    df["Exam Date"] = pd.to_datetime(df["Exam Date"])
    df["Days Left"] = (df["Exam Date"] - datetime.now()).dt.days

    difficulty_map = {"Easy": 1, "Medium": 2, "Hard": 3}
    df["Score"] = df["Difficulty"].map(difficulty_map) / (df["Days Left"] + 1)

    df = df.sort_values(by="Score", ascending=False)

    plan = []
    current_date = datetime.now()

    for i in range(7):
        day = current_date + timedelta(days=i)
        subject = df.iloc[i % len(df)]

        total_minutes = daily_hours * 60
        sessions = math.floor(total_minutes / 30)

        plan.append({
            "Date": day.strftime("%Y-%m-%d"),
            "Day": day.strftime("%A"),
            "Subject": subject["Subject"],
            "Difficulty": subject["Difficulty"],
            "Sessions": f"{sessions} Pomodoros",
            "Focus": "New" if i < 4 else "Revision"
        })

    return pd.DataFrame(plan), df

# ---------------- SESSION STATE ----------------
if "planned" not in st.session_state:
    st.session_state.planned = False

if "subjects" not in st.session_state:
    st.session_state.subjects = [
        {"Subject": "Mathematics", "Exam Date": datetime.now() + timedelta(days=10), "Difficulty": "Hard"},
        {"Subject": "History", "Exam Date": datetime.now() + timedelta(days=15), "Difficulty": "Easy"}
    ]

# ---------------- SIDEBAR ----------------
st.sidebar.header("🎓 Student Profile")
user_name = st.sidebar.text_input("Name", "Alex")
daily_hours = st.sidebar.slider("Daily Study Hours", 1, 12, 4)

st.sidebar.header("📖 Add Subject")

with st.sidebar.form("add_subject"):
    sub_name = st.text_input("Subject Name")
    sub_date = st.date_input("Exam Date", datetime.now() + timedelta(days=7))
    sub_diff = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    submit = st.form_submit_button("Add Subject")

    if submit and sub_name:
        st.session_state.subjects.append({
            "Subject": sub_name,
            "Exam Date": sub_date,
            "Difficulty": sub_diff
        })

if st.sidebar.button("🚀 Generate Plan"):
    st.session_state.planned = True

# ---------------- MAIN UI ----------------
st.title(f"⚡ {user_name}'s AI Study Planner")
st.info(f"💡 Motivation: {generate_motivation()}")

# ---------------- GENERATE PLAN ----------------
if st.session_state.planned:
    plan_df, raw_df = create_study_plan(st.session_state.subjects, daily_hours)

    col1, col2, col3 = st.columns(3)
    col1.metric("Top Subject", plan_df.iloc[0]["Subject"])
    col2.metric("Daily Hours", daily_hours)
    col3.metric("Subjects", len(st.session_state.subjects))

    st.subheader("📅 7-Day Study Plan")
    st.dataframe(plan_df, use_container_width=True)

    st.subheader("📊 Exam Readiness")
    for _, row in raw_df.iterrows():
        days_left = max(row["Days Left"], 0)
        progress = max(0, min(100, (1 / (days_left + 1)) * 100))

        st.write(f"{row['Subject']} (Exam in {row['Days Left']} days)")
        st.progress(int(progress))

    st.subheader("⏱ Study Sessions")
    sessions = daily_hours * 2
    for i in range(sessions):
        st.write(f"Session {i+1}: 25 min study + 5 min break")

else:
    st.warning("Add subjects and click Generate Plan")

    st.subheader("Sample Subjects")
    df = pd.DataFrame(st.session_state.subjects)
    df["Exam Date"] = pd.to_datetime(df["Exam Date"]).astype(str)
    st.dataframe(df)
    st.dataframe(pd.DataFrame(st.session_state.subjects))
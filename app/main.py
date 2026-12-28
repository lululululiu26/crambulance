from datetime import date, datetime, time
from report import show_report

import streamlit as st
from db import init_db, add_session, get_sessions, add_deadline, get_deadlines, delete_session

from model import train_model, predict_hours, to_lectures
from planner import late_rate, start_by, build_plan
from dashboard import show_dashboard

init_db()
@st.cache_resource
def load_model():
    return train_model()

model, columns = load_model()

st.title("🚑 Crambulance")
st.write("Emergency care for crammers.")

tab_dashboard, tab_session, tab_deadline, tab_report = st.tabs(["🏠 Dashboard", "📝 Log a session", "📅 Deadlines", "📊 Report"])

# ---------- 学习记录 ----------
with tab_session:
    with st.form("session_form", clear_on_submit=True): # makes sure streamlit only re-runs main after everything in here after user presses save. otherwise main re-runs every time user does something
        course = st.text_input("Course", placeholder="STA 131A", key="s_course")
        topic = st.text_input("Topic (optional)", key="s_topic")
        col1, col2 = st.columns(2)
        planned = col1.number_input("Planned minutes", min_value=0, step=5, key="s_planned")
        actual = col2.number_input("Actual minutes", min_value=0, step=5, key="s_actual")
        col3, col4 = st.columns(2)
        day = col3.date_input("Date", value=date.today(), key="s_day")
        start = col4.time_input("Start time", value=time(20, 0), key="s_start")
        focus = st.slider("Focus", 1, 5, 3, key="s_focus")
        started_late = st.checkbox("I started later than planned", key="s_late")
        submitted = st.form_submit_button("Save session")

    if submitted:
        if not course:
            st.error("Course is required.")
        else:
            start_time = datetime.combine(day, start).strftime("%Y-%m-%d %H:%M")
            add_session(course, topic, planned, actual, start_time, focus, started_late)
            st.success(f"Saved: {actual} min of {course}")

    st.subheader("Your sessions")
    sessions = get_sessions()
    st.dataframe(sessions)

    if sessions:
        with st.expander("🗑️ Delete a session"):
            options = {f"#{s['id']} · {s['course']} · {s['start_time']}": s["id"] for s in sessions}
            choice = st.selectbox("Pick one", list(options.keys()), key="s_delete_pick")
            if st.button("Delete", key="s_delete_btn"):
                delete_session(options[choice])
                st.rerun() # reruns so the deleted session actually disappears from user's screen after removal from database

# ---------- 截止日期 ----------
with tab_deadline:
    with st.form("deadline_form", clear_on_submit=True):
        d_course = st.text_input("Course", key="d_course")
        title = st.text_input("Title", placeholder="Midterm 2", key="d_title")
        kind = st.selectbox("Type", ["exam", "assignment"], key="d_kind")
        due = st.date_input("Due date", key="d_due")
        col1, col2 = st.columns(2)
        amount = col1.number_input("Amount of material", min_value=1, step=1, key="d_amount")
        unit = col2.selectbox("Unit", ["lectures", "pages"], key="d_unit")
        difficulty = st.slider("Difficulty", 1, 5, 3, key="d_difficulty")
        d_submitted = st.form_submit_button("Save deadline")

    if d_submitted:
        if not d_course or not title:
            st.error("Course and title are required.")
        else:
            add_deadline(d_course, title, kind, due.isoformat(), amount, unit, difficulty)
            st.success(f"Saved: {title} ({d_course}) on {due}")

    # 放在两个表单都处理完之后才算：刚存的 session / deadline 马上就会被算进去
    # Dashboard 也用这里的 rate 和 plan，所以 with tab_dashboard 要一直放在这段下面
    sessions = get_sessions()
    rate, plan = build_plan(get_deadlines(), sessions, model, columns, date.today())
    st.subheader("Upcoming deadlines")
    
    if plan:
        st.metric("🚑 Cram-o-meter", f"{rate:.0%}",
                  help="How often you start later than planned. The start-by date adds this share of extra days as a buffer.")
        st.dataframe(plan, hide_index=True)

with tab_report:
    show_report(get_sessions())

with tab_dashboard:
    show_dashboard(sessions, rate, plan)
import altair as alt
import pandas as pd
import streamlit as st


# 图 ①：每门课 实际时间 ÷ 计划时间
def ratio_chart(df):
    by_course = df.groupby("course")[["planned_minutes", "actual_minutes"]].sum()
    by_course = by_course[by_course["planned_minutes"] > 0]   # 防止除以 0
    # 用总和相除，不是每次比例的平均：一次 5 分钟的小 session 不该和 2 小时的 session 一样重
    by_course["ratio"] = by_course["actual_minutes"] / by_course["planned_minutes"]
    by_course = by_course.reset_index()

    bars = alt.Chart(by_course).mark_bar().encode(
        x=alt.X("ratio:Q", title="Actual ÷ planned time"),
        y=alt.Y("course:N", sort="-x", title=None),             # 比例最大的课排在最上面
        tooltip=["course", "planned_minutes", "actual_minutes",
                 alt.Tooltip("ratio:Q", format=".2f")],
    )
    # x = 1 的竖虚线：刚好按计划
    on_plan = alt.Chart(pd.DataFrame({"x": [1]})).mark_rule(strokeDash=[4, 4]).encode(x="x:Q")
    return bars + on_plan


# 图 ②：每次 session 计划 vs 实际
def accuracy_chart(df):
    top = max(df["planned_minutes"].max(), df["actual_minutes"].max()) * 1.05   # 两个轴用同一个范围，多留 5% 免得点被切掉
    axis_range = alt.Scale(domain=[0, top], nice=False)   # nice=False：轴刚好停在 top，虚线才能画到头

    points = alt.Chart(df).mark_circle(size=80).encode(
        x=alt.X("planned_minutes:Q", title="Planned (min)", scale=axis_range),
        y=alt.Y("actual_minutes:Q", title="Actual (min)", scale=axis_range),
        color=alt.Color("course:N", title="Course"),
        tooltip=["course", "topic", "planned_minutes", "actual_minutes", "start_time"],
    )
    # y = x 的斜虚线：从 (0, 0) 画到 (top, top)
    diagonal = alt.Chart(pd.DataFrame({"m": [0, top]})).mark_line(
        strokeDash=[4, 4], color="gray"
    ).encode(x="m:Q", y="m:Q")
    return points + diagonal


def show_report(sessions):
    if not sessions:
        st.info("No sessions yet. Log a few and your report shows up here.")
        return

    df = pd.DataFrame(sessions)   # list of dicts → 表格，每个 dict 是一行

    st.subheader("Time vs. plan per course")
    st.altair_chart(ratio_chart(df))
    st.caption("1.0 = right on plan. Bars past the dashed line took longer than planned.")

    st.subheader("Planning accuracy")
    st.altair_chart(accuracy_chart(df))
    st.caption("Each dot is one session. Dots above the dashed line ran over plan, "
               "which includes extra research, not only underestimating.")
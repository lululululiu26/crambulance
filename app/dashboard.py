import streamlit as st

from planner import START_NOW, PAST_DUE


def show_dashboard(sessions, rate, plan):
    # 第一排：四个数字卡片
    planned = sum(s["planned_minutes"] for s in sessions)
    actual = sum(s["actual_minutes"] for s in sessions)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🚑 Cram-o-meter", f"{rate:.0%}", help="How often you start later than planned.")
    c2.metric("Sessions", len(sessions))
    c3.metric("Hours studied", f"{actual / 60:.1f}")
    c4.metric("Time vs. plan", f"×{actual / planned:.2f}" if planned else "–",   # 没有数据时显示 –，不除以 0
              help="Actual ÷ planned time, over all sessions.")

    # 已经该开始的 deadline：单独拎出来，红色警告
    st.subheader("🚨 Start now")
    urgent = [r for r in plan if r["status"] == START_NOW]
    if urgent:
        for r in urgent:
            st.error(f"**{r['course']} · {r['title']}** · due {r['due']} · "
                     f"needs {r['predicted hours']} h · start by {r['start by']}")
    else:
        st.success("Nothing urgent. You're ahead of the cram.")

    # 还没到时间的 deadline，build_plan 已经按 start by 排好了
    st.subheader("📅 Coming up")
    upcoming = [r for r in plan if r["status"] not in (START_NOW, PAST_DUE)]
    if upcoming:
        st.dataframe(upcoming, hide_index=True)
    else:
        st.caption("No upcoming deadlines.")

    # 最近 3 次 session（get_sessions 已经按 start_time 从新到旧排好了，取前 3 个就行）
    st.subheader("🕒 Recent sessions")
    if sessions:
        recent = [{
            "course": s["course"],
            "topic": s["topic"],
            "planned (min)": s["planned_minutes"],
            "actual (min)": s["actual_minutes"],
            "started": s["start_time"],
        } for s in sessions[:3]]
        st.dataframe(recent, hide_index=True)
    else:
        st.caption("No sessions yet.")
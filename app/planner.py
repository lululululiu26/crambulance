import math
from datetime import date, timedelta

from model import predict_hours, to_lectures

from personalize import time_factor

DAILY_HOURS = 3  # 一天最多学几个小时，先定 3


def late_rate(sessions):
    # Cram-o-meter：你开始得比计划晚的概率
    # 加一平滑（Laplace smoothing）：分子 +1、分母 +2，没有数据时默认 50%，数据越多越接近你真实的比例
    late = sum(s["started_late"] for s in sessions)
    return (late + 1) / (len(sessions) + 2)


def start_by(due, hours, rate, daily_hours=DAILY_HOURS):
    days_needed = math.ceil(hours / daily_hours)    # 按每天 3 小时，要学几天
    buffer_days = math.ceil(days_needed * rate)     # 你有多大概率会拖，就多留多少比例的天数当保险
    start = due - timedelta(days=days_needed + buffer_days)
    return start, days_needed, buffer_days

START_NOW = "🚨 start now"
PAST_DUE = "⏰ past due"


def build_plan(deadlines, sessions, model, columns, today):
    # 给每个 deadline 算：预测几小时、学几天、留几天保险、最晚哪天开始
    # Deadlines tab 和 Dashboard 都用这一个函数，以后改一处，两边一起变
    rate = late_rate(sessions)
    rows = []
    for d in deadlines:
        due = date.fromisoformat(d["due_date"])
        general = predict_hours(model, columns, d["course"],
                                to_lectures(d["material_amount"], d["material_unit"]),
                                d["difficulty"], (due - today).days)
        factor = time_factor(sessions, d["course"])
        hours = general * factor   # 通用模型 × 你的个人系数
        start, days_needed, buffer_days = start_by(due, hours, rate)
        days_until = (start - today).days

        if due < today:
            status = PAST_DUE
        elif days_until <= 0:
            status = START_NOW
        else:
            status = f"{days_until} days left"

        rows.append({
            "course": d["course"],
            "title": d["title"],
            "due": d["due_date"],
            "general hours": round(general, 1),
            "your factor": f"×{factor:.2f}",
            "predicted hours": round(hours, 1),
            "study days": days_needed,
            "buffer days": buffer_days,
            "start by": start.isoformat(),
            "status": status,
        })
    rows.sort(key=lambda r: r["start by"])   # 最晚开始日期最早的排最前面（ISO 日期按字母排就是按时间排）
    return rate, rows
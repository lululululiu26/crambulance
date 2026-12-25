import math
from datetime import timedelta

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
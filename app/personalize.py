PRIOR_WEIGHT = 5   # 先验 = 相当于 5 次 session 的分量：数据少的时候不太信你，数据多了才慢慢信


def _ratio(sessions):
    # 实际 ÷ 计划，用总和相除（跟 report 图 ① 一样，长 session 权重大）
    planned = sum(s["planned_minutes"] for s in sessions)
    actual = sum(s["actual_minutes"] for s in sessions)
    return actual / planned


def _shrink(ratio, n, prior):
    # 收缩（shrinkage）：n 次 session 的结果和先验按次数加权平均
    # n = 0 → 完全是先验；n 越大 → 越接近你自己的 ratio
    return (n * ratio + PRIOR_WEIGHT * prior) / (n + PRIOR_WEIGHT)


def time_factor(sessions, course):
    # 你的个人时间系数：模型预测的小时数要乘几倍
    usable = [s for s in sessions if s["planned_minutes"] > 0]   # 计划 0 分钟的没法算比例
    if not usable:
        return 1.0

    # 第一层：所有课一起，从 1.0（"跟模型一样"）往你的总体比例收缩
    overall = _shrink(_ratio(usable), len(usable), prior=1.0)

    # 第二层：这门课自己，从你的总体系数往这门课的比例收缩
    key = course.strip().upper()   # "LeetCode" 和 " leetcode " 算同一门课
    same = [s for s in usable if s["course"].strip().upper() == key]
    if not same:
        return overall
    return _shrink(_ratio(same), len(same), prior=overall)
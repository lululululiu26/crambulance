import numpy as np
import pandas as pd

# 每门课平均每节需要多少分钟（假设的）
COURSES = {
    "STA 131A": 55,
    "ECS 120": 70,
    "ECS 122A": 65,
    "MAT 167": 50,
    "CHE 2A": 45,
}


def make_synthetic_deadlines(n=500, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        course = str(rng.choice(list(COURSES)))
        lectures = int(rng.integers(3, 16))        # 要复习 3 到 15 节课
        difficulty = int(rng.integers(1, 6))       # 难度 1 到 5
        speed = rng.lognormal(mean=0, sigma=0.25)  # 这个"学生"比平均快还是慢
        days_left = int(rng.integers(0, 15))       # 开始复习时离考试还有几天

        minutes = (
            lectures
            * COURSES[course]
            * (1 + 0.15 * (difficulty - 3))        # 难度每高一级，多花 15%
            * speed
            * (1.15 if days_left <= 2 else 1.0)    # 最后两天才开始，效率更低
        )
        minutes *= rng.normal(1, 0.1)              # 随机噪声

        rows.append({
            "course": course,
            "lectures": lectures,
            "difficulty": difficulty,
            "days_left": days_left,
            "hours_needed": round(minutes / 60, 2),
        })
    return pd.DataFrame(rows)
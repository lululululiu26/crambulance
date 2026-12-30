import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from synthetic import make_synthetic_deadlines

PAGES_PER_LECTURE = 20  # 先估一个：20 页 ≈ 1 个 lecture，以后有真实数据再改


def make_log_features(data):
    X = pd.get_dummies(
        data[["lectures", "difficulty", "days_left", "course"]],
        columns=["course"],
        dtype=float,
    )
    X["lectures"] = np.log(X["lectures"])
    return X


def train_model():
    # app 里不用再分训练集/测试集：考试在 regression.py 里考过了，这里用全部 500 条来学
    df = make_synthetic_deadlines()
    X = make_log_features(df)
    model = LinearRegression()
    model.fit(X, np.log(df["hours_needed"]))
    return model, X.columns


def to_lectures(amount, unit):
    if unit == "pages":
        return amount / PAGES_PER_LECTURE
    return amount


def predict_hours(model, columns, course, lectures, difficulty, days_left):
    row = pd.DataFrame([{
        "course": course.strip().upper(),   # "ecs 120" 和 " ECS 120 " 都算成 "ECS 120"
        "lectures": max(lectures, 0.5),  # log(0) 会爆炸，至少算半个 lecture
        "difficulty": difficulty,
        "days_left": days_left,
    }])
    X = make_log_features(row).reindex(columns=columns, fill_value=0)
    return float(np.exp(model.predict(X)[0]))
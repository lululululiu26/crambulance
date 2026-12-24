import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from synthetic import make_synthetic_deadlines

df = make_synthetic_deadlines()
train = df.sample(frac=0.8, random_state=42)
test = df.drop(train.index)


def make_features(data):
    # 课程名是文字，模型看不懂 → 每门课变成一列 0/1（one-hot encoding）
    # if is this class -> 1; if isn't this class -> 0
    return pd.get_dummies(
        data[["lectures", "difficulty", "days_left", "course"]],
        columns=["course"],
        dtype=float,
    )


X_train = make_features(train)
X_test = make_features(test).reindex(columns=X_train.columns, fill_value=0) # making sure that testing db and learning db are the exact same. fill in 0 even when a class is only in the training db
y_train = train["hours_needed"]
y_test = test["hours_needed"]

# baseline（跟 baseline.py 一样）
hours_per_lecture = (train["hours_needed"] / train["lectures"]).mean()
baseline_mae = np.mean(np.abs(test["lectures"] * hours_per_lecture - y_test))

# regression
model = LinearRegression()
model.fit(X_train, y_train)          # 在训练learning集上学规律
reg_pred = model.predict(X_test)     # 在测试exam集上考试
reg_mae = np.mean(np.abs(reg_pred - y_test)) # mae only calculated on 测试exam集

print(f"Baseline MAE:   {baseline_mae:.2f} hours")
print(f"Regression MAE: {reg_mae:.2f} hours")
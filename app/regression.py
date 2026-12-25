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


# log regression
# 难度、课程这些是"乘"在时间上的，普通回归只会"加" → 取 log 把乘法变成加法
# 乘法世界 → 取 log → 加法世界 → 线性回归 → exp 变回来
def make_log_features(data):
    X = make_features(data)
    X["lectures"] = np.log(X["lectures"])  # lectures 也取 log，系数 ≈ 1 就代表 lecture 翻倍、时间也翻倍
    return X


X_train_log = make_log_features(train)
X_test_log = make_log_features(test).reindex(columns=X_train_log.columns, fill_value=0) # 跟上面一样，对齐测试集和训练集的列
log_model = LinearRegression()
log_model.fit(X_train_log, np.log(y_train))         # 学的是 log(hours)，不是 hours
log_pred = np.exp(log_model.predict(X_test_log))    # exp 把 log(hours) 变回 hours，才能跟真实的小时比
log_mae = np.mean(np.abs(log_pred - y_test))        # mae 还是用"小时"算，跟上面两个公平比较

print(f"Baseline MAE:       {baseline_mae:.2f} hours")
print(f"Regression MAE:     {reg_mae:.2f} hours")
print(f"Log regression MAE: {log_mae:.2f} hours")
print()

# 系数怎么读：exp(系数) = 时间要乘几倍，比如 difficulty x1.16 = 难度每高一级，时间多 16%
for name, coef in zip(X_train_log.columns, log_model.coef_):
    if name == "lectures":
        print(f"{'log(lectures)':20s} {coef:+.3f}   (2x lectures -> x{2 ** coef:.2f} hours)")
    else:
        print(f"{name:20s} {coef:+.3f}   (x{np.exp(coef):.2f} hours)")
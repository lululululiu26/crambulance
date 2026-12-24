import numpy as np
from synthetic import make_synthetic_deadlines

df = make_synthetic_deadlines()
print(df.head())
print(f"\n{len(df)} fake deadlines generated\n")

# 80% 训练，20% 测试
train = df.sample(frac=0.8, random_state=42)
test = df.drop(train.index)

# baseline：训练集里"平均每节课要几小时" × 节数
hours_per_lecture = (train["hours_needed"] / train["lectures"]).mean()
pred = test["lectures"] * hours_per_lecture

mae = np.mean(np.abs(pred - test["hours_needed"])) # mean absolute error, basically records how off the model is in its guess
print(f"Baseline: {hours_per_lecture:.2f} hours per lecture")
print(f"Baseline MAE: {mae:.2f} hours")
# Crambulance 🚑

*Keep reading or get electrocuted.* (Electrocution ships in v∞.)

A study-time predictor for crammers, made by a crammer: it learns how fast you study and how often you procrastinate, tells you when to start, and tracks your progress.

## Features

- **Dashboard**: Cram-o-meter, sessions logged, hours studied, how your actual time compares to your plan, and anything you need to start *right now*.
- **Deadlines & start-by planner**: add an exam or assignment (course, due date, amount of material, difficulty) and get the hours you'll likely need plus the latest day you can start, with extra buffer days if you tend to start late.
- **Personalized predictions**: learns whether you under- or over-plan, overall and per course.
- **Session log**: log, edit, and review study sessions.
- **Report**: time vs. plan per course, plus a planned-vs-actual scatter plot.

## How it works

### 1. General model

A log-linear regression predicts how many hours a deadline will take.

- **Features**: `log(lectures)`, `difficulty` (1–5), `days_left` (days before the deadline when you start), and `course` (one-hot encoded). Material entered in pages is converted at 20 pages ≈ 1 lecture.
- **Target**: `log(hours)`. Course and difficulty effects *multiply* study time rather than add to it, so taking logs turns multiplication into addition and a linear model fits it.
- **Training data**: 500 synthetic deadlines from `synthetic.py`. The generator assumes a per-course minutes-per-lecture rate, +15% per difficulty level, a per-student speed factor, a 15% penalty for starting with two days or less left, and ±10% noise.

Evaluated on an 80/20 train/test split (`regression.py`):

| Model | MAE |
|---|---|
| Baseline (average hours per lecture × lectures) | 2.82 h |
| Linear regression | 1.98 h |
| **Log-linear regression** | **1.80 h** |

The log-linear model also recovers the generator's assumptions: doubling the lectures → ×2.00 hours, each difficulty level → ×1.16 hours. The app retrains on all 500 rows at startup.

### 2. Personal factor

`ratio = total actual minutes / total planned minutes`.
To keep a handful of sessions from swinging it, the ratio is shrunk toward a prior (partial pooling):

```
factor = (n · ratio + 5 · prior) / (n + 5)
```

The overall factor shrinks toward 1.0; each course's factor shrinks toward the overall factor.
**Final prediction = general model × personal factor.**

### 3. Start-by date

Assuming at most 3 study hours a day, with buffer days in proportion to how often you start late:

```
study days  = ceil(hours / 3)
buffer days = ceil(study days × late rate)
start by    = due date − study days − buffer days
```

### 4. Cram-o-meter

The share of sessions you started late, with Laplace smoothing:

```
late rate = (late + 1) / (n + 2)
```

With zero sessions it reads 50%, not a confident 0% or 100%.

## Screenshots

| Dashboard | Deadlines | Report |
|---|---|---|
| ![Dashboard](docs/dashboard.png) | ![Deadlines](docs/deadlines.png) | ![Report](docs/report.png) |

## Run it locally

```bash
git clone https://github.com/lululululiu26/crambulance.git
cd crambulance
pip install -r requirements.txt
streamlit run app/main.py
```

Run it from the project root so Streamlit picks up the theme in `.streamlit/`.
Your data stays on your machine in `data/crambulance.db` (SQLite, gitignored).

To reproduce the model comparison:

```bash
python app/regression.py
```

## Tech stack

Python · Streamlit · scikit-learn · pandas · NumPy · Altair · SQLite

## Project structure

```
app/
├── main.py          # Streamlit app and tabs
├── model.py         # log-linear model used by the app
├── synthetic.py     # synthetic training data
├── baseline.py      # baseline model
├── regression.py    # model comparison (baseline vs. linear vs. log-linear)
├── planner.py       # start-by planner
├── personalize.py   # personal time factor (shrinkage)
├── dashboard.py     # dashboard tab
├── report.py        # report charts
└── db.py            # SQLite helpers
data/                # local database (gitignored)
```

## Roadmap (v1.1)

- [ ] Help you cut the right corners when time is short
- [ ] Track extra research minutes separately from planned study time
- [ ] Link study sessions to deadlines
- [ ] Record total hours per deadline
- [ ] Retrain on real logged data instead of synthetic data
- [ ] UI restyle

## License

MIT
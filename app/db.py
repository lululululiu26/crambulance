import sqlite3
from pathlib import Path

# 数据库文件放在 项目根目录/data/crambulance.db
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "crambulance.db"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)      # data 文件夹不存在就建一个
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row           # 查询结果可以用 row["列名"] 来取
    return conn


def init_db():
    conn = get_connection()

    # 学习记录：每学一次存一行
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            course          TEXT    NOT NULL,
            topic           TEXT,
            planned_minutes INTEGER NOT NULL,
            actual_minutes  INTEGER NOT NULL,
            start_time      TEXT    NOT NULL,
            focus           INTEGER CHECK (focus BETWEEN 1 AND 5),
            started_late    INTEGER NOT NULL DEFAULT 0
        )
    """)

    # 截止日期：每个考试或作业存一行
    conn.execute("""
        CREATE TABLE IF NOT EXISTS deadlines (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            course          TEXT    NOT NULL,
            title           TEXT    NOT NULL,
            kind            TEXT    NOT NULL CHECK (kind IN ('exam', 'assignment')),
            due_date        TEXT    NOT NULL,
            material_amount INTEGER NOT NULL,
            material_unit   TEXT    NOT NULL CHECK (material_unit IN ('lectures', 'pages')),
            difficulty      INTEGER CHECK (difficulty BETWEEN 1 AND 5)
        )
    """)

    conn.commit()
    conn.close()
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

def add_session(course, topic, planned_minutes, actual_minutes, start_time, focus, started_late):
    conn = get_connection()
    conn.execute(
        """INSERT INTO sessions
           (course, topic, planned_minutes, actual_minutes, start_time, focus, started_late)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (course, topic, planned_minutes, actual_minutes, start_time, focus, int(started_late)), # int converts bool to 0 and 1. works without converting in python but it's there for easier distinction
    )
    conn.commit()
    conn.close()


def get_sessions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM sessions ORDER BY start_time DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_deadline(course, title, kind, due_date, material_amount, material_unit, difficulty):
    conn = get_connection()
    conn.execute(
        """INSERT INTO deadlines
           (course, title, kind, due_date, material_amount, material_unit, difficulty)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (course, title, kind, due_date, material_amount, material_unit, difficulty),
    )
    conn.commit()
    conn.close()


def get_deadlines():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM deadlines ORDER BY due_date").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_session(session_id):
    conn = get_connection()
    conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()

def update_session(session_id, course, topic, planned_minutes, actual_minutes, start_time, focus, started_late):
    conn = get_connection()
    conn.execute(
        """UPDATE sessions
           SET course = ?, topic = ?, planned_minutes = ?, actual_minutes = ?,
               start_time = ?, focus = ?, started_late = ?
           WHERE id = ?""",
        (course, topic, planned_minutes, actual_minutes, start_time, focus, int(started_late), session_id),
    )
    conn.commit()
    conn.close()


def delete_deadline(deadline_id):
    conn = get_connection()
    conn.execute("DELETE FROM deadlines WHERE id = ?", (deadline_id,))
    conn.commit()
    conn.close()
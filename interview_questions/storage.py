"""Keep generated questions in SQLite. Uses the same tables as earlier versions."""
import sqlite3
from contextlib import closing
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, file_path TEXT NOT NULL,
    timestamp TEXT NOT NULL, role_focus TEXT);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, candidate_id INTEGER, question_type TEXT NOT NULL,
    question_text TEXT NOT NULL, FOREIGN KEY (candidate_id) REFERENCES candidates (id));
"""


def save(path, name, file_path, role, questions):
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executescript(SCHEMA)
        candidate = conn.execute(
            "INSERT INTO candidates (name, file_path, timestamp, role_focus) VALUES (?, ?, ?, ?)",
            (name, str(file_path), datetime.now().isoformat(timespec="seconds"), role)).lastrowid
        conn.executemany(
            "INSERT INTO questions (candidate_id, question_type, question_text) VALUES (?, ?, ?)",
            [(candidate, kind, q) for kind, items in questions.items() for q in items])
    return candidate

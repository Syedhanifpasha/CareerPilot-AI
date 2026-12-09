"""SQLite persistence layer for CareerPilot AI."""
from pathlib import Path
import sqlite3
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(__import__("os").environ.get("CAREERPILOT_DB", ROOT / "data" / "careerpilot.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    resume_filename TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_id INTEGER NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    predicted_role TEXT NOT NULL,
    skills_json TEXT NOT NULL,
    recommendations_json TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)

def save_analysis(name, email, filename, result):
    import json
    init_db()
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO candidates(name,email,resume_filename) VALUES(?,?,?)",
            (name, email, filename),
        )
        candidate_id = cur.lastrowid
        conn.execute(
            "INSERT INTO analyses(candidate_id,predicted_role,skills_json,recommendations_json) VALUES(?,?,?,?)",
            (candidate_id, result["predicted_role"], json.dumps(result["skills"]),
             json.dumps(result["recommendations"])),
        )
        return candidate_id

def list_analyses(limit=50):
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT c.id,c.name,c.email,c.resume_filename,c.created_at,
                      a.predicted_role,a.skills_json,a.recommendations_json
               FROM candidates c JOIN analyses a ON a.candidate_id=c.id
               ORDER BY c.id DESC LIMIT ?""", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]

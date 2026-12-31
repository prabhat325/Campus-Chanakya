"""Core SQLite schema definitions for Campus Chanakya (Phase 0)."""

import sqlite3

from backend.app.core.database import db_session

CORE_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reg_no TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    must_change_password INTEGER NOT NULL DEFAULT 1,
    branch TEXT NOT NULL,
    semester INTEGER NOT NULL,
    batch TEXT NOT NULL DEFAULT 'A',
    interests TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    department TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day_of_week TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    subject_code TEXT NOT NULL,
    subject_name TEXT NOT NULL,
    slot_type TEXT NOT NULL DEFAULT 'lecture',
    room TEXT NOT NULL,
    branch TEXT NOT NULL,
    semester INTEGER NOT NULL,
    batch TEXT NOT NULL DEFAULT 'A',
    teacher_id INTEGER REFERENCES teachers(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS attendance_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    timetable_id INTEGER NOT NULL REFERENCES timetable(id) ON DELETE CASCADE,
    date TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('present', 'absent')),
    marked_by INTEGER REFERENCES teachers(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, timetable_id, date)
);

CREATE TABLE IF NOT EXISTS assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    subject_code TEXT NOT NULL,
    branch TEXT NOT NULL,
    semester INTEGER NOT NULL,
    due_date TEXT NOT NULL,
    questions_json TEXT NOT NULL DEFAULT '[]',
    file_path TEXT,
    teacher_id INTEGER NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    semester INTEGER NOT NULL,
    subject_code TEXT NOT NULL,
    subject_name TEXT NOT NULL,
    internal_marks REAL NOT NULL DEFAULT 0,
    external_marks REAL NOT NULL DEFAULT 0,
    total_marks REAL NOT NULL DEFAULT 0,
    grade TEXT NOT NULL,
    grade_points REAL NOT NULL,
    credits INTEGER NOT NULL DEFAULT 4,
    UNIQUE(student_id, semester, subject_code)
);

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'General',
    author_alias TEXT NOT NULL DEFAULT 'Anonymous Scholar',
    author_student_id INTEGER REFERENCES students(id) ON DELETE SET NULL,
    moderation_status TEXT NOT NULL DEFAULT 'approved'
        CHECK (moderation_status IN ('approved', 'held', 'rejected')),
    upvotes INTEGER NOT NULL DEFAULT 0,
    downvotes INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS post_votes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    voter_id TEXT NOT NULL,
    vote INTEGER NOT NULL CHECK (vote IN (-1, 1)),
    UNIQUE(post_id, voter_id)
);

CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assignment_id INTEGER NOT NULL REFERENCES assignments(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_late INTEGER NOT NULL DEFAULT 0,
    file_path TEXT,
    UNIQUE(assignment_id, student_id)
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    prediction_type TEXT NOT NULL CHECK (prediction_type IN ('sgpa', 'risk')),
    predicted_value TEXT NOT NULL,
    factors_json TEXT NOT NULL DEFAULT '[]',
    model_name TEXT NOT NULL,
    model_version TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS moderation_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
    labels_json TEXT NOT NULL DEFAULT '[]',
    confidence REAL NOT NULL DEFAULT 0.0,
    model_name TEXT NOT NULL,
    model_version TEXT NOT NULL,
    admin_decision TEXT NOT NULL DEFAULT 'pending'
        CHECK (admin_decision IN ('pending', 'approved', 'rejected')),
    reviewed_by INTEGER REFERENCES admins(id) ON DELETE SET NULL,
    reviewed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS interactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_role TEXT NOT NULL CHECK (user_role IN ('student', 'professor', 'admin')),
    user_id INTEGER NOT NULL,
    item_type TEXT NOT NULL CHECK (item_type IN ('club', 'event', 'course', 'internship', 'notice')),
    item_id INTEGER NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('view', 'click', 'join', 'bookmark')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_code TEXT NOT NULL UNIQUE,
    capacity INTEGER NOT NULL DEFAULT 60,
    room_type TEXT NOT NULL DEFAULT 'lecture' CHECK (room_type IN ('lecture', 'lab'))
);

CREATE TABLE IF NOT EXISTS faculty_availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
    day_of_week TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    is_available INTEGER NOT NULL DEFAULT 1,
    UNIQUE(teacher_id, day_of_week, start_time, end_time)
);

CREATE TABLE IF NOT EXISTS support_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    identifier_or_email TEXT NOT NULL,
    request_type TEXT NOT NULL DEFAULT 'password_reset'
        CHECK (request_type IN ('forgot_id', 'password_reset')),
    message TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'resolved')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TEXT
);
"""


def _ensure_migrations(conn: sqlite3.Connection) -> None:
    """Apply lightweight idempotent column migrations for existing SQLite databases."""
    cols = {row[1] for row in conn.execute("PRAGMA table_info(assignments)").fetchall()}
    if "questions_json" not in cols:
        conn.execute("ALTER TABLE assignments ADD COLUMN questions_json TEXT NOT NULL DEFAULT '[]'")


def init_db(conn: sqlite3.Connection | None = None) -> None:
    """Initialize core tables in SQLite."""
    if conn is not None:
        conn.executescript(CORE_SCHEMA_SQL)
        _ensure_migrations(conn)
        return
    with db_session() as session:
        session.executescript(CORE_SCHEMA_SQL)
        _ensure_migrations(session)

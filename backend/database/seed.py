"""Idempotent database seed script for local development and testing."""

import os

from backend.app.core.database import db_session
from backend.app.core.security import hash_password
from backend.database.schema import init_db


def seed_database() -> None:
    """Populate initial demo admin, professors, students, and timetable rows."""
    init_db()

    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "ChanakyaAdmin!2026")
    prof_password = os.getenv("SEED_PROF_PASSWORD", "Professor!2026")
    student_default_pw = os.getenv("SEED_STUDENT_PASSWORD", "Student!2026")

    with db_session() as conn:
        # 1. Admin (no hardcoded admin123)
        conn.execute(
            """
            INSERT OR IGNORE INTO admins (username, name, email, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            ("admin", "Chanakya Administrator", "admin@campuschanakya.edu", hash_password(admin_password)),
        )

        # 2. Professors
        professors = [
            ("PROF001", "Dr. Kautilya Sharma", "kautilya@campuschanakya.edu", "CSE"),
            ("PROF002", "Dr. Aryabhata Verma", "aryabhata@campuschanakya.edu", "ECE"),
        ]
        for emp_id, name, email, dept in professors:
            conn.execute(
                """
                INSERT OR IGNORE INTO teachers (emp_id, name, email, password_hash, department)
                VALUES (?, ?, ?, ?, ?)
                """,
                (emp_id, name, email, hash_password(prof_password), dept),
            )

        # 3. Students (must_change_password = 1 by default)
        students = [
            ("2024CSE001", "Aarav Mishra", "aarav@campuschanakya.edu", "CSE", 4, "A", '["AI/ML", "Coding Club"]'),
            ("2024CSE002", "Diya Nair", "diya@campuschanakya.edu", "CSE", 4, "A", '["Robotics", "Debate"]'),
        ]
        for reg_no, name, email, branch, sem, batch, interests in students:
            conn.execute(
                """
                INSERT OR IGNORE INTO students
                    (reg_no, name, email, password_hash, must_change_password, branch, semester, batch, interests)
                VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?)
                """,
                (reg_no, name, email, hash_password(student_default_pw), branch, sem, batch, interests),
            )

        # 4. Sample timetable slot if empty
        existing_slots = conn.execute("SELECT COUNT(*) FROM timetable").fetchone()[0]
        if existing_slots == 0:
            prof = conn.execute("SELECT id FROM teachers WHERE emp_id = 'PROF001'").fetchone()
            prof_id = prof["id"] if prof else None
            conn.execute(
                """
                INSERT INTO timetable
                    (day_of_week, start_time, end_time, subject_code, subject_name, slot_type, room, branch, semester, batch, teacher_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                ("Monday", "09:00", "10:00", "CS401", "Machine Learning", "lecture", "LH-101", "CSE", 4, "A", prof_id),
            )


if __name__ == "__main__":
    seed_database()
    print("Database seeded successfully.")

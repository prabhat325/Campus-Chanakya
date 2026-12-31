"""Idempotent database seed script for local development and testing."""

import os

from backend.app.core.database import db_session
from backend.app.core.security import hash_password
from backend.database.schema import init_db


def seed_database(include_demo_data: bool = False) -> None:
    """Populate baseline accounts (and full demo records when include_demo_data=True)."""
    init_db()

    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "ChanakyaAdmin!2026")
    prof_password = os.getenv("SEED_PROF_PASSWORD", "Professor!2026")
    student_default_pw = os.getenv("SEED_STUDENT_PASSWORD", "Student!2026")

    with db_session() as conn:
        # 1. Admin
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
            ("PROF002", "Dr. Aryabhata Verma", "aryabhata@campuschanakya.edu", "CSE"),
            ("PROF003", "Dr. Gargi Vachaknavi", "gargi@campuschanakya.edu", "ECE"),
        ]
        for emp_id, name, email, dept in professors:
            conn.execute(
                """
                INSERT OR IGNORE INTO teachers (emp_id, name, email, password_hash, department)
                VALUES (?, ?, ?, ?, ?)
                """,
                (emp_id, name, email, hash_password(prof_password), dept),
            )

        prof1 = conn.execute("SELECT id FROM teachers WHERE emp_id = 'PROF001'").fetchone()["id"]
        prof2 = conn.execute("SELECT id FROM teachers WHERE emp_id = 'PROF002'").fetchone()["id"]

        # 3. Students (CSE Sem 4 Batch A)
        students = [
            ("2024CSE001", "Aarav Mishra", "aarav@campuschanakya.edu", "CSE", 4, "A", '["AI/ML", "Coding Club"]'),
            ("2024CSE002", "Diya Nair", "diya@campuschanakya.edu", "CSE", 4, "A", '["Robotics", "Debate"]'),
            ("2024CSE003", "Kabir Sen", "kabir@campuschanakya.edu", "CSE", 4, "A", '["Hackathons", "Python"]'),
            ("2024CSE004", "Ananya Rao", "ananya@campuschanakya.edu", "CSE", 4, "A", '["Music", "Drama"]'),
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

        stu1 = conn.execute("SELECT id FROM students WHERE reg_no = '2024CSE001'").fetchone()["id"]
        stu2 = conn.execute("SELECT id FROM students WHERE reg_no = '2024CSE002'").fetchone()["id"]
        stu3 = conn.execute("SELECT id FROM students WHERE reg_no = '2024CSE003'").fetchone()["id"]
        stu4 = conn.execute("SELECT id FROM students WHERE reg_no = '2024CSE004'").fetchone()["id"]

        # 4. Baseline timetable slot
        if conn.execute("SELECT COUNT(*) FROM timetable").fetchone()[0] == 0:
            conn.execute(
                """
                INSERT INTO timetable
                    (day_of_week, start_time, end_time, subject_code, subject_name,
                     slot_type, room, branch, semester, batch, teacher_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                ("Monday", "09:00", "10:00", "CS401", "Machine Learning", "lecture", "LH-101", "CSE", 4, "A", prof1),
            )

        if not include_demo_data:
            return

        # 4b. Extended Weekly Timetable (CSE Sem 4 Batch A)
        if conn.execute("SELECT COUNT(*) FROM timetable").fetchone()[0] == 1:
            slots = [
                ("Monday", "10:00", "11:00", "CS402", "Operating Systems", "lecture", "LH-102", "CSE", 4, "A", prof2),
                ("Monday", "12:00", "13:00", "BREAK", "Lunch Break", "break", "Campus", "CSE", 4, "A", None),
                ("Tuesday", "09:00", "10:00", "CS403", "Database Management Systems", "lecture", "LH-101", "CSE", 4, "A", prof1),
                ("Tuesday", "14:00", "16:00", "CS405L", "Machine Learning Lab", "lab", "LAB-1", "CSE", 4, "A", prof1),
                ("Wednesday", "10:00", "11:00", "CS402", "Operating Systems", "lecture", "LH-102", "CSE", 4, "A", prof2),
                ("Wednesday", "11:00", "12:00", "CS404", "Computer Networks", "lecture", "LH-103", "CSE", 4, "A", prof2),
                ("Thursday", "09:00", "10:00", "CS401", "Machine Learning", "lecture", "LH-101", "CSE", 4, "A", prof1),
                ("Thursday", "14:00", "16:00", "CS406L", "OS & Networks Lab", "lab", "CS-LAB-2", "CSE", 4, "A", prof2),
                ("Friday", "10:00", "11:00", "CS403", "Database Management Systems", "lecture", "LH-101", "CSE", 4, "A", prof1),
            ]
            conn.executemany(
                """
                INSERT INTO timetable
                    (day_of_week, start_time, end_time, subject_code, subject_name,
                     slot_type, room, branch, semester, batch, teacher_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                slots,
            )

        # 5. Attendance logs (varied across students for realistic Risk & Bunk Advisor)
        if conn.execute("SELECT COUNT(*) FROM attendance_logs").fetchone()[0] == 0:
            slot_ids = [
                r["id"]
                for r in conn.execute(
                    "SELECT id FROM timetable WHERE slot_type != 'break' ORDER BY id LIMIT 4"
                ).fetchall()
            ]
            dates = ["2026-12-01", "2026-12-03", "2026-12-08", "2026-12-10", "2026-12-15"]
            for s_id, present_ratio in [(stu1, 0.9), (stu2, 0.8), (stu3, 0.65), (stu4, 0.5)]:
                idx = 0
                for tt_id in slot_ids:
                    for dt in dates:
                        idx += 1
                        status = "present" if ((idx % 10) / 10.0) < present_ratio else "absent"
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO attendance_logs (student_id, timetable_id, date, status, marked_by)
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (s_id, tt_id, dt, status, prof1),
                        )

        # 6. Assignments
        if conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0] == 0:
            assignments = [
                ("Gradient Boosting & SHAP Lab", "Implement regression trees and explain top-3 features.", "CS401", "CSE", 4, "2027-01-12", prof1),
                ("Virtual Memory Page Replacement", "Simulate LRU and Clock algorithms in C/Python.", "CS402", "CSE", 4, "2027-01-18", prof2),
                ("ER Diagram & B+ Tree Indexing", "Normalize schema to BCNF and benchmark B+ tree lookups.", "CS403", "CSE", 4, "2026-12-20", prof1),
            ]
            conn.executemany(
                """
                INSERT INTO assignments (title, description, subject_code, branch, semester, due_date, teacher_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                assignments,
            )

        # 7. Results (Sem 2 & Sem 3)
        if conn.execute("SELECT COUNT(*) FROM results").fetchone()[0] == 0:
            result_rows = [
                (stu1, 2, "CS201", "Data Structures", 36, 54, 90, "A+", 10.0, 4),
                (stu1, 2, "CS202", "Discrete Mathematics", 33, 50, 83, "A", 9.0, 4),
                (stu1, 3, "CS301", "Algorithms", 35, 52, 87, "A", 9.0, 4),
                (stu1, 3, "CS302", "Computer Organization", 32, 49, 81, "A", 9.0, 4),
                (stu2, 3, "CS301", "Algorithms", 31, 45, 76, "B+", 8.0, 4),
                (stu3, 3, "CS301", "Algorithms", 20, 34, 54, "C", 6.0, 4),
                (stu4, 3, "CS301", "Algorithms", 15, 27, 42, "D", 5.0, 4),
            ]
            conn.executemany(
                """
                INSERT OR IGNORE INTO results
                    (student_id, semester, subject_code, subject_name,
                     internal_marks, external_marks, total_marks, grade, grade_points, credits)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                result_rows,
            )

        # 8. Clean Feed posts + 1 held post for Admin Moderation Queue
        if conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 0:
            conn.execute(
                """
                INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status, upvotes)
                VALUES (?, ?, ?, ?, ?, 'approved', 5)
                """,
                ("Central Library Exam Hours", "Can we request extended library hours until 1 AM during mid-sems?", "Academics", "Anonymous Scholar", stu1),
            )
            conn.execute(
                """
                INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status, upvotes)
                VALUES (?, ?, ?, ?, ?, 'approved', 8)
                """,
                ("Hackathon Team Search", "Looking for a React + ML teammate for Avishkar Hackathon this weekend!", "Events", "Anonymous Scholar", stu2),
            )
            cur = conn.execute(
                """
                INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status)
                VALUES (?, ?, ?, ?, ?, 'held')
                """,
                ("Unfair grading rant", "Stop messaging everyone you pathetic loser, nobody wants you here.", "General", "Anonymous Scholar", stu3),
            )
            conn.execute(
                """
                INSERT INTO moderation_reviews (post_id, labels_json, confidence, model_name, model_version, admin_decision)
                VALUES (?, '["toxic", "harassment"]', 0.88, 'tfidf_ovr_logreg', '1.0.0', 'pending')
                """,
                (cur.lastrowid,),
            )

        # 9. Rooms & Faculty Availability for F7 Optimiser
        for code, cap, rtype in [("LH-101", 80, "lecture"), ("LH-102", 80, "lecture"), ("LH-103", 60, "lecture"), ("LAB-1", 40, "lab"), ("CS-LAB-2", 40, "lab")]:
            conn.execute(
                "INSERT OR IGNORE INTO rooms (room_code, capacity, room_type) VALUES (?, ?, ?)",
                (code, cap, rtype),
            )


if __name__ == "__main__":
    seed_database(include_demo_data=True)
    print("Database seeded successfully.")

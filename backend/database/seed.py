"""Idempotent database seed script for local development and testing."""

import json
import os

from backend.app.core.database import db_session
from backend.app.core.security import hash_password
from backend.app.services.assignment_questions import get_subject_questions
from backend.database.schema import init_db

_DEPARTMENTS = ["CSE", "ECE", "EE", "ME", "CE", "MNC"]

_FIRST_NAMES = [
    "Aarav", "Diya", "Kabir", "Ananya", "Rohan", "Ishaan", "Meera", "Siddharth",
    "Tanvi", "Arjun", "Neha", "Pranav", "Riya", "Vikram", "Sneha", "Aditya",
    "Kavya", "Manav", "Pooja", "Harsh", "Shruti", "Nikhil", "Aditi", "Varun",
    "Sanya", "Dev", "Kriti", "Yash", "Nandini", "Kunal", "Swati", "Gaurav",
    "Simran", "Rahul", "Ayesha", "Vivek", "Tara", "Abhishek", "Nisha", "Saurabh",
    "Isha", "Deepak", "Bhavna", "Mayank", "Zoya", "Tushar", "Palak", "Rishabh",
    "Anjali", "Karan",
]

_LAST_NAMES = [
    "Mishra", "Nair", "Sen", "Rao", "Kulkarni", "Verma", "Iyer", "Joshi",
    "Deshmukh", "Chauhan", "Chatterjee", "Menon", "Kapoor", "Roy", "Tiwari",
    "Sharma", "Patel", "Gupta", "Singh", "Agarwal", "Bhatt", "Pandey", "Saxena",
    "Malhotra", "Mehta",
]

_INTEREST_POOL = [
    '["AI/ML", "Coding Club"]',
    '["Robotics", "IoT"]',
    '["VLSI", "Circuits"]',
    '["Mathematics", "Quant"]',
    '["Automotive", "CAD"]',
    '["Civil", "Sustainability"]',
    '["Debate", "MUN"]',
    '["Music", "Drama"]',
    '["Photography", "Filmmaking"]',
    '["Chess", "Sports"]',
]

_DEPT_SUBJECTS: dict[str, list[tuple[str, str, str, str]]] = {
    "CSE": [
        ("CS401", "Machine Learning", "lecture", "LH-101"),
        ("CS402", "Operating Systems", "lecture", "LH-102"),
        ("CS403", "Database Management Systems", "lecture", "LH-101"),
        ("CS404", "Computer Networks", "lecture", "LH-103"),
        ("CS405L", "Machine Learning Lab", "lab", "LAB-1"),
        ("CS406L", "OS & Networks Lab", "lab", "CS-LAB-2"),
    ],
    "ECE": [
        ("EC401", "Digital Signal Processing", "lecture", "EC-201"),
        ("EC402", "VLSI Design", "lecture", "EC-202"),
        ("EC403", "Analog & Digital Communication", "lecture", "EC-201"),
        ("EC404", "Microprocessors & Interfacing", "lecture", "EC-203"),
        ("EC405L", "VLSI & FPGA Lab", "lab", "EC-LAB-1"),
        ("EC406L", "DSP Simulation Lab", "lab", "EC-LAB-2"),
    ],
    "EE": [
        ("EE401", "Power Systems Analysis", "lecture", "EE-101"),
        ("EE402", "Control Systems", "lecture", "EE-102"),
        ("EE403", "Power Electronics", "lecture", "EE-101"),
        ("EE404", "Electrical Machines II", "lecture", "EE-103"),
        ("EE405L", "Power Electronics Lab", "lab", "EE-LAB-1"),
        ("EE406L", "Control Systems Lab", "lab", "EE-LAB-2"),
    ],
    "ME": [
        ("ME401", "Fluid Mechanics & Machinery", "lecture", "ME-101"),
        ("ME402", "Applied Thermodynamics", "lecture", "ME-102"),
        ("ME403", "Machine Design", "lecture", "ME-101"),
        ("ME404", "Manufacturing Technology", "lecture", "ME-103"),
        ("ME405L", "CAD & Finite Element Lab", "lab", "ME-LAB-1"),
        ("ME406L", "Thermal Engineering Lab", "lab", "ME-LAB-2"),
    ],
    "CE": [
        ("CE401", "Structural Analysis II", "lecture", "CE-101"),
        ("CE402", "Geotechnical Engineering", "lecture", "CE-102"),
        ("CE403", "Transportation Engineering", "lecture", "CE-101"),
        ("CE404", "Hydrology & Water Resources", "lecture", "CE-103"),
        ("CE405L", "Concrete & Materials Lab", "lab", "CE-LAB-1"),
        ("CE406L", "Surveying & GIS Lab", "lab", "CE-LAB-2"),
    ],
    "MNC": [
        ("MA401", "Probability & Stochastic Processes", "lecture", "MA-101"),
        ("MA402", "Abstract Algebra & Number Theory", "lecture", "MA-102"),
        ("MA403", "Numerical Optimization", "lecture", "MA-101"),
        ("MA404", "Design & Analysis of Algorithms", "lecture", "LH-103"),
        ("MA405L", "Scientific Computing Lab", "lab", "MA-LAB-1"),
        ("MA406L", "Cryptography & Quant Lab", "lab", "MA-LAB-2"),
    ],
}


def seed_database(
    include_demo_data: bool = False,
    force_password_change: bool = True,
) -> None:
    """Populate baseline accounts (and 50 students/50 teachers/6-dept data when include_demo_data=True)."""
    init_db()

    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "ChanakyaAdmin!2026")
    prof_password = os.getenv("SEED_PROF_PASSWORD", "Professor!2026")
    student_default_pw = os.getenv("SEED_STUDENT_PASSWORD", "Student!2026")

    prof_hash = hash_password(prof_password)
    stu_hash = hash_password(student_default_pw)

    with db_session() as conn:
        # 1. Admin
        conn.execute(
            """
            INSERT OR IGNORE INTO admins (username, name, email, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            ("admin", "Chanakya Administrator", "admin@campuschanakya.edu", hash_password(admin_password)),
        )

        # 2. Baseline Professors (needed by pytest suite)
        baseline_profs = [
            ("PROF001", "Dr. Kautilya Sharma", "kautilya@campuschanakya.edu", "CSE"),
            ("PROF002", "Dr. Aryabhata Verma", "aryabhata@campuschanakya.edu", "ECE"),
        ]
        for emp_id, name, email, dept in baseline_profs:
            conn.execute(
                """
                INSERT OR IGNORE INTO teachers (emp_id, name, email, password_hash, department)
                VALUES (?, ?, ?, ?, ?)
                """,
                (emp_id, name, email, prof_hash, dept),
            )

        # 3. Baseline Students (needed by pytest suite)
        baseline_students = [
            ("2024CSE001", "Aarav Mishra", "aarav@campuschanakya.edu", "CSE", 4, "A", '["AI/ML", "Coding Club"]'),
            ("2024CSE002", "Diya Nair", "diya@campuschanakya.edu", "CSE", 4, "A", '["Robotics", "Debate"]'),
        ]
        must_change_flag = 1 if force_password_change else 0
        for reg_no, name, email, branch, sem, batch, interests in baseline_students:
            conn.execute(
                """
                INSERT OR IGNORE INTO students
                    (reg_no, name, email, password_hash, must_change_password, branch, semester, batch, interests)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (reg_no, name, email, stu_hash, must_change_flag, branch, sem, batch, interests),
            )

        prof1 = conn.execute("SELECT id FROM teachers WHERE emp_id = 'PROF001'").fetchone()["id"]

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

        # --- Extended Demo Data: 50 Teachers, 50 Students, 6 Departments ---
        # Seed remaining 48 teachers (PROF003..PROF050) across CSE, ECE, EE, ME, CE, MNC
        for idx in range(3, 51):
            dept = _DEPARTMENTS[(idx - 1) % len(_DEPARTMENTS)]
            fname = _FIRST_NAMES[(idx + 5) % len(_FIRST_NAMES)]
            lname = _LAST_NAMES[(idx * 3) % len(_LAST_NAMES)]
            emp_id = f"PROF{idx:03d}"
            conn.execute(
                """
                INSERT OR IGNORE INTO teachers (emp_id, name, email, password_hash, department)
                VALUES (?, ?, ?, ?, ?)
                """,
                (emp_id, f"Dr. {fname} {lname}", f"prof{idx:03d}@campuschanakya.edu", prof_hash, dept),
            )

        # Seed remaining 48 students (total 50 across CSE, ECE, EE, ME, CE, MNC)
        dept_counts = {"CSE": 2, "ECE": 0, "EE": 0, "ME": 0, "CE": 0, "MNC": 0}
        for idx in range(3, 51):
            dept = _DEPARTMENTS[(idx - 1) % len(_DEPARTMENTS)]
            dept_counts[dept] += 1
            reg_no = f"2024{dept}{dept_counts[dept]:03d}"
            fname = _FIRST_NAMES[(idx - 1) % len(_FIRST_NAMES)]
            lname = _LAST_NAMES[(idx * 2) % len(_LAST_NAMES)]
            interests = _INTEREST_POOL[idx % len(_INTEREST_POOL)]
            conn.execute(
                """
                INSERT OR IGNORE INTO students
                    (reg_no, name, email, password_hash, must_change_password, branch, semester, batch, interests)
                VALUES (?, ?, ?, ?, ?, ?, 4, 'A', ?)
                """,
                (reg_no, f"{fname} {lname}", f"{reg_no.lower()}@campuschanakya.edu", stu_hash, must_change_flag, dept, interests),
            )

        # Map teachers by department
        teachers_by_dept: dict[str, list[int]] = {d: [] for d in _DEPARTMENTS}
        for r in conn.execute("SELECT id, department FROM teachers ORDER BY id").fetchall():
            if r["department"] in teachers_by_dept:
                teachers_by_dept[r["department"]].append(r["id"])

        # Seed Mon-Fri timetables for all 6 departments
        if conn.execute("SELECT COUNT(*) FROM timetable").fetchone()[0] <= 1:
            day_time_grid = [
                ("Monday", "10:00", "11:00"),
                ("Tuesday", "09:00", "10:00"),
                ("Wednesday", "11:00", "12:00"),
                ("Thursday", "09:00", "10:00"),
                ("Tuesday", "14:00", "16:00"),
                ("Thursday", "14:00", "16:00"),
            ]
            for dept, subjects in _DEPT_SUBJECTS.items():
                dept_profs = teachers_by_dept[dept] or [prof1]
                # Lunch break for each department
                conn.execute(
                    """
                    INSERT INTO timetable
                        (day_of_week, start_time, end_time, subject_code, subject_name,
                         slot_type, room, branch, semester, batch, teacher_id)
                    VALUES ('Monday', '12:00', '13:00', 'BREAK', 'Lunch Break', 'break', 'Campus', ?, 4, 'A', NULL)
                    """,
                    (dept,),
                )
                for s_idx, (code, name, stype, room) in enumerate(subjects):
                    if dept == "CSE" and code == "CS401" and s_idx == 0:
                        continue  # already seeded as baseline slot
                    day, start, end = day_time_grid[s_idx % len(day_time_grid)]
                    t_id = dept_profs[s_idx % len(dept_profs)]
                    conn.execute(
                        """
                        INSERT INTO timetable
                            (day_of_week, start_time, end_time, subject_code, subject_name,
                             slot_type, room, branch, semester, batch, teacher_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 4, 'A', ?)
                        """,
                        (day, start, end, code, name, stype, room, dept, t_id),
                    )

        # Seed attendance logs & Sem 2/3 results for all 50 students
        all_students = conn.execute("SELECT id, branch FROM students ORDER BY id").fetchall()
        if conn.execute("SELECT COUNT(*) FROM attendance_logs").fetchone()[0] == 0:
            dates = ["2026-12-01", "2026-12-04", "2026-12-08", "2026-12-11", "2026-12-15"]
            for s_idx, stu in enumerate(all_students):
                dept_slots = conn.execute(
                    "SELECT id, teacher_id FROM timetable WHERE branch = ? AND slot_type != 'break' LIMIT 3",
                    (stu["branch"],),
                ).fetchall()
                present_ratio = [0.92, 0.82, 0.68, 0.54][s_idx % 4]
                tick = 0
                for sl in dept_slots:
                    for dt in dates:
                        tick += 1
                        status = "present" if ((tick % 10) / 10.0) < present_ratio else "absent"
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO attendance_logs (student_id, timetable_id, date, status, marked_by)
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (stu["id"], sl["id"], dt, status, sl["teacher_id"] or prof1),
                        )

        if conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0] == 0:
            due_dates = [
                "2027-01-12",
                "2026-12-22",
                "2027-01-16",
                "2027-01-20",
                "2027-01-24",
                "2027-01-28",
            ]
            for dept, subjects in _DEPT_SUBJECTS.items():
                dept_teachers = teachers_by_dept[dept] or [prof1]
                for sub_idx, (code, sname, slot_type, _) in enumerate(subjects):
                    t_id = dept_teachers[sub_idx % len(dept_teachers)]
                    due = due_dates[sub_idx % len(due_dates)]
                    if slot_type == "lab":
                        title = f"{sname} — Practical Problem Set"
                        desc = f"Complete all 5 lab & implementation exercises for {code} ({sname})."
                    elif sub_idx == 1:
                        title = f"{sname} — Mid-Term Analytical Assignment"
                        desc = f"Solve all 5 analytical questions and submit your PDF report for {code}."
                    else:
                        title = f"{sname} — Problem Set {sub_idx + 1}"
                        desc = f"Answer all 5 core coursework questions for {code} ({sname})."
                    questions = get_subject_questions(code)
                    conn.execute(
                        """
                        INSERT INTO assignments (
                            title, description, subject_code, branch, semester, due_date, questions_json, teacher_id
                        )
                        VALUES (?, ?, ?, ?, 4, ?, ?, ?)
                        """,
                        (title, desc, code, dept, due, json.dumps(questions), t_id),
                    )

        if conn.execute("SELECT COUNT(*) FROM results").fetchone()[0] == 0:
            for s_idx, stu in enumerate(all_students):
                dept = stu["branch"]
                base_internal = [35, 30, 22, 16][s_idx % 4]
                base_external = [53, 46, 35, 27][s_idx % 4]
                for sem in (2, 3):
                    for sub_i in range(2):
                        code, sname, _, _ = _DEPT_SUBJECTS[dept][sub_i]
                        internal = float(min(40, base_internal + sub_i))
                        external = float(min(60, base_external + sem))
                        total = internal + external
                        if total >= 90:
                            grade, gp = "A+", 10.0
                        elif total >= 80:
                            grade, gp = "A", 9.0
                        elif total >= 70:
                            grade, gp = "B+", 8.0
                        elif total >= 60:
                            grade, gp = "B", 7.0
                        elif total >= 50:
                            grade, gp = "C", 6.0
                        else:
                            grade, gp = "D", 5.0
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO results
                                (student_id, semester, subject_code, subject_name,
                                 internal_marks, external_marks, total_marks, grade, grade_points, credits)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 4)
                            """,
                            (stu["id"], sem, f"{code}-S{sem}", sname, internal, external, total, grade, gp),
                        )

        # Clean Feed posts + held item for Moderation Queue
        if conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 0:
            stu1 = all_students[0]["id"]
            stu2 = all_students[1]["id"]
            stu3 = all_students[2]["id"]
            conn.execute(
                """
                INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status, upvotes)
                VALUES (?, ?, ?, 'Anonymous Scholar', ?, 'approved', 12)
                """,
                ("Central Library Exam Hours", "Can we request extended library hours until 1 AM during mid-sems?", "Academics", stu1),
            )
            conn.execute(
                """
                INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status, upvotes)
                VALUES (?, ?, ?, 'Anonymous Scholar', ?, 'approved', 9)
                """,
                ("Hack36 Team Formation", "Looking for a React + ML teammate for Avishkar Hack36 this weekend!", "Events", stu2),
            )
            cur = conn.execute(
                """
                INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status)
                VALUES (?, ?, ?, 'Anonymous Scholar', ?, 'held')
                """,
                ("Unfair grading rant", "Stop messaging everyone you pathetic loser, nobody wants you here.", "General", stu3),
            )
            conn.execute(
                """
                INSERT INTO moderation_reviews (post_id, labels_json, confidence, model_name, model_version, admin_decision)
                VALUES (?, ?, 0.88, 'tfidf_ovr_logreg', '1.0.0', 'pending')
                """,
                (cur.lastrowid, json.dumps(["toxic", "harassment"])),
            )

        # Rooms across all departments
        rooms = [
            ("LH-101", 90, "lecture"), ("LH-102", 90, "lecture"), ("LH-103", 70, "lecture"),
            ("EC-201", 70, "lecture"), ("EE-101", 70, "lecture"), ("ME-101", 70, "lecture"),
            ("CE-101", 70, "lecture"), ("MA-101", 70, "lecture"),
            ("LAB-1", 40, "lab"), ("CS-LAB-2", 40, "lab"), ("EC-LAB-1", 40, "lab"),
            ("EE-LAB-1", 40, "lab"), ("ME-LAB-1", 40, "lab"), ("CE-LAB-1", 40, "lab"), ("MA-LAB-1", 40, "lab"),
        ]
        for code, cap, rtype in rooms:
            conn.execute(
                "INSERT OR IGNORE INTO rooms (room_code, capacity, room_type) VALUES (?, ?, ?)",
                (code, cap, rtype),
            )


if __name__ == "__main__":
    seed_database(include_demo_data=True)
    print("Database seeded successfully.")

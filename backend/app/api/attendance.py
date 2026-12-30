"""Attendance router: student stats + bunk advisor, professor marking, report, and CSV export."""

import csv
import io
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse

from backend.app.core.database import get_db
from backend.app.core.security import require_role
from backend.app.schemas.attendance import (
    AttendanceMarkRequest,
    ProfessorReportRow,
    StudentAttendanceResponse,
    SubjectAttendanceSummary,
)
from backend.app.services.attendance_service import compute_attendance_advice

router = APIRouter(prefix="/api/attendance", tags=["attendance"])


@router.get("/me", response_model=StudentAttendanceResponse)
def get_my_attendance(
    target_pct: float = Query(default=75.0, ge=50.0, le=95.0),
    current_user: dict[str, Any] = Depends(require_role("student")),
    db: sqlite3.Connection = Depends(get_db),
) -> StudentAttendanceResponse:
    """Return subject-wise and overall attendance with bunk/recovery advice for the student."""
    student_id = int(current_user["sub"])
    rows = db.execute(
        """
        SELECT
            t.subject_code,
            t.subject_name,
            SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) AS present_count,
            COUNT(a.id) AS total_count
        FROM attendance_logs a
        JOIN timetable t ON a.timetable_id = t.id
        WHERE a.student_id = ?
        GROUP BY t.subject_code, t.subject_name
        ORDER BY t.subject_code
        """,
        (student_id,),
    ).fetchall()

    subjects: list[SubjectAttendanceSummary] = []
    total_present = 0
    total_classes = 0

    for row in rows:
        present = int(row["present_count"] or 0)
        total = int(row["total_count"] or 0)
        total_present += present
        total_classes += total
        advice = compute_attendance_advice(present, total, target_pct=target_pct)
        subjects.append(
            SubjectAttendanceSummary(
                subject_code=row["subject_code"],
                subject_name=row["subject_name"],
                **advice,
            )
        )

    overall_advice = compute_attendance_advice(total_present, total_classes, target_pct=target_pct)
    overall = SubjectAttendanceSummary(
        subject_code="ALL",
        subject_name="Overall Attendance",
        **overall_advice,
    )
    return StudentAttendanceResponse(target_pct=target_pct, overall=overall, subjects=subjects)


@router.post("/mark", status_code=status.HTTP_200_OK)
def mark_attendance(
    payload: AttendanceMarkRequest,
    current_user: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, int | str]:
    """Mark or update attendance for a professor's own timetable slot."""
    prof_id = int(current_user["sub"])
    slot = db.execute(
        "SELECT id, teacher_id FROM timetable WHERE id = ?",
        (payload.timetable_id,),
    ).fetchone()
    if slot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Timetable slot not found.")
    if slot["teacher_id"] != prof_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only mark attendance for your own classes.",
        )

    for item in payload.records:
        db.execute(
            """
            INSERT INTO attendance_logs (student_id, timetable_id, date, status, marked_by)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(student_id, timetable_id, date)
            DO UPDATE SET status = excluded.status, marked_by = excluded.marked_by
            """,
            (item.student_id, payload.timetable_id, payload.date, item.status, prof_id),
        )

    return {"message": "Attendance recorded.", "count": len(payload.records)}


@router.get("/report", response_model=list[ProfessorReportRow])
def get_professor_report(
    current_user: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[ProfessorReportRow]:
    """Return attendance summary for students in the professor's classes."""
    prof_id = int(current_user["sub"])
    rows = db.execute(
        """
        SELECT
            s.id AS student_id,
            s.reg_no,
            s.name AS student_name,
            t.subject_code,
            t.subject_name,
            SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) AS present_count,
            COUNT(a.id) AS total_count
        FROM timetable t
        JOIN students s ON s.branch = t.branch AND s.semester = t.semester AND s.batch = t.batch
        LEFT JOIN attendance_logs a ON a.student_id = s.id AND a.timetable_id = t.id
        WHERE t.teacher_id = ?
        GROUP BY s.id, s.reg_no, s.name, t.subject_code, t.subject_name
        ORDER BY t.subject_code, s.reg_no
        """,
        (prof_id,),
    ).fetchall()

    report: list[ProfessorReportRow] = []
    for row in rows:
        present = int(row["present_count"] or 0)
        total = int(row["total_count"] or 0)
        pct = round((present / total) * 100.0, 2) if total > 0 else 0.0
        report.append(
            ProfessorReportRow(
                student_id=row["student_id"],
                reg_no=row["reg_no"],
                student_name=row["student_name"],
                subject_code=row["subject_code"],
                subject_name=row["subject_name"],
                present=present,
                total=total,
                percentage=pct,
            )
        )
    return report


@router.get("/export")
def export_professor_report_csv(
    current_user: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> StreamingResponse:
    """Export the professor's class attendance report as CSV."""
    rows = get_professor_report(current_user=current_user, db=db)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Reg No", "Student Name", "Subject Code", "Subject Name", "Present", "Total", "Percentage"])
    for r in rows:
        writer.writerow([r.reg_no, r.student_name, r.subject_code, r.subject_name, r.present, r.total, r.percentage])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=attendance_report.csv"},
    )

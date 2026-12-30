"""Results router: 10-point grading, SGPA/CGPA calculation, and professor entry."""

from collections import defaultdict
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, status

from backend.app.core.database import get_db
from backend.app.core.security import require_role
from backend.app.schemas.results import (
    ResultRowResponse,
    ResultSubmissionRequest,
    SemesterSummary,
    StudentResultsResponse,
)

router = APIRouter(prefix="/api/results", tags=["results"])


def compute_grade(total_marks: float) -> tuple[str, float]:
    """Compute letter grade and 10-point grade points from total marks (out of 100)."""
    if total_marks >= 90:
        return "A+", 10.0
    if total_marks >= 80:
        return "A", 9.0
    if total_marks >= 70:
        return "B+", 8.0
    if total_marks >= 60:
        return "B", 7.0
    if total_marks >= 50:
        return "C", 6.0
    if total_marks >= 40:
        return "D", 5.0
    return "F", 0.0


@router.get("/me", response_model=StudentResultsResponse)
def get_my_results(
    current_user: dict[str, Any] = Depends(require_role("student")),
    db: sqlite3.Connection = Depends(get_db),
) -> StudentResultsResponse:
    """Return semester-wise results, SGPA, and overall CGPA for the logged-in student."""
    student_id = int(current_user["sub"])
    rows = db.execute(
        """
        SELECT r.*, s.reg_no, s.name AS student_name
        FROM results r
        JOIN students s ON r.student_id = s.id
        WHERE r.student_id = ?
        ORDER BY r.semester ASC, r.subject_code ASC
        """,
        (student_id,),
    ).fetchall()

    grouped: dict[int, list[ResultRowResponse]] = defaultdict(list)
    for row in rows:
        grouped[int(row["semester"])].append(ResultRowResponse(**dict(row)))

    semesters: list[SemesterSummary] = []
    overall_weighted = 0.0
    overall_credits = 0

    for sem in sorted(grouped.keys()):
        subj_list = grouped[sem]
        sem_credits = sum(s.credits for s in subj_list)
        sem_weighted = sum(s.grade_points * s.credits for s in subj_list)
        sgpa = round(sem_weighted / sem_credits, 2) if sem_credits > 0 else 0.0
        overall_weighted += sem_weighted
        overall_credits += sem_credits
        semesters.append(
            SemesterSummary(
                semester=sem,
                sgpa=sgpa,
                total_credits=sem_credits,
                subjects=subj_list,
            )
        )

    cgpa = round(overall_weighted / overall_credits, 2) if overall_credits > 0 else 0.0
    return StudentResultsResponse(cgpa=cgpa, total_credits=overall_credits, semesters=semesters)


@router.post("", status_code=status.HTTP_200_OK)
def submit_results(
    payload: ResultSubmissionRequest,
    _prof: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, int | str]:
    """Insert or update exam results for a subject (professor only)."""
    for item in payload.items:
        total = round(item.internal_marks + item.external_marks, 2)
        grade, gp = compute_grade(total)
        db.execute(
            """
            INSERT INTO results (
                student_id, semester, subject_code, subject_name,
                internal_marks, external_marks, total_marks, grade, grade_points, credits
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id, semester, subject_code)
            DO UPDATE SET
                subject_name = excluded.subject_name,
                internal_marks = excluded.internal_marks,
                external_marks = excluded.external_marks,
                total_marks = excluded.total_marks,
                grade = excluded.grade,
                grade_points = excluded.grade_points,
                credits = excluded.credits
            """,
            (
                item.student_id,
                payload.semester,
                payload.subject_code,
                payload.subject_name,
                item.internal_marks,
                item.external_marks,
                total,
                grade,
                gp,
                item.credits,
            ),
        )
    return {"message": "Results saved successfully.", "count": len(payload.items)}


@router.get("/class", response_model=list[ResultRowResponse])
def get_class_results(
    _prof: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[ResultRowResponse]:
    """Return recorded results for professor review."""
    rows = db.execute(
        """
        SELECT r.*, s.reg_no, s.name AS student_name
        FROM results r
        JOIN students s ON r.student_id = s.id
        ORDER BY r.semester DESC, r.subject_code ASC, s.reg_no ASC
        """
    ).fetchall()
    return [ResultRowResponse(**dict(r)) for r in rows]

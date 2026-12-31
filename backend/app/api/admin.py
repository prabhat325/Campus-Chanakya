"""Admin management router: student and professor accounts."""

from datetime import datetime, timezone
import csv
import io
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from backend.app.core.database import get_db
from backend.app.core.security import hash_password, require_role
from backend.app.schemas.admin import (
    AdminProfessorCreate,
    AdminProfessorResponse,
    AdminStudentCreate,
    AdminStudentResponse,
    SupportRequestResponse,
    SupportResolveRequest,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/students", response_model=list[AdminStudentResponse])
def list_students(
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[AdminStudentResponse]:
    """List all students (admin only)."""
    rows = db.execute(
        """
        SELECT id, reg_no, name, email, must_change_password, branch, semester, batch, created_at
        FROM students
        ORDER BY reg_no ASC
        """
    ).fetchall()
    return [
        AdminStudentResponse(
            **{**dict(r), "must_change_password": bool(r["must_change_password"])}
        )
        for r in rows
    ]


@router.post("/students", response_model=AdminStudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    payload: AdminStudentCreate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> AdminStudentResponse:
    """Create a student account with Argon2 hashed default password."""
    try:
        cursor = db.execute(
            """
            INSERT INTO students
                (reg_no, name, email, password_hash, must_change_password, branch, semester, batch)
            VALUES (?, ?, ?, ?, 1, ?, ?, ?)
            """,
            (
                payload.reg_no,
                payload.name,
                payload.email,
                hash_password(payload.password),
                payload.branch,
                payload.semester,
                payload.batch,
            ),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student with this registration number or email already exists.",
        ) from exc

    row = db.execute(
        """
        SELECT id, reg_no, name, email, must_change_password, branch, semester, batch, created_at
        FROM students WHERE id = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()
    return AdminStudentResponse(
        **{**dict(row), "must_change_password": bool(row["must_change_password"])}
    )


@router.post("/students/bulk-csv", status_code=status.HTTP_201_CREATED)
async def bulk_upload_students_csv(
    file: UploadFile = File(...),
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, int]:
    """Bulk-enroll students from a CSV file (reg_no,name,email,branch,semester,batch)."""
    raw = (await file.read()).decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    default_hash = hash_password("Student!2026")
    inserted = 0
    skipped = 0

    for row in reader:
        reg_no = (row.get("reg_no") or "").strip()
        name = (row.get("name") or "").strip()
        email = (row.get("email") or "").strip()
        branch = (row.get("branch") or "CSE").strip()
        semester = int((row.get("semester") or "1").strip())
        batch = (row.get("batch") or "A").strip()

        if not reg_no or not name or not email:
            skipped += 1
            continue

        try:
            db.execute(
                """
                INSERT INTO students
                    (reg_no, name, email, password_hash, must_change_password, branch, semester, batch)
                VALUES (?, ?, ?, ?, 1, ?, ?, ?)
                """,
                (reg_no, name, email, default_hash, branch, semester, batch),
            )
            inserted += 1
        except sqlite3.IntegrityError:
            skipped += 1

    return {"inserted": inserted, "skipped": skipped}


@router.delete("/students/{student_id}", status_code=status.HTTP_200_OK)
def delete_student(
    student_id: int,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Delete a student account (admin only)."""
    cursor = db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")
    return {"message": "Student deleted."}


@router.get("/professors", response_model=list[AdminProfessorResponse])
def list_professors(
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[AdminProfessorResponse]:
    """List all professors (admin only)."""
    rows = db.execute(
        "SELECT id, emp_id, name, email, department, created_at FROM teachers ORDER BY emp_id ASC"
    ).fetchall()
    return [AdminProfessorResponse(**dict(r)) for r in rows]


@router.post("/professors", response_model=AdminProfessorResponse, status_code=status.HTTP_201_CREATED)
def create_professor(
    payload: AdminProfessorCreate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> AdminProfessorResponse:
    """Create a professor account with Argon2 hashed password."""
    try:
        cursor = db.execute(
            """
            INSERT INTO teachers (emp_id, name, email, password_hash, department)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload.emp_id,
                payload.name,
                payload.email,
                hash_password(payload.password),
                payload.department,
            ),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Professor with this employee ID or email already exists.",
        ) from exc

    row = db.execute(
        "SELECT id, emp_id, name, email, department, created_at FROM teachers WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return AdminProfessorResponse(**dict(row))


@router.delete("/professors/{prof_id}", status_code=status.HTTP_200_OK)
def delete_professor(
    prof_id: int,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Delete a professor account (admin only)."""
    cursor = db.execute("DELETE FROM teachers WHERE id = ?", (prof_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Professor not found.")
    return {"message": "Professor deleted."}


@router.get("/support-requests", response_model=list[SupportRequestResponse])
def list_support_requests(
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[SupportRequestResponse]:
    """List login/password recovery requests for admin review."""
    rows = db.execute(
        """
        SELECT * FROM support_requests
        ORDER BY CASE WHEN status = 'pending' THEN 0 ELSE 1 END, id DESC
        """
    ).fetchall()
    return [SupportRequestResponse(**dict(r)) for r in rows]


@router.post("/support-requests/{request_id}/resolve")
def resolve_support_request(
    request_id: int,
    payload: SupportResolveRequest,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Resolve a support request and optionally reset the matching student/professor password."""
    req = db.execute("SELECT * FROM support_requests WHERE id = ?", (request_id,)).fetchone()
    if req is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Support request not found.")

    ident = req["identifier_or_email"]
    reset_info = "Resolved without password reset."
    if payload.reset_password:
        stu = db.execute(
            "SELECT id FROM students WHERE reg_no = ? OR email = ?", (ident, ident)
        ).fetchone()
        if stu is not None:
            db.execute(
                "UPDATE students SET password_hash = ?, must_change_password = 1 WHERE id = ?",
                (hash_password("Student!2026"), stu["id"]),
            )
            reset_info = "Student password reset to Student!2026 (must change on login)."
        else:
            prof = db.execute(
                "SELECT id FROM teachers WHERE emp_id = ? OR email = ?", (ident, ident)
            ).fetchone()
            if prof is not None:
                db.execute(
                    "UPDATE teachers SET password_hash = ? WHERE id = ?",
                    (hash_password("Professor!2026"), prof["id"]),
                )
                reset_info = "Professor password reset to Professor!2026."
            else:
                reset_info = "No matching student/professor account found; marked resolved."

    db.execute(
        "UPDATE support_requests SET status = 'resolved', resolved_at = ? WHERE id = ?",
        (datetime.now(timezone.utc).isoformat(), request_id),
    )
    return {"message": reset_info}

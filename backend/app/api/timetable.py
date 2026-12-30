"""Timetable router for students, professors, and admins."""

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.timetable import TimetableSlotCreate, TimetableSlotResponse

router = APIRouter(prefix="/api/timetable", tags=["timetable"])


@router.get("", response_model=list[TimetableSlotResponse])
def list_timetable(
    branch: str | None = Query(default=None),
    semester: int | None = Query(default=None),
    batch: str | None = Query(default=None),
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> list[TimetableSlotResponse]:
    """Return timetable slots filtered by role or optional query parameters."""
    role = current_user["role"]
    user_id = int(current_user["sub"])

    base_query = """
        SELECT t.*, te.name AS teacher_name
        FROM timetable t
        LEFT JOIN teachers te ON t.teacher_id = te.id
    """
    conditions: list[str] = []
    params: list[Any] = []

    if role == "student":
        student = db.execute(
            "SELECT branch, semester, batch FROM students WHERE id = ?", (user_id,)
        ).fetchone()
        if student:
            conditions.extend(["t.branch = ?", "t.semester = ?", "t.batch = ?"])
            params.extend([student["branch"], student["semester"], student["batch"]])
    elif role == "professor":
        conditions.append("t.teacher_id = ?")
        params.append(user_id)
    else:
        if branch:
            conditions.append("t.branch = ?")
            params.append(branch)
        if semester is not None:
            conditions.append("t.semester = ?")
            params.append(semester)
        if batch:
            conditions.append("t.batch = ?")
            params.append(batch)

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)
    base_query += " ORDER BY t.day_of_week, t.start_time"

    rows = db.execute(base_query, params).fetchall()
    return [TimetableSlotResponse(**dict(row)) for row in rows]


@router.post("", response_model=TimetableSlotResponse, status_code=status.HTTP_201_CREATED)
def create_timetable_slot(
    payload: TimetableSlotCreate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> TimetableSlotResponse:
    """Create a timetable slot (admin only)."""
    cursor = db.execute(
        """
        INSERT INTO timetable
            (day_of_week, start_time, end_time, subject_code, subject_name,
             slot_type, room, branch, semester, batch, teacher_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.day_of_week,
            payload.start_time,
            payload.end_time,
            payload.subject_code,
            payload.subject_name,
            payload.slot_type,
            payload.room,
            payload.branch,
            payload.semester,
            payload.batch,
            payload.teacher_id,
        ),
    )
    row = db.execute(
        """
        SELECT t.*, te.name AS teacher_name
        FROM timetable t
        LEFT JOIN teachers te ON t.teacher_id = te.id
        WHERE t.id = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()
    return TimetableSlotResponse(**dict(row))


@router.delete("/{slot_id}", status_code=status.HTTP_200_OK)
def delete_timetable_slot(
    slot_id: int,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Delete a timetable slot by ID (admin only)."""
    cursor = db.execute("DELETE FROM timetable WHERE id = ?", (slot_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Timetable slot not found.")
    return {"message": "Timetable slot deleted."}

"""Timetable router for students, professors, and admins."""

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.timetable import (
    AvailabilityCreate,
    AvailabilityResponse,
    RoomCreate,
    RoomResponse,
    TimetableApproveRequest,
    TimetableGenerateRequest,
    TimetableGenerateResponse,
    TimetableSlotCreate,
    TimetableSlotResponse,
)
from backend.app.services.timetable_optimizer import optimize_timetable

router = APIRouter(prefix="/api/timetable", tags=["timetable"])
admin_timetable_router = APIRouter(prefix="/api/admin/timetable", tags=["timetable-admin"])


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


@admin_timetable_router.get("/rooms", response_model=list[RoomResponse])
def list_rooms(
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[RoomResponse]:
    """List configured classrooms and labs."""
    rows = db.execute("SELECT * FROM rooms ORDER BY room_code ASC").fetchall()
    return [RoomResponse(**dict(r)) for r in rows]


@admin_timetable_router.post("/rooms", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(
    payload: RoomCreate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> RoomResponse:
    """Add a classroom or laboratory for timetable optimization."""
    try:
        cursor = db.execute(
            "INSERT INTO rooms (room_code, capacity, room_type) VALUES (?, ?, ?)",
            (payload.room_code, payload.capacity, payload.room_type),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Room already exists.") from exc
    row = db.execute("SELECT * FROM rooms WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return RoomResponse(**dict(row))


@admin_timetable_router.get("/availability", response_model=list[AvailabilityResponse])
def list_availability(
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[AvailabilityResponse]:
    """List faculty availability constraints."""
    rows = db.execute("SELECT * FROM faculty_availability ORDER BY teacher_id, day_of_week").fetchall()
    return [
        AvailabilityResponse(**{**dict(r), "is_available": bool(r["is_available"])})
        for r in rows
    ]


@admin_timetable_router.post("/availability", response_model=AvailabilityResponse, status_code=status.HTTP_201_CREATED)
def upsert_availability(
    payload: AvailabilityCreate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> AvailabilityResponse:
    """Set faculty availability for a day/time window."""
    db.execute(
        """
        INSERT INTO faculty_availability (teacher_id, day_of_week, start_time, end_time, is_available)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(teacher_id, day_of_week, start_time, end_time)
        DO UPDATE SET is_available = excluded.is_available
        """,
        (
            payload.teacher_id,
            payload.day_of_week,
            payload.start_time,
            payload.end_time,
            1 if payload.is_available else 0,
        ),
    )
    row = db.execute(
        """
        SELECT * FROM faculty_availability
        WHERE teacher_id = ? AND day_of_week = ? AND start_time = ? AND end_time = ?
        """,
        (payload.teacher_id, payload.day_of_week, payload.start_time, payload.end_time),
    ).fetchone()
    return AvailabilityResponse(**{**dict(row), "is_available": bool(row["is_available"])})


@admin_timetable_router.post("/generate", response_model=TimetableGenerateResponse)
def generate_timetable_draft(
    payload: TimetableGenerateRequest,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> TimetableGenerateResponse:
    """Generate a clash-free draft timetable without publishing it yet."""
    room_rows = db.execute("SELECT * FROM rooms").fetchall()
    rooms = [dict(r) for r in room_rows]
    if not rooms:
        rooms = [
            {"room_code": "LH-101", "capacity": 60, "room_type": "lecture"},
            {"room_code": "LH-102", "capacity": 60, "room_type": "lecture"},
            {"room_code": "LAB-1", "capacity": 40, "room_type": "lab"},
        ]

    unavail_rows = db.execute(
        "SELECT teacher_id, day_of_week, start_time FROM faculty_availability WHERE is_available = 0"
    ).fetchall()
    unavail_set = {
        (int(r["teacher_id"]), r["day_of_week"], r["start_time"]) for r in unavail_rows
    }

    result = optimize_timetable(
        courses=[c.model_dump() for c in payload.courses],
        rooms=rooms,
        unavailable_slots=unavail_set,
        generations=payload.generations,
    )
    return TimetableGenerateResponse(
        draft=[TimetableSlotCreate(**s) for s in result["draft"]],
        clashes=result["clashes"],
        generations_run=result["generations_run"],
    )


@admin_timetable_router.post("/approve", status_code=status.HTTP_201_CREATED)
def approve_timetable_draft(
    payload: TimetableApproveRequest,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, int | str]:
    """Publish an admin-approved draft timetable into the live timetable table."""
    if payload.replace_existing:
        db.execute("DELETE FROM timetable")

    for s in payload.slots:
        db.execute(
            """
            INSERT INTO timetable
                (day_of_week, start_time, end_time, subject_code, subject_name,
                 slot_type, room, branch, semester, batch, teacher_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                s.day_of_week,
                s.start_time,
                s.end_time,
                s.subject_code,
                s.subject_name,
                s.slot_type,
                s.room,
                s.branch,
                s.semester,
                s.batch,
                s.teacher_id,
            ),
        )
    return {"message": "Timetable draft approved and published.", "count": len(payload.slots)}

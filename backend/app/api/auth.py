"""Authentication router: role-based login, password change, and current user."""

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.database import get_db
from backend.app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from backend.app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    SupportRequestCreate,
    TokenResponse,
    UserProfileResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])

_ROLE_TABLE_MAP = {
    "student": ("students", "reg_no"),
    "professor": ("teachers", "emp_id"),
    "admin": ("admins", "username"),
}


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: sqlite3.Connection = Depends(get_db)) -> TokenResponse:
    """Authenticate a student, professor, or admin and return a signed JWT."""
    roles_to_check = [payload.role] if payload.role else ["student", "professor", "admin"]

    matched_role = None
    matched_row = None
    matched_id_col = None

    for candidate_role in roles_to_check:
        table, id_col = _ROLE_TABLE_MAP[candidate_role]
        row = db.execute(
            f"SELECT * FROM {table} WHERE {id_col} = ? OR email = ?",
            (payload.identifier, payload.identifier),
        ).fetchone()
        if row is not None and verify_password(payload.password, row["password_hash"]):
            matched_role = candidate_role
            matched_row = row
            matched_id_col = id_col
            break

    if matched_row is None or matched_role is None or matched_id_col is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials.",
        )

    must_change = bool(matched_row["must_change_password"]) if matched_role == "student" else False
    token = create_access_token(
        subject=str(matched_row["id"]),
        role=matched_role,
        extra_claims={"identifier": matched_row[matched_id_col], "name": matched_row["name"]},
    )
    return TokenResponse(
        access_token=token,
        role=matched_role,
        name=matched_row["name"],
        must_change_password=must_change,
    )


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: ChangePasswordRequest,
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Update password for the authenticated user and clear must_change_password."""
    role = current_user["role"]
    table, _ = _ROLE_TABLE_MAP[role]
    user_id = int(current_user["sub"])

    row = db.execute(f"SELECT password_hash FROM {table} WHERE id = ?", (user_id,)).fetchone()
    if row is None or not verify_password(payload.current_password, row["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    new_hash = hash_password(payload.new_password)
    if role == "student":
        db.execute(
            "UPDATE students SET password_hash = ?, must_change_password = 0 WHERE id = ?",
            (new_hash, user_id),
        )
    else:
        db.execute(f"UPDATE {table} SET password_hash = ? WHERE id = ?", (new_hash, user_id))

    return {"message": "Password updated successfully."}


@router.get("/me", response_model=UserProfileResponse)
def get_me(
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> UserProfileResponse:
    """Return the authenticated user's profile."""
    role = current_user["role"]
    table, id_col = _ROLE_TABLE_MAP[role]
    user_id = int(current_user["sub"])

    row = db.execute(f"SELECT * FROM {table} WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    return UserProfileResponse(
        id=row["id"],
        identifier=row[id_col],
        name=row["name"],
        email=row["email"],
        role=role,
        must_change_password=bool(row["must_change_password"]) if role == "student" else False,
    )


@router.post("/support-request", status_code=status.HTTP_201_CREATED)
def submit_support_request(
    payload: SupportRequestCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Submit a login ID or password recovery request to the campus administrator."""
    db.execute(
        """
        INSERT INTO support_requests (identifier_or_email, request_type, message, status)
        VALUES (?, ?, ?, 'pending')
        """,
        (payload.identifier_or_email.strip(), payload.request_type, payload.message.strip()),
    )
    return {
        "message": "Your request has been sent to the campus administrator."
    }

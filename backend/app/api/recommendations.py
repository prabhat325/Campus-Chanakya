"""Recommendations & interactions router (F6)."""

import json
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, Query, status

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.recommendations import (
    InteractionCreate,
    RecommendationsResponse,
    RecommendedItem,
)
from ml.recommendation.recommender import recommend_items

router = APIRouter(prefix="/api", tags=["recommendations"])


@router.post("/interactions", status_code=status.HTTP_201_CREATED)
def log_interaction(
    payload: InteractionCreate,
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Log a user interaction (view, click, join, bookmark) for personalization."""
    db.execute(
        """
        INSERT INTO interactions (user_role, user_id, item_type, item_id, action)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            current_user["role"],
            int(current_user["sub"]),
            payload.item_type,
            payload.item_id,
            payload.action,
        ),
    )
    return {"message": "Interaction logged."}


@router.get("/student/recommendations", response_model=RecommendationsResponse)
def get_student_recommendations(
    top_k: int = Query(default=5, ge=1, le=20),
    current_user: dict[str, Any] = Depends(require_role("student")),
    db: sqlite3.Connection = Depends(get_db),
) -> RecommendationsResponse:
    """Return personalized clubs, events, courses, and internships for the student."""
    student_id = int(current_user["sub"])
    stu = db.execute(
        "SELECT interests FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    interests = json.loads(stu["interests"]) if stu and stu["interests"] else []

    inter_rows = db.execute(
        """
        SELECT item_type, item_id, action
        FROM interactions
        WHERE user_role = 'student' AND user_id = ?
        ORDER BY id DESC
        LIMIT 50
        """,
        (student_id,),
    ).fetchall()
    interactions = [dict(r) for r in inter_rows]

    result = recommend_items(interests=interests, interactions=interactions, top_k=top_k)
    return RecommendationsResponse(
        strategy=result["strategy"],
        items=[RecommendedItem(**item) for item in result["items"]],
    )

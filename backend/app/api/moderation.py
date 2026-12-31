"""Admin moderation review queue router (F5)."""

from datetime import datetime, timezone
import json
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.database import get_db
from backend.app.core.security import require_role
from backend.app.schemas.moderation import (
    ModerationDecisionRequest,
    ModerationReviewItem,
)

router = APIRouter(prefix="/api/admin/moderation", tags=["moderation"])


@router.get("", response_model=list[ModerationReviewItem])
def list_moderation_queue(
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> list[ModerationReviewItem]:
    """List flagged/held posts in the admin moderation review queue."""
    rows = db.execute(
        """
        SELECT
            m.id,
            m.post_id,
            p.title AS post_title,
            p.content AS post_content,
            p.category AS post_category,
            m.labels_json,
            m.confidence,
            m.model_name,
            m.model_version,
            m.admin_decision,
            m.created_at
        FROM moderation_reviews m
        JOIN posts p ON m.post_id = p.id
        ORDER BY CASE WHEN m.admin_decision = 'pending' THEN 0 ELSE 1 END, m.id DESC
        """
    ).fetchall()

    return [
        ModerationReviewItem(
            id=r["id"],
            post_id=r["post_id"],
            post_title=r["post_title"],
            post_content=r["post_content"],
            post_category=r["post_category"],
            labels=json.loads(r["labels_json"] or "[]"),
            confidence=r["confidence"],
            model_name=r["model_name"],
            model_version=r["model_version"],
            admin_decision=r["admin_decision"],
            created_at=r["created_at"],
        )
        for r in rows
    ]


@router.put("/{review_id}", response_model=ModerationReviewItem)
def resolve_moderation_review(
    review_id: int,
    payload: ModerationDecisionRequest,
    admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> ModerationReviewItem:
    """Approve or reject a held/flagged post in the moderation queue."""
    review = db.execute(
        "SELECT * FROM moderation_reviews WHERE id = ?", (review_id,)
    ).fetchone()
    if review is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Moderation review item not found.",
        )

    admin_id = int(admin["sub"])
    now_iso = datetime.now(timezone.utc).isoformat()
    db.execute(
        """
        UPDATE moderation_reviews
        SET admin_decision = ?, reviewed_by = ?, reviewed_at = ?
        WHERE id = ?
        """,
        (payload.decision, admin_id, now_iso, review_id),
    )
    db.execute(
        "UPDATE posts SET moderation_status = ? WHERE id = ?",
        (payload.decision, review["post_id"]),
    )

    row = db.execute(
        """
        SELECT
            m.id, m.post_id, p.title AS post_title, p.content AS post_content,
            p.category AS post_category, m.labels_json, m.confidence,
            m.model_name, m.model_version, m.admin_decision, m.created_at
        FROM moderation_reviews m
        JOIN posts p ON m.post_id = p.id
        WHERE m.id = ?
        """,
        (review_id,),
    ).fetchone()
    return ModerationReviewItem(
        id=row["id"],
        post_id=row["post_id"],
        post_title=row["post_title"],
        post_content=row["post_content"],
        post_category=row["post_category"],
        labels=json.loads(row["labels_json"] or "[]"),
        confidence=row["confidence"],
        model_name=row["model_name"],
        model_version=row["model_version"],
        admin_decision=row["admin_decision"],
        created_at=row["created_at"],
    )

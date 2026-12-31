"""Clean Feed router: anonymous student discussions, voting, and admin removal."""

import json
import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.feed import FeedPostCreate, FeedPostResponse, FeedVoteRequest
from backend.app.services.moderation_service import moderate_post_text

router = APIRouter(prefix="/api/feed", tags=["feed"])


@router.get("", response_model=list[FeedPostResponse])
def list_feed_posts(
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> list[FeedPostResponse]:
    """List approved feed posts (admins can see all statuses)."""
    if current_user["role"] == "admin":
        rows = db.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM posts WHERE moderation_status = 'approved' ORDER BY id DESC"
        ).fetchall()
    return [FeedPostResponse(**dict(r)) for r in rows]


@router.post("", response_model=FeedPostResponse, status_code=status.HTTP_201_CREATED)
def create_feed_post(
    payload: FeedPostCreate,
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> FeedPostResponse:
    """Create an anonymous community post."""
    author_student_id = int(current_user["sub"]) if current_user["role"] == "student" else None
    alias = "Anonymous Scholar" if current_user["role"] == "student" else "Faculty Member"

    mod = moderate_post_text(payload.title, payload.content)
    mod_status = mod["status"]

    cursor = db.execute(
        """
        INSERT INTO posts (title, content, category, author_alias, author_student_id, moderation_status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (payload.title, payload.content, payload.category, alias, author_student_id, mod_status),
    )
    post_id = cursor.lastrowid
    if mod_status in ("held", "rejected"):
        db.execute(
            """
            INSERT INTO moderation_reviews (post_id, labels_json, confidence, model_name, model_version, admin_decision)
            VALUES (?, ?, ?, ?, ?, 'pending')
            """,
            (
                post_id,
                json.dumps(mod["labels"]),
                mod["confidence"],
                mod["model_name"],
                mod["model_version"],
            ),
        )
    row = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    return FeedPostResponse(**dict(row))


@router.post("/{post_id}/vote", response_model=FeedPostResponse)
def vote_feed_post(
    post_id: int,
    payload: FeedVoteRequest,
    current_user: dict[str, Any] = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
) -> FeedPostResponse:
    """Upvote or downvote a feed post (one vote per user, updatable)."""
    post = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")

    voter_id = f"{current_user['role']}:{current_user['sub']}"
    db.execute(
        """
        INSERT INTO post_votes (post_id, voter_id, vote)
        VALUES (?, ?, ?)
        ON CONFLICT(post_id, voter_id) DO UPDATE SET vote = excluded.vote
        """,
        (post_id, voter_id, payload.vote),
    )

    counts = db.execute(
        """
        SELECT
            SUM(CASE WHEN vote = 1 THEN 1 ELSE 0 END) AS up_count,
            SUM(CASE WHEN vote = -1 THEN 1 ELSE 0 END) AS down_count
        FROM post_votes
        WHERE post_id = ?
        """,
        (post_id,),
    ).fetchone()

    upvotes = int(counts["up_count"] or 0)
    downvotes = int(counts["down_count"] or 0)
    db.execute(
        "UPDATE posts SET upvotes = ?, downvotes = ? WHERE id = ?",
        (upvotes, downvotes, post_id),
    )
    updated = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    return FeedPostResponse(**dict(updated))


@router.delete("/{post_id}", status_code=status.HTTP_200_OK)
def delete_feed_post(
    post_id: int,
    _admin: dict[str, Any] = Depends(require_role("admin")),
    db: sqlite3.Connection = Depends(get_db),
) -> dict[str, str]:
    """Delete a feed post (admin only)."""
    cursor = db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found.")
    return {"message": "Post deleted."}

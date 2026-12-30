"""Announcements router: list, publish, and delete official campus notices."""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.core.config import get_settings
from backend.app.core.database import _resolve_sqlite_path
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.announcements import AnnouncementCreate, AnnouncementResponse

router = APIRouter(prefix="/api/announcements", tags=["announcements"])

_DEFAULT_NOTICES = [
    {
        "id": 1,
        "title": "Mid-Semester Examination Schedule Released",
        "summary": "Spring semester mid-term examinations begin next month. Check department notice boards for room allocations.",
        "category": "Examination",
        "urgency": "high",
        "deadline": None,
        "posted_by": "Examination Cell",
        "created_at": "2026-12-28T09:00:00Z",
    },
    {
        "id": 2,
        "title": "Pre-Placement Talk: Cloud Architecture Team",
        "summary": "Final-year and pre-final-year students interested in cloud engineering roles are invited to Auditorium A.",
        "category": "Placement",
        "urgency": "normal",
        "deadline": "2027-01-10",
        "posted_by": "Training & Placement Office",
        "created_at": "2026-12-29T11:30:00Z",
    },
]


def _notices_file() -> Path:
    db_path = _resolve_sqlite_path(get_settings().database_url)
    return db_path.parent / "announcements.json"


def _load_notices() -> list[dict[str, Any]]:
    path = _notices_file()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(_DEFAULT_NOTICES, indent=2), encoding="utf-8")
        return list(_DEFAULT_NOTICES)
    return json.loads(path.read_text(encoding="utf-8"))


def _save_notices(notices: list[dict[str, Any]]) -> None:
    path = _notices_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(notices, indent=2), encoding="utf-8")


@router.get("", response_model=list[AnnouncementResponse])
def list_announcements(
    category: str | None = Query(default=None),
    _user: dict[str, Any] = Depends(get_current_user),
) -> list[AnnouncementResponse]:
    """List announcements, optionally filtered by category."""
    notices = _load_notices()
    if category:
        notices = [n for n in notices if n.get("category", "").lower() == category.lower()]
    notices.sort(key=lambda n: n.get("id", 0), reverse=True)
    return [AnnouncementResponse(**n) for n in notices]


@router.post("", response_model=AnnouncementResponse, status_code=status.HTTP_201_CREATED)
def create_announcement(
    payload: AnnouncementCreate,
    current_user: dict[str, Any] = Depends(require_role("admin", "professor")),
) -> AnnouncementResponse:
    """Publish a new announcement (admin or professor only)."""
    notices = _load_notices()
    next_id = max((int(n["id"]) for n in notices), default=0) + 1
    new_item = {
        "id": next_id,
        "title": payload.title,
        "summary": payload.summary,
        "category": payload.category,
        "urgency": payload.urgency,
        "deadline": payload.deadline,
        "posted_by": current_user.get("name", current_user["role"].title()),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    notices.append(new_item)
    _save_notices(notices)
    return AnnouncementResponse(**new_item)


@router.delete("/{notice_id}", status_code=status.HTTP_200_OK)
def delete_announcement(
    notice_id: int,
    _admin: dict[str, Any] = Depends(require_role("admin")),
) -> dict[str, str]:
    """Delete an announcement by ID (admin only)."""
    notices = _load_notices()
    remaining = [n for n in notices if int(n["id"]) != notice_id]
    if len(remaining) == len(notices):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Announcement not found.")
    _save_notices(remaining)
    return {"message": "Announcement deleted."}

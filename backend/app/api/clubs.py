"""Clubs & Committees router: directory, detail, and admin management."""

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.core.config import get_settings
from backend.app.core.database import _resolve_sqlite_path
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.clubs import ClubCreate, ClubResponse

router = APIRouter(prefix="/api/clubs", tags=["clubs"])

_DEFAULT_CLUBS = [
    {
        "id": 1,
        "name": "Code Crafters Guild",
        "category": "Technical",
        "tagline": "Competitive programming, AI/ML, and open-source engineering",
        "description": "Weekly coding sessions, hackathons, and machine learning study groups for builders across all branches.",
        "tags": ["AI/ML", "Coding Club", "Hackathons", "Python"],
        "lead_name": "Aarav Mishra",
        "meeting_schedule": "Saturdays, 4:00 PM • CS Seminar Hall",
    },
    {
        "id": 2,
        "name": "Chanakya Robotics Society",
        "category": "Technical",
        "tagline": "Autonomous bots, embedded systems, and drone design",
        "description": "Hands-on hardware prototyping, ROS workshops, and national robotics competitions.",
        "tags": ["Robotics", "IoT", "Embedded", "Hardware"],
        "lead_name": "Diya Nair",
        "meeting_schedule": "Wednesdays, 5:30 PM • Innovation Lab",
    },
    {
        "id": 3,
        "name": "Rhetoric & Debate Society",
        "category": "Literary",
        "tagline": "Parliamentary debate, MUN, and public speaking",
        "description": "Sharpen critical thinking, policy analysis, and stage confidence through weekly debates.",
        "tags": ["Debate", "MUN", "Public Speaking"],
        "lead_name": "Kabir Sen",
        "meeting_schedule": "Fridays, 5:00 PM • Auditorium B",
    },
    {
        "id": 4,
        "name": "Natraj Cultural Collective",
        "category": "Cultural",
        "tagline": "Music, theatre, and annual campus fest productions",
        "description": "Bringing together performers, vocalists, and dramatists for campus showcases.",
        "tags": ["Music", "Drama", "Fest"],
        "lead_name": "Meera Iyer",
        "meeting_schedule": "Thursdays, 6:00 PM • SAC Hall",
    },
]


def _clubs_file() -> Path:
    db_path = _resolve_sqlite_path(get_settings().database_url)
    return db_path.parent / "clubs.json"


def _load_clubs() -> list[dict[str, Any]]:
    path = _clubs_file()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(_DEFAULT_CLUBS, indent=2), encoding="utf-8")
        return list(_DEFAULT_CLUBS)
    return json.loads(path.read_text(encoding="utf-8"))


def _save_clubs(clubs: list[dict[str, Any]]) -> None:
    path = _clubs_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(clubs, indent=2), encoding="utf-8")


@router.get("", response_model=list[ClubResponse])
def list_clubs(
    category: str | None = Query(default=None),
    _user: dict[str, Any] = Depends(get_current_user),
) -> list[ClubResponse]:
    """List campus clubs, optionally filtered by category."""
    clubs = _load_clubs()
    if category:
        clubs = [c for c in clubs if c.get("category", "").lower() == category.lower()]
    return [ClubResponse(**c) for c in clubs]


@router.get("/{club_id}", response_model=ClubResponse)
def get_club(
    club_id: int,
    _user: dict[str, Any] = Depends(get_current_user),
) -> ClubResponse:
    """Return details for a single club."""
    for club in _load_clubs():
        if int(club["id"]) == club_id:
            return ClubResponse(**club)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Club not found.")


@router.post("", response_model=ClubResponse, status_code=status.HTTP_201_CREATED)
def create_club(
    payload: ClubCreate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
) -> ClubResponse:
    """Create a new club (admin only)."""
    clubs = _load_clubs()
    next_id = max((int(c["id"]) for c in clubs), default=0) + 1
    new_club = {"id": next_id, **payload.model_dump()}
    clubs.append(new_club)
    _save_clubs(clubs)
    return ClubResponse(**new_club)

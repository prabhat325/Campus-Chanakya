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
        "description": "Weekly coding sessions, Hack36 prep, and machine learning study groups for builders across all branches.",
        "tags": ["AI/ML", "Coding Club", "Hackathons", "Python"],
        "lead_name": "Aarav Mishra",
        "meeting_schedule": "Saturdays, 4:00 PM • CS Seminar Hall",
    },
    {
        "id": 2,
        "name": "Chanakya Robotics Society",
        "category": "Technical",
        "tagline": "Autonomous bots, embedded systems, and drone design",
        "description": "Hands-on hardware prototyping, ROS2 workshops, and national robotics competitions.",
        "tags": ["Robotics", "IoT", "Embedded", "Hardware"],
        "lead_name": "Diya Nair",
        "meeting_schedule": "Wednesdays, 5:30 PM • Innovation Lab",
    },
    {
        "id": 3,
        "name": "SAE & Motorsport Committee",
        "category": "Technical",
        "tagline": "Formula student, BAJA ATV, and automotive engineering",
        "description": "Design, fabricate, and race electric and combustion formula vehicles with ME and EE teams.",
        "tags": ["Automotive", "CAD", "Mechanical", "EV"],
        "lead_name": "Rohan Kulkarni",
        "meeting_schedule": "Saturdays, 10:00 AM • ME Workshop",
    },
    {
        "id": 4,
        "name": "IEEE & Electronics Forum",
        "category": "Technical",
        "tagline": "VLSI, signal processing, and power electronics",
        "description": "Paper reading circles, FPGA bootcamps, and circuit design challenges.",
        "tags": ["VLSI", "ECE", "EE", "Circuits"],
        "lead_name": "Ishaan Verma",
        "meeting_schedule": "Tuesdays, 5:30 PM • ECE Seminar Room",
    },
    {
        "id": 5,
        "name": "Sigma Mathematics & Quant Society",
        "category": "Technical",
        "tagline": "Quantitative finance, cryptography, and competitive math",
        "description": "Problem-solving sessions for Mathematics & Computing students covering probability, algebra, and quant puzzles.",
        "tags": ["Mathematics", "Quant", "Cryptography", "MNC"],
        "lead_name": "Siddharth Joshi",
        "meeting_schedule": "Fridays, 4:30 PM • MNC Lecture Hall",
    },
    {
        "id": 6,
        "name": "Civil Infrastructure & Sustainability Cell",
        "category": "Technical",
        "tagline": "Smart cities, structural modeling, and green design",
        "description": "AutoCAD/STAAD workshops, bridge-building contests, and campus sustainability audits.",
        "tags": ["Civil", "Structural", "Sustainability", "CAD"],
        "lead_name": "Tanvi Deshmukh",
        "meeting_schedule": "Thursdays, 5:00 PM • Civil Drawing Hall",
    },
    {
        "id": 7,
        "name": "Rhetoric & Debate Society",
        "category": "Literary",
        "tagline": "Parliamentary debate, MUN, and public speaking",
        "description": "Sharpen critical thinking, policy analysis, and stage confidence through weekly debates.",
        "tags": ["Debate", "MUN", "Public Speaking"],
        "lead_name": "Kabir Sen",
        "meeting_schedule": "Fridays, 5:00 PM • Auditorium B",
    },
    {
        "id": 8,
        "name": "Editorial & Campus Chronicle Committee",
        "category": "Literary",
        "tagline": "Campus journalism, magazine, and creative writing",
        "description": "Publishes the semester campus magazine, interviews alumni, and covers major fests.",
        "tags": ["Writing", "Journalism", "Design"],
        "lead_name": "Neha Chatterjee",
        "meeting_schedule": "Wednesdays, 6:00 PM • Media Room",
    },
    {
        "id": 9,
        "name": "Natraj Cultural Collective",
        "category": "Cultural",
        "tagline": "Music, theatre, and annual campus fest productions",
        "description": "Bringing together performers, vocalists, and dramatists for Culrav showcases.",
        "tags": ["Music", "Drama", "Fest"],
        "lead_name": "Ananya Rao",
        "meeting_schedule": "Thursdays, 6:00 PM • SAC Hall",
    },
    {
        "id": 10,
        "name": "Footprints Dance & Choreography Club",
        "category": "Cultural",
        "tagline": "Contemporary, classical, and street dance",
        "description": "Regular choreography jams and inter-college cultural competition squads.",
        "tags": ["Dance", "Cultural", "Fest"],
        "lead_name": "Riya Kapoor",
        "meeting_schedule": "Tuesdays & Fridays, 6:30 PM • SAC Studio",
    },
    {
        "id": 11,
        "name": "Shutterbugs Photography & Film Society",
        "category": "Cultural",
        "tagline": "Campus photography, short films, and visual storytelling",
        "description": "Photo walks, editing workshops, and official fest aftermovies.",
        "tags": ["Photography", "Filmmaking", "Editing"],
        "lead_name": "Vikramaditya Roy",
        "meeting_schedule": "Sundays, 4:00 PM • SAC Terrace",
    },
    {
        "id": 12,
        "name": "Athletics & Track Guild",
        "category": "Sports",
        "tagline": "Track, field, and inter-NIT fitness conditioning",
        "description": "Morning conditioning drills, relay training, and annual athletics meet.",
        "tags": ["Sports", "Athletics", "Fitness"],
        "lead_name": "Arjun Chauhan",
        "meeting_schedule": "Mon–Fri, 6:00 AM • Gymkhana Ground",
    },
    {
        "id": 13,
        "name": "Chanakya Chess & Mind Sports Club",
        "category": "Sports",
        "tagline": "FIDE-style tournaments and rapid blitz leagues",
        "description": "Weekly Swiss-system chess rounds and inter-hostel championships.",
        "tags": ["Chess", "Sports", "Strategy"],
        "lead_name": "Pranav Menon",
        "meeting_schedule": "Saturdays, 5:00 PM • SAC Indoor Hall",
    },
    {
        "id": 14,
        "name": "NSS & Social Welfare Committee",
        "category": "Literary",
        "tagline": "Community teaching, blood donation drives, and green campus",
        "description": "Organizes evening teaching for local school kids and campus outreach programs.",
        "tags": ["Social Impact", "Teaching", "Outreach"],
        "lead_name": "Sneha Tiwari",
        "meeting_schedule": "Sundays, 10:00 AM • Community Center",
    },
    {
        "id": 15,
        "name": "Computer Club (CC) — MNNIT",
        "category": "Technical",
        "tagline": "Promoting a culture of competitive programming and software development",
        "description": "MNNIT's flagship coding community hosting classes on DSA, Web/App Dev, Open Source, and Hack36.",
        "tags": ["DSA", "CP", "Open Source", "Hack36"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Saturdays, 5:00 PM • CS Seminar Hall",
    },
    {
        "id": 16,
        "name": "Aero Club",
        "category": "Technical",
        "tagline": "Pushing the boundaries of flight through drones and RC aircraft",
        "description": "Aeromodelling, autonomous quadcopters, flight controllers, and national aero-design challenges.",
        "tags": ["Drones", "Aerospace", "RC", "Robotics"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Sundays, 4:00 PM • Gymkhana Ground",
    },
    {
        "id": 17,
        "name": "Media House MNNIT (MHM)",
        "category": "Literary",
        "tagline": "The digital storytelling and broadcasting wing of MNNIT",
        "description": "Covers campus news, podcasts, video journalism, and official festival media.",
        "tags": ["Media", "Journalism", "Broadcasting"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Wednesdays, 5:30 PM • Media Studio",
    },
    {
        "id": 18,
        "name": "Nishaad — Classical Music Ensemble",
        "category": "Cultural",
        "tagline": "The classical music and acoustic ensemble of MNNIT",
        "description": "Indian classical vocals, instrumental jams, and acoustic nights.",
        "tags": ["Music", "Classical", "Acoustic"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Fridays, 6:00 PM • SAC Music Room",
    },
    {
        "id": 19,
        "name": "Garba Committee",
        "category": "Cultural",
        "tagline": "Preserving tradition through Navratri and folk dance",
        "description": "Organizes annual Navratri Garba nights and traditional folk choreography.",
        "tags": ["Cultural", "Folk Dance", "Fest"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Thursdays, 6:30 PM • SAC Hall",
    },
    {
        "id": 20,
        "name": "Western Committee",
        "category": "Cultural",
        "tagline": "Modern dance and western music performance group",
        "description": "Hip-hop, contemporary, and western vocal/band performances for Culrav.",
        "tags": ["Dance", "Western Music", "Culrav"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Tuesdays, 6:30 PM • SAC Hall",
    },
    {
        "id": 21,
        "name": "Basketball Club",
        "category": "Sports",
        "tagline": "The official court-side team of MNNIT",
        "description": "Daily evening court drills, inter-year leagues, and inter-NIT basketball tournaments.",
        "tags": ["Basketball", "Sports", "Athletics"],
        "lead_name": "Student Coordinator",
        "meeting_schedule": "Mon–Sat, 5:30 PM • Basketball Court",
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

"""Announcements router: list, publish, and delete official campus notices."""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status

from backend.app.core.config import get_settings
from backend.app.core.database import _resolve_sqlite_path
from backend.app.core.security import get_current_user, require_role
from backend.app.schemas.announcements import (
    AnnouncementCreate,
    AnnouncementResponse,
    AnnouncementUpdate,
    DuplicateNoticeMatch,
    NoticeAnalyzeRequest,
    NoticeAnalyzeResponse,
)
from backend.app.services.notice_intelligence import (
    classify_notice,
    detect_urgency,
    extract_deadline,
    find_duplicate_notices,
)
from backend.app.services.ocr_service import extract_text_from_upload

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
    {
        "id": 3,
        "title": "Avishkar Annual Tech Fest & Hack36 Registration",
        "summary": "36-hour national hackathon, robotics arena, and coding contests open for all departments (CSE, ECE, EE, ME, CE, MNC).",
        "category": "Events",
        "urgency": "high",
        "deadline": "2027-01-20",
        "posted_by": "Technical Council",
        "created_at": "2026-12-29T14:00:00Z",
    },
    {
        "id": 4,
        "title": "Culrav Cultural Fest Auditions & Band Night",
        "summary": "Natraj Collective and Footprints invite registrations for drama, vocals, and choreography showcases at SAC Hall.",
        "category": "Events",
        "urgency": "normal",
        "deadline": "2027-01-25",
        "posted_by": "Cultural Committee",
        "created_at": "2026-12-29T16:00:00Z",
    },
    {
        "id": 5,
        "title": "Summer Research & Industrial Internship Portal Open",
        "summary": "Pre-final-year students can apply for paid summer internships and request NOCs through the Training & Placement portal.",
        "category": "Internship",
        "urgency": "high",
        "deadline": "2027-01-28",
        "posted_by": "Training & Placement Office",
        "created_at": "2026-12-30T09:00:00Z",
    },
    {
        "id": 6,
        "title": "Merit-Cum-Means & Alumni Scholarship Renewal",
        "summary": "Eligible students across all branches must submit income and grade verification forms at the Student Welfare Section.",
        "category": "Scholarship",
        "urgency": "high",
        "deadline": "2027-01-31",
        "posted_by": "Dean Student Welfare",
        "created_at": "2026-12-30T10:30:00Z",
    },
    {
        "id": 7,
        "title": "Open Elective Add/Drop Window Closing Soon",
        "summary": "Last date to finalize Semester 4 open elective choices and laboratory batch allocations.",
        "category": "Academic Deadlines",
        "urgency": "urgent",
        "deadline": "2027-01-08",
        "posted_by": "Dean Academics",
        "created_at": "2026-12-30T12:00:00Z",
    },
    {
        "id": 8,
        "title": "Annual Inter-Department Sports & Athletics Meet",
        "summary": "Fixtures for track, cricket, football, badminton, and chess announced at Gymkhana Ground.",
        "category": "Events",
        "urgency": "normal",
        "deadline": "2027-02-05",
        "posted_by": "Sports Council",
        "created_at": "2026-12-30T15:00:00Z",
    },
    {
        "id": 9,
        "title": "Central Library Extended Hours During Exams",
        "summary": "Central Library reading halls will remain open until 1:00 AM on weekdays with biometric student ID access.",
        "category": "Administration",
        "urgency": "normal",
        "deadline": None,
        "posted_by": "Chief Librarian",
        "created_at": "2026-12-31T08:00:00Z",
    },
    {
        "id": 10,
        "title": "ROS2 & Autonomous Drone Hands-On Workshop",
        "summary": "Two-day robotics bootcamp hosted by Chanakya Robotics Society in the Innovation Lab.",
        "category": "Events",
        "urgency": "normal",
        "deadline": "2027-01-16",
        "posted_by": "Chanakya Robotics Society",
        "created_at": "2026-12-31T09:00:00Z",
    },
    {
        "id": 11,
        "title": "B.Tech II Semester CES Allotment Result",
        "summary": "Branch and section allotment list published by Academic Section for B.Tech II Semester students.",
        "category": "Academic Deadlines",
        "urgency": "high",
        "deadline": None,
        "posted_by": "Dean Academics",
        "created_at": "2026-12-31T10:00:00Z",
    },
    {
        "id": 12,
        "title": "Notice for Examination Hard Copy Submission",
        "summary": "Students applying for answer script inspection must submit hard-copy verification forms to the Examination Cell.",
        "category": "Examination",
        "urgency": "high",
        "deadline": "2027-01-14",
        "posted_by": "Examination Cell",
        "created_at": "2026-12-31T11:00:00Z",
    },
    {
        "id": 13,
        "title": "Disciplinary & Code of Conduct Circular",
        "summary": "Updated academic integrity and campus disciplinary guidelines issued by the Proctorial Board.",
        "category": "Administration",
        "urgency": "normal",
        "deadline": None,
        "posted_by": "Proctor Office",
        "created_at": "2026-12-31T12:00:00Z",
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


@router.post("/analyze", response_model=NoticeAnalyzeResponse)
def analyze_notice(
    payload: NoticeAnalyzeRequest,
    _user: dict[str, Any] = Depends(require_role("admin", "professor")),
) -> NoticeAnalyzeResponse:
    """Classify a notice draft, extract deadline/urgency, and check for duplicates."""
    category, confidence, model_name = classify_notice(payload.text)
    deadline = extract_deadline(payload.text)
    urgency = detect_urgency(payload.text, deadline=deadline)
    duplicates = find_duplicate_notices(payload.text, _load_notices())

    return NoticeAnalyzeResponse(
        category=category,  # type: ignore[arg-type]
        confidence=confidence,
        model_name=model_name,
        urgency=urgency,  # type: ignore[arg-type]
        deadline=deadline,
        duplicates=[DuplicateNoticeMatch(**d) for d in duplicates],
    )


@router.post("/upload")
async def upload_and_analyze_notice(
    file: UploadFile = File(...),
    _user: dict[str, Any] = Depends(require_role("admin", "professor")),
) -> dict[str, Any]:
    """Extract text from an uploaded notice file and run F3/F4 intelligence."""
    raw_bytes = await file.read()
    extracted_text, extractor = extract_text_from_upload(file.filename or "notice.txt", raw_bytes)
    text_for_analysis = extracted_text or (file.filename or "Campus Notice")

    category, confidence, model_name = classify_notice(text_for_analysis)
    deadline = extract_deadline(text_for_analysis)
    urgency = detect_urgency(text_for_analysis, deadline=deadline)
    duplicates = find_duplicate_notices(text_for_analysis, _load_notices())

    return {
        "filename": file.filename,
        "extractor": extractor,
        "extracted_text": extracted_text[:1500],
        "category": category,
        "confidence": confidence,
        "model_name": model_name,
        "urgency": urgency,
        "deadline": deadline,
        "duplicates": duplicates,
    }


@router.put("/{notice_id}", response_model=AnnouncementResponse)
def update_announcement(
    notice_id: int,
    payload: AnnouncementUpdate,
    _admin: dict[str, Any] = Depends(require_role("admin")),
) -> AnnouncementResponse:
    """Update or correct an announcement's category, urgency, deadline, or text (admin only)."""
    notices = _load_notices()
    for idx, notice in enumerate(notices):
        if int(notice["id"]) == notice_id:
            updates = payload.model_dump(exclude_unset=True)
            notices[idx] = {**notice, **updates}
            _save_notices(notices)
            return AnnouncementResponse(**notices[idx])
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Announcement not found.")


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

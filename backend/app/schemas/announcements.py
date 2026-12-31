"""Pydantic schemas for announcements and official notices."""

from typing import Literal
from pydantic import BaseModel, Field


NoticeCategory = Literal[
    "Examination",
    "Placement",
    "Internship",
    "Scholarship",
    "Events",
    "Academic Deadlines",
    "Administration",
]

NoticeUrgency = Literal["normal", "high", "urgent"]


class AnnouncementCreate(BaseModel):
    title: str = Field(..., min_length=3)
    summary: str = Field(..., min_length=5)
    category: NoticeCategory = "Administration"
    urgency: NoticeUrgency = "normal"
    deadline: str | None = None


class AnnouncementResponse(AnnouncementCreate):
    id: int
    posted_by: str
    created_at: str


class AnnouncementUpdate(BaseModel):
    title: str | None = None
    summary: str | None = None
    category: NoticeCategory | None = None
    urgency: NoticeUrgency | None = None
    deadline: str | None = None


class NoticeAnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=5)


class DuplicateNoticeMatch(BaseModel):
    id: int
    title: str
    similarity: float


class NoticeAnalyzeResponse(BaseModel):
    category: NoticeCategory
    confidence: float
    model_name: str
    urgency: NoticeUrgency
    deadline: str | None = None
    duplicates: list[DuplicateNoticeMatch] = []

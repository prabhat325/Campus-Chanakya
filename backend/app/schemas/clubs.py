"""Pydantic schemas for campus clubs and committees."""

from typing import Literal
from pydantic import BaseModel, Field


ClubCategory = Literal["Technical", "Cultural", "Sports", "Literary"]


class ClubCreate(BaseModel):
    name: str = Field(..., min_length=2)
    category: ClubCategory = "Technical"
    tagline: str = Field(..., min_length=4)
    description: str = Field(..., min_length=10)
    tags: list[str] = Field(default_factory=list)
    lead_name: str = Field(default="Student Coordinator")
    meeting_schedule: str = Field(default="Fridays, 5:00 PM")


class ClubResponse(ClubCreate):
    id: int

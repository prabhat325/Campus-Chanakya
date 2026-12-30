"""Pydantic schemas for timetable endpoints."""

from typing import Literal
from pydantic import BaseModel, Field


SlotType = Literal["lecture", "lab", "break"]


class TimetableSlotCreate(BaseModel):
    day_of_week: str = Field(..., min_length=3)
    start_time: str = Field(..., min_length=4)
    end_time: str = Field(..., min_length=4)
    subject_code: str = Field(..., min_length=2)
    subject_name: str = Field(..., min_length=2)
    slot_type: SlotType = "lecture"
    room: str = Field(..., min_length=1)
    branch: str = Field(..., min_length=2)
    semester: int = Field(..., ge=1, le=10)
    batch: str = "A"
    teacher_id: int | None = None


class TimetableSlotResponse(TimetableSlotCreate):
    id: int
    teacher_name: str | None = None

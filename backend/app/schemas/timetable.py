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


class RoomCreate(BaseModel):
    room_code: str = Field(..., min_length=2)
    capacity: int = Field(default=60, ge=10, le=500)
    room_type: Literal["lecture", "lab"] = "lecture"


class RoomResponse(RoomCreate):
    id: int


class AvailabilityCreate(BaseModel):
    teacher_id: int
    day_of_week: str = Field(..., min_length=3)
    start_time: str = Field(..., min_length=4)
    end_time: str = Field(..., min_length=4)
    is_available: bool = True


class AvailabilityResponse(AvailabilityCreate):
    id: int


class CourseRequirement(BaseModel):
    subject_code: str = Field(..., min_length=2)
    subject_name: str = Field(..., min_length=2)
    slot_type: SlotType = "lecture"
    branch: str = Field(..., min_length=2)
    semester: int = Field(..., ge=1, le=10)
    batch: str = "A"
    teacher_id: int | None = None


class TimetableGenerateRequest(BaseModel):
    courses: list[CourseRequirement] = Field(..., min_length=1)
    generations: int = Field(default=80, ge=10, le=300)


class TimetableGenerateResponse(BaseModel):
    draft: list[TimetableSlotCreate]
    clashes: int
    generations_run: int


class TimetableApproveRequest(BaseModel):
    slots: list[TimetableSlotCreate] = Field(..., min_length=1)
    replace_existing: bool = False

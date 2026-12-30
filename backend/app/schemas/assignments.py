"""Pydantic schemas for assignment endpoints."""

from typing import Literal
from pydantic import BaseModel, Field


HelperMode = Literal["explain", "plan"]


class AssignmentCreate(BaseModel):
    title: str = Field(..., min_length=2)
    description: str = Field(..., min_length=4)
    subject_code: str = Field(..., min_length=2)
    branch: str = Field(..., min_length=2)
    semester: int = Field(..., ge=1, le=10)
    due_date: str = Field(..., min_length=8, description="YYYY-MM-DD")


class AssignmentResponse(AssignmentCreate):
    id: int
    teacher_id: int
    teacher_name: str | None = None
    created_at: str


class AssignmentHelpRequest(BaseModel):
    query: str = Field(..., min_length=2)
    mode: HelperMode = "plan"


class AssignmentHelpResponse(BaseModel):
    assignment_id: int
    mode: HelperMode
    source: str
    response: str

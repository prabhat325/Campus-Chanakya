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
    my_submitted: bool = False
    my_is_late: bool = False


class SubmissionCreate(BaseModel):
    submission_note: str = Field(..., min_length=2, max_length=2000)


class SubmissionResponse(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    reg_no: str | None = None
    student_name: str | None = None
    submitted_at: str
    is_late: bool
    file_path: str | None = None


class AssignmentHelpRequest(BaseModel):
    query: str = Field(..., min_length=2)
    mode: HelperMode = "plan"


class AssignmentHelpResponse(BaseModel):
    assignment_id: int
    mode: HelperMode
    source: str
    response: str

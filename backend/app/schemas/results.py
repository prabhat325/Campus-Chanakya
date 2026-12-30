"""Pydantic schemas for examination results and SGPA/CGPA summaries."""

from pydantic import BaseModel, Field


class ResultItemInput(BaseModel):
    student_id: int
    internal_marks: float = Field(..., ge=0, le=40)
    external_marks: float = Field(..., ge=0, le=60)
    credits: int = Field(default=4, ge=1, le=6)


class ResultSubmissionRequest(BaseModel):
    semester: int = Field(..., ge=1, le=10)
    subject_code: str = Field(..., min_length=2)
    subject_name: str = Field(..., min_length=2)
    items: list[ResultItemInput] = Field(..., min_length=1)


class ResultRowResponse(BaseModel):
    id: int
    student_id: int
    reg_no: str | None = None
    student_name: str | None = None
    semester: int
    subject_code: str
    subject_name: str
    internal_marks: float
    external_marks: float
    total_marks: float
    grade: str
    grade_points: float
    credits: int


class SemesterSummary(BaseModel):
    semester: int
    sgpa: float
    total_credits: int
    subjects: list[ResultRowResponse]


class StudentResultsResponse(BaseModel):
    cgpa: float
    total_credits: int
    semesters: list[SemesterSummary]

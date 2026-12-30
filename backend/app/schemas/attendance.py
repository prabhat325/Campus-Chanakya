"""Pydantic schemas for attendance endpoints."""

from typing import Literal
from pydantic import BaseModel, Field


AttendanceStatus = Literal["present", "absent"]


class SubjectAttendanceSummary(BaseModel):
    subject_code: str
    subject_name: str
    present: int
    absent: int
    total: int
    percentage: float
    safe_bunks: int
    classes_needed: int
    status: str


class StudentAttendanceResponse(BaseModel):
    target_pct: float
    overall: SubjectAttendanceSummary
    subjects: list[SubjectAttendanceSummary]


class AttendanceMarkItem(BaseModel):
    student_id: int
    status: AttendanceStatus


class AttendanceMarkRequest(BaseModel):
    timetable_id: int
    date: str = Field(..., min_length=8, description="YYYY-MM-DD")
    records: list[AttendanceMarkItem] = Field(..., min_length=1)


class ProfessorReportRow(BaseModel):
    student_id: int
    reg_no: str
    student_name: str
    subject_code: str
    subject_name: str
    present: int
    total: int
    percentage: float

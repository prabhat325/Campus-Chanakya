"""Pydantic schemas for admin student and professor management."""

from pydantic import BaseModel, Field


class AdminStudentCreate(BaseModel):
    reg_no: str = Field(..., min_length=3)
    name: str = Field(..., min_length=2)
    email: str = Field(..., min_length=5)
    password: str = Field(default="Student!2026", min_length=8)
    branch: str = Field(..., min_length=2)
    semester: int = Field(..., ge=1, le=10)
    batch: str = Field(default="A")


class AdminStudentResponse(BaseModel):
    id: int
    reg_no: str
    name: str
    email: str
    must_change_password: bool
    branch: str
    semester: int
    batch: str
    created_at: str


class AdminProfessorCreate(BaseModel):
    emp_id: str = Field(..., min_length=3)
    name: str = Field(..., min_length=2)
    email: str = Field(..., min_length=5)
    password: str = Field(default="Professor!2026", min_length=8)
    department: str = Field(..., min_length=2)


class AdminProfessorResponse(BaseModel):
    id: int
    emp_id: str
    name: str
    email: str
    department: str
    created_at: str


class SupportRequestResponse(BaseModel):
    id: int
    identifier_or_email: str
    request_type: str
    message: str
    status: str
    created_at: str
    resolved_at: str | None = None


class SupportResolveRequest(BaseModel):
    reset_password: bool = True

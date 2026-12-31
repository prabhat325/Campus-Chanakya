"""Pydantic schemas for F1 (SGPA Prediction) and F2 (Academic Risk) endpoints."""

from pydantic import BaseModel, Field


class PredictionFactor(BaseModel):
    feature: str
    label: str
    value: float
    impact: float
    direction: str


class StudentPredictionResponse(BaseModel):
    status: str  # "ok" | "insufficient_data"
    predicted_sgpa: float | None = None
    message: str
    model_name: str
    model_version: str
    is_advisory: bool = True
    factors: list[PredictionFactor] = []


class WhatIfSimulationRequest(BaseModel):
    attendance_pct: float = Field(..., ge=0.0, le=100.0)
    internal_marks_avg: float = Field(..., ge=0.0, le=40.0)
    assignment_on_time_rate: float = Field(default=0.85, ge=0.0, le=1.0)


class StudentRiskItem(BaseModel):
    student_id: int
    reg_no: str
    student_name: str
    branch: str
    semester: int
    attendance_pct: float
    internal_marks_avg: float
    risk_level: str  # "Low" | "Medium" | "High"
    reasons: list[str]
    model_name: str
    model_version: str
    is_advisory: bool = True


class ProfessorRiskResponse(BaseModel):
    students: list[StudentRiskItem]
    model_name: str
    model_version: str

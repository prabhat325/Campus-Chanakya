"""Prediction API router for F1 (Student SGPA) and F2 (Professor Risk)."""

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from backend.app.core.database import get_db
from backend.app.core.security import require_role
from backend.app.schemas.predictions import (
    ProfessorRiskResponse,
    StudentPredictionResponse,
    WhatIfSimulationRequest,
)
from backend.app.services.prediction_service import (
    predict_class_risk,
    predict_student_sgpa,
    simulate_student_sgpa,
)

router = APIRouter(prefix="/api", tags=["predictions"])


@router.get("/student/prediction", response_model=StudentPredictionResponse)
def get_student_prediction(
    current_user: dict[str, Any] = Depends(require_role("student")),
    db: sqlite3.Connection = Depends(get_db),
) -> StudentPredictionResponse:
    """Return advisory SGPA prediction and top SHAP factors for the logged-in student."""
    student_id = int(current_user["sub"])
    result = predict_student_sgpa(db, student_id)
    return StudentPredictionResponse(**result)


@router.post("/student/prediction/simulate", response_model=StudentPredictionResponse)
def simulate_prediction(
    payload: WhatIfSimulationRequest,
    current_user: dict[str, Any] = Depends(require_role("student")),
    db: sqlite3.Connection = Depends(get_db),
) -> StudentPredictionResponse:
    """Simulate SGPA under hypothetical attendance, internal marks, and on-time rates."""
    student_id = int(current_user["sub"])
    result = simulate_student_sgpa(
        db=db,
        student_id=student_id,
        attendance_pct=payload.attendance_pct,
        internal_marks_avg=payload.internal_marks_avg,
        assignment_on_time_rate=payload.assignment_on_time_rate,
    )
    return StudentPredictionResponse(**result)


@router.get("/professor/risk", response_model=ProfessorRiskResponse)
def get_professor_risk(
    current_user: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> ProfessorRiskResponse:
    """Return advisory Low/Medium/High risk levels for students in the professor's classes."""
    prof_id = int(current_user["sub"])
    result = predict_class_risk(db, prof_id)
    return ProfessorRiskResponse(**result)

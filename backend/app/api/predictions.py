"""Prediction API router for F1 (Student SGPA) and F2 (Professor Risk)."""

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends

from backend.app.core.database import get_db
from backend.app.core.security import require_role
from backend.app.schemas.predictions import ProfessorRiskResponse, StudentPredictionResponse
from backend.app.services.prediction_service import predict_class_risk, predict_student_sgpa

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


@router.get("/professor/risk", response_model=ProfessorRiskResponse)
def get_professor_risk(
    current_user: dict[str, Any] = Depends(require_role("professor")),
    db: sqlite3.Connection = Depends(get_db),
) -> ProfessorRiskResponse:
    """Return advisory Low/Medium/High risk levels for students in the professor's classes."""
    prof_id = int(current_user["sub"])
    result = predict_class_risk(db, prof_id)
    return ProfessorRiskResponse(**result)

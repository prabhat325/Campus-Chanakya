"""Inference & feature-extraction service for F1 (SGPA) and F2 (Academic Risk)."""

import json
from pathlib import Path
import pickle
import sqlite3
from typing import Any

import pandas as pd

from ml.evaluation.explain import explain_prediction
from ml.feature_pipeline import FEATURE_COLUMNS, build_features

ROOT_DIR = Path(__file__).resolve().parents[3]
SGPA_MODEL_PATH = ROOT_DIR / "ml" / "academic_prediction" / "artifacts" / "sgpa_model.pkl"
RISK_MODEL_PATH = ROOT_DIR / "ml" / "academic_risk" / "artifacts" / "risk_model.pkl"


def _load_bundle(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        with path.open("rb") as f:
            return pickle.load(f)
    except Exception:
        return None


def _extract_student_features(db: sqlite3.Connection, student_id: int) -> dict[str, Any] | None:
    """Build non-sensitive academic features from SQLite tables; return None if insufficient."""
    results_rows = db.execute(
        """
        SELECT semester, internal_marks, grade_points, credits
        FROM results
        WHERE student_id = ?
        ORDER BY semester ASC
        """,
        (student_id,),
    ).fetchall()

    att_row = db.execute(
        """
        SELECT
            SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) AS present_cnt,
            COUNT(id) AS total_cnt
        FROM attendance_logs
        WHERE student_id = ?
        """,
        (student_id,),
    ).fetchone()

    total_att = int(att_row["total_cnt"] or 0) if att_row else 0
    present_att = int(att_row["present_cnt"] or 0) if att_row else 0

    if not results_rows and total_att == 0:
        return None

    # Compute semester-wise SGPA/CGPA from results
    if results_rows:
        sem_map: dict[int, list[tuple[float, int]]] = {}
        internals: list[float] = []
        for r in results_rows:
            sem_map.setdefault(int(r["semester"]), []).append(
                (float(r["grade_points"]), int(r["credits"]))
            )
            internals.append(float(r["internal_marks"]))

        sem_sgpas = []
        for sem in sorted(sem_map.keys()):
            cred_sum = sum(c for _, c in sem_map[sem])
            gp_sum = sum(gp * c for gp, c in sem_map[sem])
            sem_sgpas.append(gp_sum / cred_sum if cred_sum > 0 else 7.0)

        prev_sgpa = round(sem_sgpas[-1], 2)
        prev_cgpa = round(sum(sem_sgpas) / len(sem_sgpas), 2)
        internal_avg = round(sum(internals) / len(internals), 2)
    else:
        prev_sgpa = 7.2
        prev_cgpa = 7.2
        internal_avg = 24.0

    attendance_pct = round((present_att / total_att) * 100.0, 2) if total_att > 0 else 75.0

    sub_row = db.execute(
        """
        SELECT
            COUNT(id) AS total_subs,
            SUM(CASE WHEN is_late = 1 THEN 1 ELSE 0 END) AS late_subs
        FROM submissions
        WHERE student_id = ?
        """,
        (student_id,),
    ).fetchone()
    total_subs = int(sub_row["total_subs"] or 0) if sub_row else 0
    late_subs = int(sub_row["late_subs"] or 0) if sub_row else 0
    on_time_rate = round((total_subs - late_subs) / total_subs, 3) if total_subs > 0 else 0.8

    return {
        "prev_sgpa": prev_sgpa,
        "prev_cgpa": prev_cgpa,
        "attendance_pct": attendance_pct,
        "attendance_trend": 0.0,
        "internal_marks_avg": internal_avg,
        "assignment_on_time_rate": on_time_rate,
        "late_submissions_count": late_subs,
    }


def _log_prediction(
    db: sqlite3.Connection,
    student_id: int,
    prediction_type: str,
    predicted_value: str,
    factors: list[dict[str, Any]],
    model_name: str,
    model_version: str,
) -> None:
    db.execute(
        """
        INSERT INTO predictions
            (student_id, prediction_type, predicted_value, factors_json, model_name, model_version)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (student_id, prediction_type, predicted_value, json.dumps(factors), model_name, model_version),
    )


def predict_student_sgpa(db: sqlite3.Connection, student_id: int) -> dict[str, Any]:
    """Predict next-semester SGPA for a student with SHAP/perturbation factors & fallback."""
    raw = _extract_student_features(db, student_id)
    if raw is None:
        return {
            "status": "insufficient_data",
            "predicted_sgpa": None,
            "message": "Not enough academic data yet (need attendance or prior results).",
            "model_name": "none",
            "model_version": "0.0.0",
            "is_advisory": True,
            "factors": [],
        }

    df = build_features(pd.DataFrame([raw]))
    bundle = _load_bundle(SGPA_MODEL_PATH)

    if bundle is not None:
        model = bundle["model"]
        model_name = bundle["model_name"]
        model_version = bundle["model_version"]
        cols = bundle["feature_columns"]
        pred_val = round(float(max(0.0, min(10.0, model.predict(df[cols])[0]))), 2)
        factors = explain_prediction(model, df, cols, top_k=3)
    else:
        # Deterministic fallback if model artifact is missing (blends prior GPA + internal marks)
        model_name = "rule_fallback"
        model_version = "1.0.2"
        internals_gpa = (raw["internal_marks_avg"] / 40.0) * 10.0
        pred_val = round(
            max(
                3.0,
                min(
                    10.0,
                    0.35 * raw["prev_sgpa"]
                    + 0.20 * raw["prev_cgpa"]
                    + 0.45 * internals_gpa
                    + 0.02 * (raw["attendance_pct"] - 75.0)
                    + 0.5 * (raw["assignment_on_time_rate"] - 0.75),
                ),
            ),
            2,
        )
        factors = [
            {
                "feature": "prev_sgpa",
                "label": "Previous Semester SGPA",
                "value": raw["prev_sgpa"],
                "impact": round(0.65 * (raw["prev_sgpa"] - 7.0), 3),
                "direction": "positive" if raw["prev_sgpa"] >= 7.0 else "negative",
            },
            {
                "feature": "attendance_pct",
                "label": "Attendance Percentage",
                "value": raw["attendance_pct"],
                "impact": round(0.02 * (raw["attendance_pct"] - 75.0), 3),
                "direction": "positive" if raw["attendance_pct"] >= 75 else "negative",
            },
            {
                "feature": "internal_marks_avg",
                "label": "Internal Marks Average",
                "value": raw["internal_marks_avg"],
                "impact": round(0.05 * (raw["internal_marks_avg"] - 24.0), 3),
                "direction": "positive" if raw["internal_marks_avg"] >= 24 else "negative",
            },
        ]

    _log_prediction(db, student_id, "sgpa", str(pred_val), factors, model_name, model_version)
    return {
        "status": "ok",
        "predicted_sgpa": pred_val,
        "message": "Advisory prediction based on recent academic performance.",
        "model_name": model_name,
        "model_version": model_version,
        "is_advisory": True,
        "factors": factors,
    }


def simulate_student_sgpa(
    db: sqlite3.Connection,
    student_id: int,
    attendance_pct: float,
    internal_marks_avg: float,
    assignment_on_time_rate: float,
) -> dict[str, Any]:
    """Run a non-persisted What-If SGPA simulation using custom attendance & internal inputs."""
    base = _extract_student_features(db, student_id) or {
        "prev_sgpa": 7.2,
        "prev_cgpa": 7.2,
        "attendance_pct": attendance_pct,
        "attendance_trend": 0.0,
        "internal_marks_avg": internal_marks_avg,
        "assignment_on_time_rate": assignment_on_time_rate,
        "late_submissions_count": 0,
    }
    sim_raw = {
        **base,
        "attendance_pct": round(attendance_pct, 2),
        "internal_marks_avg": round(internal_marks_avg, 2),
        "assignment_on_time_rate": round(assignment_on_time_rate, 3),
        "late_submissions_count": int(round((1.0 - assignment_on_time_rate) * 8)),
    }

    df = build_features(pd.DataFrame([sim_raw]))
    bundle = _load_bundle(SGPA_MODEL_PATH)

    if bundle is not None:
        model = bundle["model"]
        model_name = bundle["model_name"]
        model_version = bundle["model_version"]
        cols = bundle["feature_columns"]
        pred_val = round(float(max(0.0, min(10.0, model.predict(df[cols])[0]))), 2)
        factors = explain_prediction(model, df, cols, top_k=3)
    else:
        model_name = "rule_fallback"
        model_version = "1.0.2"
        internals_gpa = (sim_raw["internal_marks_avg"] / 40.0) * 10.0
        pred_val = round(
            max(
                3.0,
                min(
                    10.0,
                    0.35 * sim_raw["prev_sgpa"]
                    + 0.20 * sim_raw["prev_cgpa"]
                    + 0.45 * internals_gpa
                    + 0.02 * (sim_raw["attendance_pct"] - 75.0)
                    + 0.5 * (sim_raw["assignment_on_time_rate"] - 0.75),
                ),
            ),
            2,
        )
        factors = [
            {
                "feature": "attendance_pct",
                "label": "Attendance Percentage",
                "value": sim_raw["attendance_pct"],
                "impact": round(0.02 * (sim_raw["attendance_pct"] - 75.0), 3),
                "direction": "positive" if sim_raw["attendance_pct"] >= 75 else "negative",
            }
        ]

    return {
        "status": "ok",
        "predicted_sgpa": pred_val,
        "message": "What-If simulation (not saved to history).",
        "model_name": model_name,
        "model_version": model_version,
        "is_advisory": True,
        "factors": factors,
    }


def predict_class_risk(db: sqlite3.Connection, prof_id: int) -> dict[str, Any]:
    """Predict Low/Medium/High risk strictly for students in the professor's classes."""
    students = db.execute(
        """
        SELECT DISTINCT s.id, s.reg_no, s.name, s.branch, s.semester
        FROM timetable t
        JOIN students s ON s.branch = t.branch AND s.semester = t.semester AND s.batch = t.batch
        WHERE t.teacher_id = ?
        ORDER BY s.reg_no ASC
        """,
        (prof_id,),
    ).fetchall()

    bundle = _load_bundle(RISK_MODEL_PATH)
    model_name = bundle["model_name"] if bundle else "rule_fallback"
    model_version = bundle["model_version"] if bundle else "1.0.0"

    items: list[dict[str, Any]] = []
    for stu in students:
        stu_id = int(stu["id"])
        raw = _extract_student_features(db, stu_id)
        if raw is None:
            raw = {
                "prev_sgpa": 7.0,
                "prev_cgpa": 7.0,
                "attendance_pct": 75.0,
                "attendance_trend": 0.0,
                "internal_marks_avg": 24.0,
                "assignment_on_time_rate": 0.8,
                "late_submissions_count": 0,
            }

        reasons: list[str] = []
        if raw["attendance_pct"] < 75.0:
            reasons.append(f"Low attendance ({raw['attendance_pct']:.1f}%)")
        if raw["internal_marks_avg"] < 20.0:
            reasons.append(f"Low internal marks ({raw['internal_marks_avg']:.1f}/40)")
        if raw["prev_sgpa"] < 6.5:
            reasons.append(f"Prior SGPA below 6.5 ({raw['prev_sgpa']})")

        if bundle is not None:
            df = build_features(pd.DataFrame([raw]))
            pred_idx = int(bundle["model"].predict(df[bundle["feature_columns"]])[0])
            risk_level = bundle["id_to_label"].get(pred_idx, "Medium")
        else:
            if raw["attendance_pct"] < 65.0 or raw["internal_marks_avg"] < 18.0 or raw["prev_sgpa"] < 6.2:
                risk_level = "High"
            elif raw["attendance_pct"] < 75.0 or raw["prev_sgpa"] < 7.2:
                risk_level = "Medium"
            else:
                risk_level = "Low"

        if not reasons:
            reasons.append("Consistent attendance and academic metrics")

        _log_prediction(
            db,
            stu_id,
            "risk",
            risk_level,
            [{"reason": r} for r in reasons],
            model_name,
            model_version,
        )
        items.append(
            {
                "student_id": stu_id,
                "reg_no": stu["reg_no"],
                "student_name": stu["name"],
                "branch": stu["branch"],
                "semester": stu["semester"],
                "attendance_pct": raw["attendance_pct"],
                "internal_marks_avg": raw["internal_marks_avg"],
                "risk_level": risk_level,
                "reasons": reasons,
                "model_name": model_name,
                "model_version": model_version,
                "is_advisory": True,
            }
        )

    return {
        "students": items,
        "model_name": model_name,
        "model_version": model_version,
    }

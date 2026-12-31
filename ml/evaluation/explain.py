"""Prediction explainability helper (SHAP TreeExplainer with perturbation fallback)."""

from typing import Any

import numpy as np
import pandas as pd

_FEATURE_LABELS = {
    "prev_sgpa": "Previous Semester SGPA",
    "prev_cgpa": "Cumulative GPA (CGPA)",
    "sgpa_delta": "Recent SGPA Trend",
    "attendance_pct": "Attendance Percentage",
    "attendance_trend": "Attendance Trend",
    "internal_marks_avg": "Internal Marks Average",
    "assignment_on_time_rate": "On-Time Assignment Rate",
    "late_submissions_count": "Late Submissions Count",
    "engagement_score": "Overall Engagement Score",
}

_REFERENCE_BASELINE = {
    "prev_sgpa": 7.0,
    "prev_cgpa": 7.0,
    "sgpa_delta": 0.0,
    "attendance_pct": 75.0,
    "attendance_trend": 0.0,
    "internal_marks_avg": 24.0,
    "assignment_on_time_rate": 0.7,
    "late_submissions_count": 2.0,
    "engagement_score": 0.725,
}


def explain_prediction(
    model: Any,
    row_df: pd.DataFrame,
    feature_columns: list[str],
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """Return top-k contributing factors using SHAP when available, else perturbation."""
    impacts: list[float] | None = None

    try:
        import shap  # type: ignore

        explainer = shap.TreeExplainer(model)
        shap_vals = explainer.shap_values(row_df[feature_columns])
        if isinstance(shap_vals, list):
            impacts = [float(v) for v in shap_vals[-1][0]]
        else:
            arr = np.asarray(shap_vals)
            impacts = [float(v) for v in (arr[0, :, -1] if arr.ndim == 3 else arr[0])]
    except Exception:
        impacts = None

    if impacts is None:
        base_pred = float(model.predict(row_df[feature_columns])[0])
        impacts = []
        for col in feature_columns:
            perturbed = row_df[feature_columns].copy()
            perturbed[col] = _REFERENCE_BASELINE.get(col, 0.0)
            alt_pred = float(model.predict(perturbed)[0])
            impacts.append(round(base_pred - alt_pred, 4))

    factors = []
    for col, imp in zip(feature_columns, impacts):
        factors.append(
            {
                "feature": col,
                "label": _FEATURE_LABELS.get(col, col),
                "value": round(float(row_df[col].iloc[0]), 3),
                "impact": round(float(imp), 4),
                "direction": "positive" if imp >= 0 else "negative",
            }
        )

    factors.sort(key=lambda item: abs(item["impact"]), reverse=True)
    return factors[:top_k]

"""Synthetic academic data generator for Campus Chanakya ML pipelines.

All generated records are explicitly labelled synthetic (`is_synthetic=True`)
and exclude PII as well as sensitive attributes (e.g. sex, hostel).
"""

from pathlib import Path
import numpy as np
import pandas as pd


def generate_synthetic_academic_data(
    n_students: int = 300,
    semesters: int = 4,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate correlated multi-semester academic records for F1 (SGPA) and F2 (Risk)."""
    rng = np.random.default_rng(seed)
    rows: list[dict[str, float | int | str | bool]] = []

    for stu_idx in range(1, n_students + 1):
        base_ability = float(np.clip(rng.normal(7.4, 1.15), 4.2, 9.6))
        prev_sgpa = float(np.clip(base_ability + rng.normal(0.0, 0.35), 4.0, 9.8))
        sgpa_history = [prev_sgpa]

        for sem in range(2, semesters + 2):
            attendance_pct = float(
                np.clip(62.0 + (base_ability - 4.0) * 5.2 + rng.normal(0.0, 7.5), 38.0, 99.0)
            )
            prev_att = float(
                np.clip(attendance_pct + rng.normal(0.0, 5.0), 38.0, 99.0)
            )
            attendance_trend = round(attendance_pct - prev_att, 2)

            on_time_rate = float(
                np.clip(0.45 + (attendance_pct - 40.0) / 110.0 + rng.normal(0.0, 0.1), 0.1, 1.0)
            )
            total_assignments = 8
            late_submissions = int(round((1.0 - on_time_rate) * total_assignments))

            internal_marks_avg = float(
                np.clip(
                    12.0 + base_ability * 2.1 + (attendance_pct - 70.0) * 0.14 + rng.normal(0.0, 2.2),
                    8.0,
                    39.5,
                )
            )

            prev_cgpa = float(round(np.mean(sgpa_history), 2))
            # Realistic target SGPA driven by prior performance, attendance, internals, and submissions
            target_sgpa = (
                0.42 * prev_sgpa
                + 0.18 * prev_cgpa
                + 0.025 * (attendance_pct - 75.0)
                + 0.12 * (internal_marks_avg - 24.0)
                + 0.85 * (on_time_rate - 0.7)
                + rng.normal(0.0, 0.28)
            )
            target_sgpa = float(round(np.clip(target_sgpa, 3.2, 9.95), 2))

            if target_sgpa < 6.0 or attendance_pct < 62.0 or internal_marks_avg < 18.0:
                risk_level = "High"
            elif target_sgpa < 7.2 or attendance_pct < 75.0:
                risk_level = "Medium"
            else:
                risk_level = "Low"

            rows.append(
                {
                    "student_id": stu_idx,
                    "semester": sem,
                    "prev_sgpa": round(prev_sgpa, 2),
                    "prev_cgpa": prev_cgpa,
                    "attendance_pct": round(attendance_pct, 2),
                    "attendance_trend": attendance_trend,
                    "internal_marks_avg": round(internal_marks_avg, 2),
                    "assignment_on_time_rate": round(on_time_rate, 3),
                    "late_submissions_count": late_submissions,
                    "target_sgpa": target_sgpa,
                    "risk_level": risk_level,
                    "is_synthetic": True,
                }
            )

            sgpa_history.append(target_sgpa)
            prev_sgpa = target_sgpa

    return pd.DataFrame(rows)


def save_synthetic_dataset(output_path: Path, n_students: int = 300, semesters: int = 4) -> Path:
    """Generate and save the synthetic academic dataset to CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = generate_synthetic_academic_data(n_students=n_students, semesters=semesters)
    df.to_csv(output_path, index=False)
    return output_path

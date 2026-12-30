"""Deterministic attendance and bunk/recovery calculation service.

All attendance numbers are computed in Python code (never by an LLM).
"""

import math


def compute_attendance_advice(
    present: int,
    total: int,
    target_pct: float = 75.0,
) -> dict[str, float | int | str]:
    """Compute attendance percentage, safe bunk count, and recovery classes needed."""
    if total <= 0:
        return {
            "present": 0,
            "absent": 0,
            "total": 0,
            "percentage": 0.0,
            "safe_bunks": 0,
            "classes_needed": 0,
            "status": "No classes recorded yet",
        }

    absent = max(0, total - present)
    percentage = round((present / total) * 100.0, 2)
    target_ratio = target_pct / 100.0

    if percentage >= target_pct and target_ratio > 0:
        # max b such that present / (total + b) >= target_ratio
        safe_bunks = max(0, math.floor((present / target_ratio) - total))
        classes_needed = 0
        status = (
            f"Safe: you can miss {safe_bunks} more class(es) and stay ≥ {target_pct:.0f}%."
            if safe_bunks > 0
            else f"On track at {percentage:.1f}%; attend the next class to build buffer."
        )
    else:
        # min c such that (present + c) / (total + c) >= target_ratio
        if target_ratio >= 1.0:
            classes_needed = 0
        else:
            classes_needed = max(
                0,
                math.ceil(((target_ratio * total) - present) / (1.0 - target_ratio)),
            )
        safe_bunks = 0
        status = (
            f"Below {target_pct:.0f}%: attend the next {classes_needed} class(es) consecutively to recover."
        )

    return {
        "present": present,
        "absent": absent,
        "total": total,
        "percentage": percentage,
        "safe_bunks": safe_bunks,
        "classes_needed": classes_needed,
        "status": status,
    }

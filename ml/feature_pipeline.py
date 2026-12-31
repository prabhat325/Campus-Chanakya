"""Feature engineering pipeline and time-aware train/test split for academic ML."""

import pandas as pd


FORBIDDEN_ATTRIBUTES = frozenset({"sex", "gender", "hostel", "name", "email", "reg_no"})

FEATURE_COLUMNS = [
    "prev_sgpa",
    "prev_cgpa",
    "sgpa_delta",
    "attendance_pct",
    "attendance_trend",
    "internal_marks_avg",
    "assignment_on_time_rate",
    "late_submissions_count",
    "engagement_score",
]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Validate guardrails and compute derived academic features."""
    present_forbidden = FORBIDDEN_ATTRIBUTES.intersection(set(df.columns))
    if present_forbidden:
        raise ValueError(
            f"Forbidden PII/sensitive columns present in feature input: {sorted(present_forbidden)}"
        )

    out = df.copy()
    out["sgpa_delta"] = (out["prev_sgpa"] - out["prev_cgpa"]).round(3)
    out["engagement_score"] = (
        0.5 * (out["attendance_pct"] / 100.0) + 0.5 * out["assignment_on_time_rate"]
    ).round(4)
    return out


def time_aware_split(
    df: pd.DataFrame,
    time_col: str = "semester",
    test_min_time: int | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split dataset chronologically so future semesters are never leaked into training."""
    if time_col not in df.columns:
        raise ValueError(f"Missing time column '{time_col}' for chronological split.")

    cutoff = int(df[time_col].max()) if test_min_time is None else int(test_min_time)
    train_df = df[df[time_col] < cutoff].reset_index(drop=True)
    test_df = df[df[time_col] >= cutoff].reset_index(drop=True)

    if train_df.empty or test_df.empty:
        raise ValueError("Time-aware split produced an empty train or test partition.")
    return train_df, test_df

"""Tests for synthetic data generation, feature guardrails, and time-aware splitting."""

import pytest

from ml.feature_pipeline import FEATURE_COLUMNS, build_features, time_aware_split
from ml.synthetic_data import generate_synthetic_academic_data


def test_synthetic_data_labelled_and_well_formed() -> None:
    df = generate_synthetic_academic_data(n_students=40, semesters=4, seed=7)
    assert len(df) == 160
    assert df["is_synthetic"].all()
    assert set(df["risk_level"].unique()).issubset({"Low", "Medium", "High"})


def test_feature_pipeline_blocks_sensitive_attributes() -> None:
    df = generate_synthetic_academic_data(n_students=10, semesters=3, seed=1)
    featured = build_features(df)
    for col in FEATURE_COLUMNS:
        assert col in featured.columns

    leaky = df.copy()
    leaky["hostel"] = "Patel Bhawan"
    with pytest.raises(ValueError, match="Forbidden"):
        build_features(leaky)


def test_time_aware_split_prevents_future_leakage() -> None:
    df = build_features(generate_synthetic_academic_data(n_students=25, semesters=4, seed=9))
    train_df, test_df = time_aware_split(df, time_col="semester")
    assert train_df["semester"].max() < test_df["semester"].min()
    assert len(train_df) + len(test_df) == len(df)

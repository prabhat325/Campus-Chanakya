"""Tests for F1 SGPA regression, F2 Risk classification, and explainability."""

from pathlib import Path
import pickle

from ml.academic_prediction.train import train_sgpa_models
from ml.academic_risk.train import train_risk_models
from ml.evaluation.explain import explain_prediction
from ml.feature_pipeline import FEATURE_COLUMNS, build_features
from ml.synthetic_data import generate_synthetic_academic_data


def test_f1_sgpa_meets_mae_and_beats_baseline(tmp_path: Path) -> None:
    report = train_sgpa_models(
        n_students=120, semesters=4, seed=42, artifact_dir=tmp_path
    )
    best = report["best_model"]
    best_mae = report["metrics"][best]["mae"]
    baseline_mae = report["metrics"]["prev_sgpa_baseline"]["mae"]

    assert best_mae <= 0.5
    assert best_mae < baseline_mae

    with (tmp_path / "sgpa_model.pkl").open("rb") as f:
        bundle = pickle.load(f)

    sample = build_features(generate_synthetic_academic_data(n_students=2, semesters=2)).iloc[[0]]
    factors = explain_prediction(bundle["model"], sample, FEATURE_COLUMNS, top_k=3)
    assert len(factors) == 3
    assert all("label" in item and "impact" in item for item in factors)


def test_f2_risk_meets_high_risk_recall(tmp_path: Path) -> None:
    report = train_risk_models(
        n_students=120, semesters=4, seed=42, artifact_dir=tmp_path
    )
    best = report["best_model"]
    high_recall = report["metrics"][best]["high_risk_recall"]
    assert high_recall >= 0.80

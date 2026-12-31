"""F2: Student Academic Risk classification training & evaluation pipeline."""

import json
from pathlib import Path
import pickle
from typing import Any

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ml.feature_pipeline import FEATURE_COLUMNS, build_features, time_aware_split
from ml.synthetic_data import generate_synthetic_academic_data

MODEL_VERSION = "1.0.0"
RISK_LABELS = ["Low", "Medium", "High"]
LABEL_TO_ID = {label: idx for idx, label in enumerate(RISK_LABELS)}
ID_TO_LABEL = {idx: label for idx, label in enumerate(RISK_LABELS)}


def train_risk_models(
    n_students: int = 350,
    semesters: int = 4,
    seed: int = 42,
    artifact_dir: Path | None = None,
) -> dict[str, Any]:
    """Train Logistic Regression, RandomForest, and GradientBoosting risk classifiers."""
    raw_df = generate_synthetic_academic_data(
        n_students=n_students, semesters=semesters, seed=seed
    )
    df = build_features(raw_df)
    train_df, test_df = time_aware_split(df, time_col="semester")

    x_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["risk_level"].map(LABEL_TO_ID).to_numpy()
    x_test = test_df[FEATURE_COLUMNS]
    y_test = test_df["risk_level"].map(LABEL_TO_ID).to_numpy()
    high_idx = LABEL_TO_ID["High"]

    candidates: dict[str, Any] = {
        "logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed),
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=180, max_depth=8, class_weight="balanced", random_state=seed
        ),
        "gradient_boosting": GradientBoostingClassifier(
            n_estimators=150, max_depth=4, learning_rate=0.06, random_state=seed
        ),
    }

    try:
        from xgboost import XGBClassifier  # type: ignore

        candidates["xgboost"] = XGBClassifier(
            n_estimators=150,
            max_depth=4,
            learning_rate=0.06,
            random_state=seed,
            verbosity=0,
        )
    except Exception:
        pass

    metrics: dict[str, dict[str, float]] = {}
    trained_models: dict[str, Any] = {}

    for name, model in candidates.items():
        model.fit(x_train, y_train)
        preds = model.predict(x_test)
        per_class_recall = recall_score(
            y_test, preds, average=None, labels=[0, 1, 2], zero_division=0
        )
        high_recall = float(per_class_recall[high_idx])
        macro_f1 = float(f1_score(y_test, preds, average="macro", zero_division=0))
        metrics[name] = {
            "high_risk_recall": round(high_recall, 4),
            "macro_f1": round(macro_f1, 4),
        }
        trained_models[name] = model

    best_name = max(
        trained_models.keys(),
        key=lambda m: (metrics[m]["high_risk_recall"], metrics[m]["macro_f1"]),
    )
    best_model = trained_models[best_name]
    best_preds = best_model.predict(x_test)

    report = {
        "task": "academic_risk_classification",
        "model_version": MODEL_VERSION,
        "best_model": best_name,
        "classes": RISK_LABELS,
        "feature_columns": FEATURE_COLUMNS,
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "metrics": metrics,
        "best_classification_report": classification_report(
            y_test,
            best_preds,
            labels=[0, 1, 2],
            target_names=RISK_LABELS,
            output_dict=True,
            zero_division=0,
        ),
        "is_synthetic": True,
    }

    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        model_path = artifact_dir / "risk_model.pkl"
        with model_path.open("wb") as f:
            pickle.dump(
                {
                    "model": best_model,
                    "id_to_label": ID_TO_LABEL,
                    "model_name": best_name,
                    "model_version": MODEL_VERSION,
                    "feature_columns": FEATURE_COLUMNS,
                },
                f,
            )
        (artifact_dir / "risk_report.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )

    return report


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "artifacts"
    result = train_risk_models(artifact_dir=out_dir)
    print(json.dumps(result, indent=2))

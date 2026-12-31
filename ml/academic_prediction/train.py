"""F1: Student Academic Performance (SGPA) training & evaluation pipeline."""

import json
from pathlib import Path
import pickle
from typing import Any

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from ml.feature_pipeline import FEATURE_COLUMNS, build_features, time_aware_split
from ml.synthetic_data import generate_synthetic_academic_data

MODEL_VERSION = "1.0.0"


def _evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))
    return {"mae": round(mae, 4), "rmse": round(rmse, 4), "r2": round(r2, 4)}


def train_sgpa_models(
    n_students: int = 350,
    semesters: int = 4,
    seed: int = 42,
    artifact_dir: Path | None = None,
) -> dict[str, Any]:
    """Train baseline, RandomForest, and GradientBoosting/XGBoost SGPA regressors."""
    raw_df = generate_synthetic_academic_data(
        n_students=n_students, semesters=semesters, seed=seed
    )
    df = build_features(raw_df)
    train_df, test_df = time_aware_split(df, time_col="semester")

    x_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["target_sgpa"].to_numpy()
    x_test = test_df[FEATURE_COLUMNS]
    y_test = test_df["target_sgpa"].to_numpy()

    # 1. Domain baseline: "previous SGPA"
    baseline_pred = test_df["prev_sgpa"].to_numpy()
    metrics: dict[str, dict[str, float]] = {
        "prev_sgpa_baseline": _evaluate_regression(y_test, baseline_pred)
    }

    candidates: dict[str, Any] = {
        "linear_regression": LinearRegression(),
        "random_forest": RandomForestRegressor(
            n_estimators=150, max_depth=8, random_state=seed
        ),
        "gradient_boosting": GradientBoostingRegressor(
            n_estimators=150, max_depth=4, learning_rate=0.06, random_state=seed
        ),
    }

    # Include XGBoost when its native DLL is permitted by the OS
    try:
        from xgboost import XGBRegressor  # type: ignore

        candidates["xgboost"] = XGBRegressor(
            n_estimators=150,
            max_depth=4,
            learning_rate=0.06,
            random_state=seed,
            verbosity=0,
        )
    except Exception:
        pass

    trained_models: dict[str, Any] = {}
    for name, model in candidates.items():
        model.fit(x_train, y_train)
        preds = np.clip(model.predict(x_test), 0.0, 10.0)
        metrics[name] = _evaluate_regression(y_test, preds)
        trained_models[name] = model

    best_name = min(trained_models.keys(), key=lambda m: metrics[m]["mae"])
    best_model = trained_models[best_name]

    report = {
        "task": "sgpa_prediction",
        "model_version": MODEL_VERSION,
        "best_model": best_name,
        "feature_columns": FEATURE_COLUMNS,
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "metrics": metrics,
        "is_synthetic": True,
    }

    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        model_path = artifact_dir / "sgpa_model.pkl"
        with model_path.open("wb") as f:
            pickle.dump(
                {
                    "model": best_model,
                    "model_name": best_name,
                    "model_version": MODEL_VERSION,
                    "feature_columns": FEATURE_COLUMNS,
                },
                f,
            )
        (artifact_dir / "sgpa_report.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )

    return report


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "artifacts"
    result = train_sgpa_models(artifact_dir=out_dir)
    print(json.dumps(result, indent=2))

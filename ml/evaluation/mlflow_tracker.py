"""MLflow experiment & model-version tracking helper with local JSON fallback."""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


def log_training_run(
    experiment_name: str,
    model_name: str,
    model_version: str,
    metrics: dict[str, float],
    params: dict[str, Any] | None = None,
    fallback_dir: Path | None = None,
) -> dict[str, Any]:
    """Log a training run to MLflow when available, else persist a JSON run record."""
    run_payload = {
        "experiment_name": experiment_name,
        "model_name": model_name,
        "model_version": model_version,
        "metrics": metrics,
        "params": params or {},
        "logged_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        import mlflow  # type: ignore

        mlflow.set_experiment(experiment_name)
        with mlflow.start_run(run_name=f"{model_name}-{model_version}"):
            if params:
                mlflow.log_params(params)
            mlflow.log_param("model_name", model_name)
            mlflow.log_param("model_version", model_version)
            mlflow.log_metrics(metrics)
        return {**run_payload, "backend": "mlflow"}
    except Exception:
        if fallback_dir is not None:
            fallback_dir.mkdir(parents=True, exist_ok=True)
            out_file = fallback_dir / f"{experiment_name}_{model_name}.json"
            out_file.write_text(json.dumps(run_payload, indent=2), encoding="utf-8")
        return {**run_payload, "backend": "json_fallback"}

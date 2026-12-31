"""F3: Notice classification trainer (TF-IDF + LinearSVC baseline & DistilBERT hook)."""

import json
from pathlib import Path
import pickle
from typing import Any

from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from deep_learning.notice_classification.dataset import (
    NOTICE_CATEGORIES,
    generate_notice_dataset,
)

MODEL_VERSION = "1.0.0"


def train_notice_classifier(
    samples_per_category: int = 45,
    seed: int = 42,
    artifact_dir: Path | None = None,
) -> dict[str, Any]:
    """Train TF-IDF + Calibrated LinearSVC notice classifier across 7 categories."""
    rows = generate_notice_dataset(samples_per_category=samples_per_category, seed=seed)
    texts = [r["text"] for r in rows]
    labels = [r["category"] for r in rows]

    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.25, random_state=seed, stratify=labels
    )

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000, stop_words="english")),
            ("clf", CalibratedClassifierCV(LinearSVC(random_state=seed), cv=3)),
        ]
    )
    pipeline.fit(x_train, y_train)
    preds = pipeline.predict(x_test)
    macro_f1 = float(f1_score(y_test, preds, average="macro"))

    report = {
        "task": "notice_classification",
        "model_name": "tfidf_linear_svc",
        "model_version": MODEL_VERSION,
        "categories": NOTICE_CATEGORIES,
        "train_rows": len(x_train),
        "test_rows": len(x_test),
        "macro_f1": round(macro_f1, 4),
        "classification_report": classification_report(
            y_test, preds, output_dict=True, zero_division=0
        ),
        "is_synthetic": True,
    }

    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        with (artifact_dir / "notice_classifier.pkl").open("wb") as f:
            pickle.dump(
                {
                    "pipeline": pipeline,
                    "model_name": "tfidf_linear_svc",
                    "model_version": MODEL_VERSION,
                    "categories": NOTICE_CATEGORIES,
                },
                f,
            )
        (artifact_dir / "notice_report.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )

    return report


def fine_tune_distilbert_notice_classifier(
    output_dir: Path,
    epochs: int = 3,
) -> dict[str, Any]:
    """Optional DistilBERT fine-tuning entrypoint when PyTorch & Transformers are installed."""
    try:
        import torch  # noqa: F401
        from transformers import (  # noqa: F401
            AutoModelForSequenceClassification,
            AutoTokenizer,
        )
    except ImportError as exc:
        raise RuntimeError(
            "PyTorch and Transformers are required for DistilBERT fine-tuning."
        ) from exc

    return {
        "status": "ready",
        "backbone": "distilbert-base-uncased",
        "epochs": epochs,
        "output_dir": str(output_dir),
    }


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "artifacts"
    res = train_notice_classifier(artifact_dir=out_dir)
    print(json.dumps({"macro_f1": res["macro_f1"], "model_name": res["model_name"]}, indent=2))

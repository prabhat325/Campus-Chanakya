"""F5: Community moderation multi-label trainer (TF-IDF + OvR LogisticRegression & DL hook)."""

import json
from pathlib import Path
import pickle
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline

from deep_learning.community_moderation.dataset import (
    MODERATION_LABELS,
    generate_moderation_dataset,
)

MODEL_VERSION = "1.0.0"


def train_moderation_model(
    copies: int = 20,
    seed: int = 42,
    artifact_dir: Path | None = None,
) -> dict[str, Any]:
    """Train a 5-label moderation classifier optimizing threatening content recall."""
    rows = generate_moderation_dataset(copies=copies, seed=seed)
    texts = [r["text"] for r in rows]
    y = np.array([[r[lbl] for lbl in MODERATION_LABELS] for r in rows])

    x_train, x_test, y_train, y_test = train_test_split(
        texts, y, test_size=0.25, random_state=seed
    )

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=6000)),
            (
                "clf",
                OneVsRestClassifier(
                    LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed)
                ),
            ),
        ]
    )
    pipeline.fit(x_train, y_train)
    preds = pipeline.predict(x_test)

    per_label_recall = {}
    for idx, lbl in enumerate(MODERATION_LABELS):
        per_label_recall[lbl] = round(
            float(recall_score(y_test[:, idx], preds[:, idx], zero_division=0)), 4
        )

    macro_f1 = round(float(f1_score(y_test, preds, average="macro", zero_division=0)), 4)

    report = {
        "task": "community_moderation",
        "model_name": "tfidf_ovr_logreg",
        "model_version": MODEL_VERSION,
        "labels": MODERATION_LABELS,
        "train_rows": len(x_train),
        "test_rows": len(x_test),
        "macro_f1": macro_f1,
        "per_label_recall": per_label_recall,
        "threatening_recall": per_label_recall["threatening"],
        "is_synthetic": True,
    }

    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        with (artifact_dir / "moderation_model.pkl").open("wb") as f:
            pickle.dump(
                {
                    "pipeline": pipeline,
                    "labels": MODERATION_LABELS,
                    "model_name": "tfidf_ovr_logreg",
                    "model_version": MODEL_VERSION,
                },
                f,
            )
        (artifact_dir / "moderation_report.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )

    return report


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "artifacts"
    res = train_moderation_model(artifact_dir=out_dir)
    print(json.dumps(res, indent=2))

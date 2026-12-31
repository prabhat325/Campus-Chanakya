"""Generate reproducible ML/DL benchmark report (docs/BENCHMARKS.md)."""

from pathlib import Path

from deep_learning.community_moderation.train import train_moderation_model
from deep_learning.notice_classification.train import train_notice_classifier
from ml.academic_prediction.train import train_sgpa_models
from ml.academic_risk.train import train_risk_models
from ml.evaluation.mlflow_tracker import log_training_run


def generate_benchmark_markdown(output_path: Path) -> str:
    """Run all F1, F2, F3, F5 trainers and write a Markdown benchmark report."""
    sgpa = train_sgpa_models()
    risk = train_risk_models()
    notice = train_notice_classifier()
    mod = train_moderation_model()

    log_training_run(
        "sgpa_prediction",
        sgpa["best_model"],
        sgpa["model_version"],
        sgpa["metrics"][sgpa["best_model"]],
    )
    log_training_run(
        "academic_risk",
        risk["best_model"],
        risk["model_version"],
        risk["metrics"][risk["best_model"]],
    )
    log_training_run(
        "notice_classification",
        notice["model_name"],
        notice["model_version"],
        {"macro_f1": notice["macro_f1"]},
    )
    log_training_run(
        "community_moderation",
        mod["model_name"],
        mod["model_version"],
        {"macro_f1": mod["macro_f1"], "threatening_recall": mod["threatening_recall"]},
    )

    lines = [
        "# Campus Chanakya — Reproducible Benchmark Report",
        "",
        "Generated automatically by `python -m ml.evaluation.benchmark_report` on synthetic evaluation splits.",
        "",
        "## F1 — SGPA Regression",
        "| Model | MAE | RMSE | R² |",
        "|---|---:|---:|---:|",
    ]
    for name, m in sgpa["metrics"].items():
        lines.append(f"| {name} | {m['mae']} | {m['rmse']} | {m['r2']} |")

    lines.extend(
        [
            "",
            "## F2 — Academic Risk Classification",
            "| Model | High-Risk Recall | Macro F1 |",
            "|---|---:|---:|",
        ]
    )
    for name, m in risk["metrics"].items():
        lines.append(f"| {name} | {m['high_risk_recall']} | {m['macro_f1']} |")

    lines.extend(
        [
            "",
            "## F3 — Notice Classification (7 Categories)",
            f"- Model: `{notice['model_name']}` (v{notice['model_version']})",
            f"- Macro F1: **{notice['macro_f1']}**",
            "",
            "## F5 — Community Moderation (5 Labels)",
            f"- Model: `{mod['model_name']}` (v{mod['model_version']})",
            f"- Threatening Recall: **{mod['threatening_recall']}**",
            f"- Macro F1: **{mod['macro_f1']}**",
        ]
    )

    md_text = "\n".join(lines) + "\n"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(md_text, encoding="utf-8")
    return md_text


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "docs" / "BENCHMARKS.md"
    generate_benchmark_markdown(out)
    print(f"Wrote {out}")

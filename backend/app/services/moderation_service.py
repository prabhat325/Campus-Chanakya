"""Community moderation inference service (F5) with keyword fallback."""

from pathlib import Path
import pickle
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[3]
MODERATION_MODEL_PATH = (
    ROOT_DIR / "deep_learning" / "community_moderation" / "artifacts" / "moderation_model.pkl"
)

_THREAT_KEYWORDS = ("kill", "beat you up", "hurt you", "attack", "smash", "threaten", "weapon")
_TOXIC_KEYWORDS = ("idiot", "moron", "trash", "pathetic loser", "bully", "humiliate", "inferior")


def moderate_post_text(title: str, content: str) -> dict[str, Any]:
    """Score post text and return status ('approved' | 'held' | 'rejected'), labels, and confidence."""
    text = f"{title}. {content}".strip()

    if MODERATION_MODEL_PATH.exists():
        try:
            with MODERATION_MODEL_PATH.open("rb") as f:
                bundle = pickle.load(f)
            pipeline = bundle["pipeline"]
            labels = bundle["labels"]
            probs = pipeline.predict_proba([text])[0]
            flagged = [lbl for lbl, p in zip(labels, probs) if float(p) >= 0.50]
            max_prob = float(max(probs)) if len(probs) else 0.0

            if "threatening" in flagged and float(probs[labels.index("threatening")]) >= 0.70:
                status = "rejected"
            elif flagged or (0.35 <= max_prob < 0.50):
                status = "held"
            else:
                status = "approved"

            return {
                "status": status,
                "labels": flagged,
                "confidence": round(max_prob, 4),
                "model_name": bundle["model_name"],
                "model_version": bundle["model_version"],
            }
        except Exception:
            pass

    # Deterministic fallback when model artifact is unavailable
    lower = text.lower()
    if any(kw in lower for kw in _THREAT_KEYWORDS):
        return {
            "status": "rejected",
            "labels": ["threatening"],
            "confidence": 0.9,
            "model_name": "rule_fallback",
            "model_version": "1.0.0",
        }
    if any(kw in lower for kw in _TOXIC_KEYWORDS):
        return {
            "status": "held",
            "labels": ["toxic"],
            "confidence": 0.75,
            "model_name": "rule_fallback",
            "model_version": "1.0.0",
        }
    return {
        "status": "approved",
        "labels": [],
        "confidence": 0.1,
        "model_name": "rule_fallback",
        "model_version": "1.0.0",
    }

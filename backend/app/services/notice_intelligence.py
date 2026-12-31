"""Notice intelligence service (F3 & F4): classification, deadline, urgency, and duplicates."""

from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
import pickle
import re
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[3]
CLASSIFIER_PATH = (
    ROOT_DIR / "deep_learning" / "notice_classification" / "artifacts" / "notice_classifier.pkl"
)

_KEYWORD_FALLBACK = {
    "Examination": ("exam", "mid-semester", "end-semester", "admit card", "re-evaluation", "date sheet"),
    "Placement": ("placement", "recruitment", "fte", "interview", "package", "cgpa"),
    "Internship": ("internship", "intern", "stipend", "noc"),
    "Scholarship": ("scholarship", "fee waiver", "financial aid", "nsp"),
    "Events": ("hackathon", "fest", "workshop", "lecture", "championship", "cultural"),
    "Academic Deadlines": ("deadline", "last date", "add/drop", "synopsis", "thesis", "fee payment"),
    "Administration": ("library", "hostel", "warden", "wi-fi", "registrar", "holiday", "circular"),
}

_MONTHS = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}


def classify_notice(text: str) -> tuple[str, float, str]:
    """Classify notice text into one of 7 categories. Returns (category, confidence, model_name)."""
    if CLASSIFIER_PATH.exists():
        try:
            with CLASSIFIER_PATH.open("rb") as f:
                bundle = pickle.load(f)
            pipeline = bundle["pipeline"]
            probs = pipeline.predict_proba([text])[0]
            classes = pipeline.classes_
            best_idx = int(probs.argmax())
            return str(classes[best_idx]), round(float(probs[best_idx]), 4), bundle["model_name"]
        except Exception:
            pass

    lower = text.lower()
    for category, keywords in _KEYWORD_FALLBACK.items():
        if any(kw in lower for kw in keywords):
            return category, 0.7, "keyword_fallback"
    return "Administration", 0.5, "keyword_fallback"


def extract_deadline(text: str) -> str | None:
    """Extract the first recognizable deadline date in YYYY-MM-DD format."""
    iso_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    if iso_match:
        return iso_match.group(1)

    dmy_match = re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d{2})\b", text)
    if dmy_match:
        day, month, year = int(dmy_match.group(1)), int(dmy_match.group(2)), int(dmy_match.group(3))
        try:
            return datetime(year, month, day).strftime("%Y-%m-%d")
        except ValueError:
            pass

    named_match = re.search(
        r"\b(\d{1,2})\s+(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
        r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t|tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
        r"\s+(20\d{2})\b",
        text,
        re.IGNORECASE,
    )
    if named_match:
        day = int(named_match.group(1))
        month = _MONTHS[named_match.group(2).lower()]
        year = int(named_match.group(3))
        try:
            return datetime(year, month, day).strftime("%Y-%m-%d")
        except ValueError:
            pass

    return None


def detect_urgency(text: str, deadline: str | None = None) -> str:
    """Classify notice urgency as 'urgent', 'high', or 'normal'."""
    lower = text.lower()
    if any(w in lower for w in ("urgent", "immediate", "mandatory", "today", "cancelled", "rescheduled")):
        return "urgent"
    if deadline or any(w in lower for w in ("deadline", "last date", "closes", "extended", "important")):
        return "high"
    return "normal"


def find_duplicate_notices(
    text: str,
    existing_notices: list[dict[str, Any]],
    threshold: float = 0.65,
) -> list[dict[str, Any]]:
    """Detect likely duplicate notices using normalized token/sequence similarity."""
    clean_input = re.sub(r"\s+", " ", text.lower().strip())
    duplicates: list[dict[str, Any]] = []

    for notice in existing_notices:
        existing_text = f"{notice.get('title', '')} {notice.get('summary', '')}".lower().strip()
        existing_text = re.sub(r"\s+", " ", existing_text)
        if not existing_text:
            continue
        ratio = SequenceMatcher(None, clean_input, existing_text).ratio()
        if ratio >= threshold:
            duplicates.append(
                {
                    "id": notice["id"],
                    "title": notice.get("title", ""),
                    "similarity": round(ratio, 3),
                }
            )

    duplicates.sort(key=lambda d: d["similarity"], reverse=True)
    return duplicates

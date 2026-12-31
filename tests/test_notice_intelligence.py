"""Tests for F3 notice classification (Macro F1 >= 0.85) and F4 intelligence."""

from pathlib import Path

from backend.app.services.notice_intelligence import (
    classify_notice,
    detect_urgency,
    extract_deadline,
    find_duplicate_notices,
)
from deep_learning.notice_classification.train import train_notice_classifier


def test_notice_classifier_meets_macro_f1(tmp_path: Path) -> None:
    report = train_notice_classifier(samples_per_category=35, seed=42, artifact_dir=tmp_path)
    assert report["macro_f1"] >= 0.85

    cat, conf, _ = classify_notice(
        "Mid-semester examination seating plan published; admit cards mandatory."
    )
    assert cat in {
        "Examination",
        "Placement",
        "Internship",
        "Scholarship",
        "Events",
        "Academic Deadlines",
        "Administration",
    }
    assert conf > 0.0


def test_deadline_urgency_and_duplicate_detection() -> None:
    assert extract_deadline("Submit forms before 2027-02-15.") == "2027-02-15"
    assert extract_deadline("Last date is 18/03/2027.") == "2027-03-18"
    assert extract_deadline("Deadline: 25 Jan 2027.") == "2027-01-25"

    assert detect_urgency("URGENT: Exam hall changed today.") == "urgent"
    assert detect_urgency("Scholarship deadline extended.", deadline="2027-01-31") == "high"
    assert detect_urgency("Library timings updated for summer.") == "normal"

    existing = [
        {
            "id": 1,
            "title": "Mid-Semester Examination Schedule Released",
            "summary": "Spring semester mid-term examinations begin next month.",
        }
    ]
    dups = find_duplicate_notices(
        "Mid-Semester Examination Schedule Released Spring semester mid-term examinations begin next month.",
        existing,
        threshold=0.65,
    )
    assert len(dups) == 1
    assert dups[0]["id"] == 1

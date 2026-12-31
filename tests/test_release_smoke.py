"""Release smoke tests: RBAC enforcement, model-unavailable fallbacks, and MLflow tracker."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.app.services import moderation_service, notice_intelligence, prediction_service
from backend.database.seed import seed_database
from ml.evaluation.mlflow_tracker import log_training_run


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_release.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-123456")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("SEED_ADMIN_PASSWORD", "AdminPass!123")
    monkeypatch.setenv("SEED_PROF_PASSWORD", "ProfPass!123")
    monkeypatch.setenv("SEED_STUDENT_PASSWORD", "StudentPass!123")

    from backend.app.main import create_app

    get_settings.cache_clear()
    seed_database()
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def test_unauthenticated_requests_rejected(client: TestClient) -> None:
    protected_paths = [
        ("GET", "/api/auth/me"),
        ("GET", "/api/timetable"),
        ("GET", "/api/attendance/me"),
        ("GET", "/api/results/me"),
        ("GET", "/api/student/prediction"),
        ("GET", "/api/professor/risk"),
        ("GET", "/api/student/recommendations"),
        ("GET", "/api/admin/students"),
        ("GET", "/api/admin/moderation"),
    ]
    for method, path in protected_paths:
        res = client.request(method, path)
        assert res.status_code == 401, f"Expected 401 on {method} {path}, got {res.status_code}"


def test_all_ai_services_survive_missing_model_artifacts(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing = tmp_path / "nonexistent.pkl"
    monkeypatch.setattr(prediction_service, "SGPA_MODEL_PATH", missing)
    monkeypatch.setattr(prediction_service, "RISK_MODEL_PATH", missing)
    monkeypatch.setattr(moderation_service, "MODERATION_MODEL_PATH", missing)
    monkeypatch.setattr(notice_intelligence, "CLASSIFIER_PATH", missing)

    prof_token = client.post(
        "/api/auth/login", json={"identifier": "PROF001", "password": "ProfPass!123"}
    ).json()["access_token"]
    stu_token = client.post(
        "/api/auth/login", json={"identifier": "2024CSE001", "password": "StudentPass!123"}
    ).json()["access_token"]
    admin_token = client.post(
        "/api/auth/login", json={"identifier": "admin", "password": "AdminPass!123"}
    ).json()["access_token"]

    # Add a result so SGPA fallback runs
    client.post(
        "/api/results",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "semester": 3,
            "subject_code": "CS301",
            "subject_name": "Algorithms",
            "items": [{"student_id": 1, "internal_marks": 32, "external_marks": 52, "credits": 4}],
        },
    )

    sgpa_res = client.get(
        "/api/student/prediction", headers={"Authorization": f"Bearer {stu_token}"}
    )
    assert sgpa_res.status_code == 200
    assert sgpa_res.json()["model_name"] == "rule_fallback"

    risk_res = client.get(
        "/api/professor/risk", headers={"Authorization": f"Bearer {prof_token}"}
    )
    assert risk_res.status_code == 200
    assert risk_res.json()["model_name"] == "rule_fallback"

    notice_res = client.post(
        "/api/announcements/analyze",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"text": "Mid-semester examination seating plan released."},
    )
    assert notice_res.status_code == 200
    assert notice_res.json()["model_name"] == "keyword_fallback"

    feed_res = client.post(
        "/api/feed",
        headers={"Authorization": f"Bearer {stu_token}"},
        json={"title": "Test", "content": "You idiot", "category": "General"},
    )
    assert feed_res.status_code == 201
    assert feed_res.json()["moderation_status"] == "held"


def test_mlflow_tracker_logs_cleanly(tmp_path: Path) -> None:
    res = log_training_run(
        experiment_name="sgpa_prediction",
        model_name="gradient_boosting",
        model_version="1.0.0",
        metrics={"mae": 0.191},
        fallback_dir=tmp_path,
    )
    assert res["model_name"] == "gradient_boosting"
    assert res["backend"] in {"mlflow", "json_fallback"}

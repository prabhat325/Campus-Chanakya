"""Tests for F6 interaction logging, hybrid recommendations, and popular fallback."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database
from ml.recommendation.recommender import recommend_items


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_recs.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-123456")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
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


def _login(client: TestClient, identifier: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"identifier": identifier, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_popular_fallback_when_no_interests_or_interactions() -> None:
    res = recommend_items(interests=[], interactions=[], top_k=3)
    assert res["strategy"] == "popular_fallback"
    assert len(res["items"]) == 3


def test_student_recommendations_and_interaction_logging(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    prof_token = _login(client, "PROF001", "ProfPass!123")

    # Log an interaction
    inter_res = client.post(
        "/api/interactions",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"item_type": "club", "item_id": 1, "action": "click"},
    )
    assert inter_res.status_code == 201

    # Student gets personalized recommendations
    rec_res = client.get(
        "/api/student/recommendations?top_k=4",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert rec_res.status_code == 200
    body = rec_res.json()
    assert body["strategy"] == "hybrid"
    assert len(body["items"]) == 4
    assert any("AI/ML" in item["tags"] for item in body["items"])

    # Professor cannot call student recommendations endpoint
    assert (
        client.get(
            "/api/student/recommendations",
            headers={"Authorization": f"Bearer {prof_token}"},
        ).status_code
        == 403
    )

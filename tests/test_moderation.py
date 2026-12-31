"""Tests for F5 moderation model recall, Clean Feed gating, and admin review queue."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database
from deep_learning.community_moderation.train import train_moderation_model


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_moderation.db"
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


def test_moderation_model_meets_threatening_recall(tmp_path: Path) -> None:
    report = train_moderation_model(copies=15, seed=42, artifact_dir=tmp_path)
    assert report["threatening_recall"] >= 0.90


def test_feed_gating_and_admin_moderation_queue(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    admin_token = _login(client, "admin", "AdminPass!123")

    # Toxic/harassing post should be held or rejected and queued for admin review
    flagged = client.post(
        "/api/feed",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "title": "Stop messaging everyone",
            "content": "You pathetic loser, nobody wants you in this college, idiot.",
            "category": "General",
        },
    )
    assert flagged.status_code == 201
    assert flagged.json()["moderation_status"] in ("held", "rejected")

    # Student cannot access admin moderation queue
    assert (
        client.get(
            "/api/admin/moderation",
            headers={"Authorization": f"Bearer {student_token}"},
        ).status_code
        == 403
    )

    # Admin inspects queue and rejects the held post
    queue = client.get(
        "/api/admin/moderation",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert queue.status_code == 200
    items = queue.json()
    assert len(items) >= 1
    review_id = items[0]["id"]

    resolved = client.put(
        f"/api/admin/moderation/{review_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"decision": "rejected"},
    )
    assert resolved.status_code == 200
    assert resolved.json()["admin_decision"] == "rejected"

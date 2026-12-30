"""Tests for Clean Feed anonymous posting, vote deduplication, and admin deletion."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_feed.db"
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


def test_feed_post_voting_and_admin_delete(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    admin_token = _login(client, "admin", "AdminPass!123")

    created = client.post(
        "/api/feed",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "title": "Library Late Hours",
            "content": "Should the central library stay open until midnight during exams?",
            "category": "Campus Life",
        },
    )
    assert created.status_code == 201
    post = created.json()
    assert post["author_alias"] == "Anonymous Scholar"
    assert "author_student_id" not in post

    # Upvote once, then switch to downvote (should replace, not double-count)
    up = client.post(
        f"/api/feed/{post['id']}/vote",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"vote": 1},
    )
    assert up.status_code == 200
    assert up.json()["upvotes"] == 1
    assert up.json()["downvotes"] == 0

    down = client.post(
        f"/api/feed/{post['id']}/vote",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"vote": -1},
    )
    assert down.status_code == 200
    assert down.json()["upvotes"] == 0
    assert down.json()["downvotes"] == 1

    # Student cannot delete; admin can
    assert (
        client.delete(
            f"/api/feed/{post['id']}",
            headers={"Authorization": f"Bearer {student_token}"},
        ).status_code
        == 403
    )
    assert (
        client.delete(
            f"/api/feed/{post['id']}",
            headers={"Authorization": f"Bearer {admin_token}"},
        ).status_code
        == 200
    )

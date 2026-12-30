"""Tests for campus clubs directory, detail lookup, and admin creation."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_clubs.db"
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


def test_clubs_list_detail_and_admin_create(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    admin_token = _login(client, "admin", "AdminPass!123")

    list_res = client.get("/api/clubs", headers={"Authorization": f"Bearer {student_token}"})
    assert list_res.status_code == 200
    clubs = list_res.json()
    assert len(clubs) >= 2

    detail_res = client.get(
        f"/api/clubs/{clubs[0]['id']}",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert detail_res.status_code == 200

    forbidden = client.post(
        "/api/clubs",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "name": "Unauthorized Club",
            "category": "Technical",
            "tagline": "Should fail",
            "description": "Students cannot create clubs directly.",
        },
    )
    assert forbidden.status_code == 403

    created = client.post(
        "/api/clubs",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "Athletics & Chess Guild",
            "category": "Sports",
            "tagline": "Strategy and campus athletics",
            "description": "Weekly chess tournaments and track training.",
            "tags": ["Chess", "Sports"],
        },
    )
    assert created.status_code == 201
    assert created.json()["name"] == "Athletics & Chess Guild"

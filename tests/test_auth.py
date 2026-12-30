"""Tests for authentication, password hashing, JWT expiry, and data protection."""

from datetime import timedelta
import os
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.app.core.security import create_access_token
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Create an isolated TestClient backed by a temporary SQLite database."""
    db_file = tmp_path / "test_college.db"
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


def test_health_check(client: TestClient) -> None:
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_data_directory_not_exposed(client: TestClient) -> None:
    res = client.get("/data/college.db")
    assert res.status_code == 404


def test_student_login_and_forced_password_change(client: TestClient) -> None:
    login_res = client.post(
        "/api/auth/login",
        json={"identifier": "2024CSE001", "password": "StudentPass!123", "role": "student"},
    )
    assert login_res.status_code == 200
    data = login_res.json()
    assert data["must_change_password"] is True
    assert data["role"] == "student"
    token = data["access_token"]

    # Change password
    change_res = client.post(
        "/api/auth/change-password",
        headers={"Authorization": f"Bearer {token}"},
        json={"current_password": "StudentPass!123", "new_password": "NewSecurePass!99"},
    )
    assert change_res.status_code == 200

    # Re-login with new password should show must_change_password = False
    relogin = client.post(
        "/api/auth/login",
        json={"identifier": "2024CSE001", "password": "NewSecurePass!99", "role": "student"},
    )
    assert relogin.status_code == 200
    assert relogin.json()["must_change_password"] is False


def test_invalid_login_rejected(client: TestClient) -> None:
    res = client.post(
        "/api/auth/login",
        json={"identifier": "admin", "password": "admin123", "role": "admin"},
    )
    assert res.status_code == 401


def test_expired_jwt_rejected(client: TestClient) -> None:
    expired_token = create_access_token(
        subject="1",
        role="student",
        expires_delta=timedelta(seconds=-10),
    )
    res = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert res.status_code == 401


def test_login_auto_detects_role_without_explicit_role(client: TestClient) -> None:
    res = client.post(
        "/api/auth/login",
        json={"identifier": "PROF001", "password": "ProfPass!123"},
    )
    assert res.status_code == 200
    assert res.json()["role"] == "professor"

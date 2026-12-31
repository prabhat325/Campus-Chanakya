"""Tests for announcements listing, category filtering, publishing, and RBAC."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_announcements.db"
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


def test_announcements_list_publish_and_delete(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    admin_token = _login(client, "admin", "AdminPass!123")

    # Student can list and filter
    res = client.get(
        "/api/announcements?category=Examination",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert res.status_code == 200
    assert all(n["category"] == "Examination" for n in res.json())

    # Student cannot publish
    forbidden = client.post(
        "/api/announcements",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "title": "Fake Notice",
            "summary": "Students should not be able to publish.",
            "category": "Events",
        },
    )
    assert forbidden.status_code == 403

    # Admin publishes and deletes
    created = client.post(
        "/api/announcements",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "title": "Scholarship Portal Open",
            "summary": "Merit scholarship applications are open until Jan 31.",
            "category": "Scholarship",
            "urgency": "high",
            "deadline": "2027-01-31",
        },
    )
    assert created.status_code == 201
    notice_id = created.json()["id"]

    deleted = client.delete(
        f"/api/announcements/{notice_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deleted.status_code == 200


def test_notice_analyze_and_admin_category_correction(client: TestClient) -> None:
    admin_token = _login(client, "admin", "AdminPass!123")
    student_token = _login(client, "2024CSE001", "StudentPass!123")

    analyze_res = client.post(
        "/api/announcements/analyze",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "text": "URGENT: Mid-semester examination schedule for CSE released. Last date 2027-02-10."
        },
    )
    assert analyze_res.status_code == 200
    body = analyze_res.json()
    assert body["category"] == "Examination"
    assert body["deadline"] == "2027-02-10"
    assert body["urgency"] == "urgent"

    # Admin corrects category on existing notice 1
    patch_res = client.put(
        "/api/announcements/1",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"category": "Academic Deadlines"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["category"] == "Academic Deadlines"

    # Student cannot analyze or update
    assert (
        client.post(
            "/api/announcements/analyze",
            headers={"Authorization": f"Bearer {student_token}"},
            json={"text": "Should fail"},
        ).status_code
        == 403
    )

    # Admin uploads a notice text file -> extracted, classified, and deadline detected
    upload_res = client.post(
        "/api/announcements/upload",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={
            "file": (
                "exam_notice.txt",
                b"URGENT: End-semester examination seating plan published. Last date 2027-03-05.",
                "text/plain",
            )
        },
    )
    assert upload_res.status_code == 200
    up = upload_res.json()
    assert up["extractor"] == "plain_text"
    assert up["category"] == "Examination"
    assert up["deadline"] == "2027-03-05"
    assert up["urgency"] == "urgent"

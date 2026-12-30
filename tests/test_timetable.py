"""Tests for timetable endpoints and role-based permissions."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_timetable.db"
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
    res = client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )
    assert res.status_code == 200
    return res.json()["access_token"]


def test_student_can_list_own_timetable_but_cannot_mutate(client: TestClient) -> None:
    token = _login(client, "2024CSE001", "StudentPass!123")
    res = client.get("/api/timetable", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    slots = res.json()
    assert len(slots) >= 1
    assert slots[0]["subject_code"] == "CS401"

    create_res = client.post(
        "/api/timetable",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "day_of_week": "Tuesday",
            "start_time": "10:00",
            "end_time": "11:00",
            "subject_code": "CS402",
            "subject_name": "Operating Systems",
            "slot_type": "lecture",
            "room": "LH-102",
            "branch": "CSE",
            "semester": 4,
            "batch": "A",
        },
    )
    assert create_res.status_code == 403


def test_admin_can_create_and_delete_timetable_slot(client: TestClient) -> None:
    admin_token = _login(client, "admin", "AdminPass!123")
    create_res = client.post(
        "/api/timetable",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "day_of_week": "Wednesday",
            "start_time": "11:00",
            "end_time": "13:00",
            "subject_code": "CS405L",
            "subject_name": "ML Lab",
            "slot_type": "lab",
            "room": "LAB-2",
            "branch": "CSE",
            "semester": 4,
            "batch": "A",
        },
    )
    assert create_res.status_code == 201
    slot_id = create_res.json()["id"]

    del_res = client.delete(
        f"/api/timetable/{slot_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert del_res.status_code == 200

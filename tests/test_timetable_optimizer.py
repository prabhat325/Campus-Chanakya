"""Tests for F7 constraint checker, GA timetable optimiser, and draft approval."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.app.services.timetable_optimizer import count_clashes
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_tt_opt.db"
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


def test_clash_checker_catches_faculty_and_room_conflicts() -> None:
    clashing = [
        {
            "day_of_week": "Monday",
            "start_time": "09:00",
            "room": "LH-101",
            "branch": "CSE",
            "semester": 4,
            "batch": "A",
            "teacher_id": 1,
        },
        {
            "day_of_week": "Monday",
            "start_time": "09:00",
            "room": "LH-101",
            "branch": "CSE",
            "semester": 4,
            "batch": "A",
            "teacher_id": 1,
        },
    ]
    assert count_clashes(clashing) >= 3


def test_generate_preview_and_approve_timetable(client: TestClient) -> None:
    admin_token = _login(client, "admin", "AdminPass!123")
    student_token = _login(client, "2024CSE001", "StudentPass!123")

    # Student cannot generate timetable
    assert (
        client.post(
            "/api/admin/timetable/generate",
            headers={"Authorization": f"Bearer {student_token}"},
            json={
                "courses": [
                    {
                        "subject_code": "CS401",
                        "subject_name": "ML",
                        "branch": "CSE",
                        "semester": 4,
                    }
                ]
            },
        ).status_code
        == 403
    )

    # Admin configures rooms and availability
    client.post(
        "/api/admin/timetable/rooms",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"room_code": "LH-101", "capacity": 60, "room_type": "lecture"},
    )
    client.post(
        "/api/admin/timetable/rooms",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"room_code": "LAB-1", "capacity": 40, "room_type": "lab"},
    )
    client.post(
        "/api/admin/timetable/availability",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "teacher_id": 1,
            "day_of_week": "Monday",
            "start_time": "09:00",
            "end_time": "10:00",
            "is_available": False,
        },
    )

    # Generate draft
    gen_res = client.post(
        "/api/admin/timetable/generate",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "courses": [
                {
                    "subject_code": "CS402",
                    "subject_name": "Operating Systems",
                    "slot_type": "lecture",
                    "branch": "CSE",
                    "semester": 4,
                    "batch": "A",
                    "teacher_id": 1,
                },
                {
                    "subject_code": "CS405L",
                    "subject_name": "OS Lab",
                    "slot_type": "lab",
                    "branch": "CSE",
                    "semester": 4,
                    "batch": "A",
                    "teacher_id": 2,
                },
            ],
            "generations": 50,
        },
    )
    assert gen_res.status_code == 200
    body = gen_res.json()
    assert body["clashes"] == 0
    assert len(body["draft"]) == 2

    # Approve draft -> publishes to live timetable
    app_res = client.post(
        "/api/admin/timetable/approve",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"slots": body["draft"], "replace_existing": False},
    )
    assert app_res.status_code == 201
    assert app_res.json()["count"] == 2

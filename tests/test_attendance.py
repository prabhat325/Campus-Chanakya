"""Tests for deterministic bunk math, attendance marking, reports, and CSV export."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.app.services.attendance_service import compute_attendance_advice
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_attendance.db"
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


def test_bunk_and_recovery_math() -> None:
    safe = compute_attendance_advice(present=18, total=20, target_pct=75.0)
    assert safe["percentage"] == 90.0
    assert safe["safe_bunks"] == 4
    assert safe["classes_needed"] == 0

    recover = compute_attendance_advice(present=6, total=10, target_pct=75.0)
    assert recover["percentage"] == 60.0
    assert recover["safe_bunks"] == 0
    assert recover["classes_needed"] == 6


def test_mark_attendance_student_view_and_csv_export(client: TestClient) -> None:
    prof_token = _login(client, "PROF001", "ProfPass!123")
    student_token = _login(client, "2024CSE001", "StudentPass!123")

    # Professor marks attendance for slot 1
    mark_res = client.post(
        "/api/attendance/mark",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "timetable_id": 1,
            "date": "2026-12-30",
            "records": [{"student_id": 1, "status": "present"}],
        },
    )
    assert mark_res.status_code == 200

    # Student checks /api/attendance/me
    stu_res = client.get(
        "/api/attendance/me?target_pct=75",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert stu_res.status_code == 200
    body = stu_res.json()
    assert body["overall"]["present"] == 1
    assert body["overall"]["total"] == 1
    assert body["overall"]["percentage"] == 100.0

    # Professor exports CSV
    csv_res = client.get(
        "/api/attendance/export",
        headers={"Authorization": f"Bearer {prof_token}"},
    )
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    assert "2024CSE001" in csv_res.text


def test_other_professor_cannot_mark_unowned_slot(client: TestClient) -> None:
    other_prof_token = _login(client, "PROF002", "ProfPass!123")
    res = client.post(
        "/api/attendance/mark",
        headers={"Authorization": f"Bearer {other_prof_token}"},
        json={
            "timetable_id": 1,
            "date": "2026-12-30",
            "records": [{"student_id": 1, "status": "absent"}],
        },
    )
    assert res.status_code == 403

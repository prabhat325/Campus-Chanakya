"""Tests for admin student and professor management endpoints and RBAC."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_admin.db"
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


def test_admin_student_and_professor_crud_with_rbac(client: TestClient) -> None:
    admin_token = _login(client, "admin", "AdminPass!123")
    student_token = _login(client, "2024CSE001", "StudentPass!123")

    # Student cannot access admin endpoints
    assert (
        client.get(
            "/api/admin/students",
            headers={"Authorization": f"Bearer {student_token}"},
        ).status_code
        == 403
    )

    # Admin creates and deletes a student
    stu = client.post(
        "/api/admin/students",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "reg_no": "2024ECE010",
            "name": "Rohan Gupta",
            "email": "rohan@campuschanakya.edu",
            "branch": "ECE",
            "semester": 4,
            "batch": "B",
        },
    )
    assert stu.status_code == 201
    assert stu.json()["must_change_password"] is True
    stu_id = stu.json()["id"]

    assert (
        client.delete(
            f"/api/admin/students/{stu_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        ).status_code
        == 200
    )

    # Admin creates and deletes a professor
    prof = client.post(
        "/api/admin/professors",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "emp_id": "PROF099",
            "name": "Dr. Bhaskara Rao",
            "email": "bhaskara@campuschanakya.edu",
            "department": "ME",
        },
    )
    assert prof.status_code == 201
    prof_id = prof.json()["id"]

    assert (
        client.delete(
            f"/api/admin/professors/{prof_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        ).status_code
        == 200
    )


def test_admin_bulk_csv_student_upload(client: TestClient) -> None:
    admin_token = _login(client, "admin", "AdminPass!123")
    csv_bytes = (
        b"reg_no,name,email,branch,semester,batch\n"
        b"2024CSE001,Duplicate Student,dup@campuschanakya.edu,CSE,4,A\n"
        b"2024MNC050,Arya Bhatta,arya50@campuschanakya.edu,MNC,4,A\n"
        b"2024EE051,Nikhil Joshi,nikhil51@campuschanakya.edu,EE,4,A\n"
    )
    res = client.post(
        "/api/admin/students/bulk-csv",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("students.csv", csv_bytes, "text/csv")},
    )
    assert res.status_code == 201
    assert res.json() == {"inserted": 2, "skipped": 1}

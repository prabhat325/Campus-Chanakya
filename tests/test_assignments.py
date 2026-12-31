"""Tests for assignments CRUD, role scoping, and AI helper fallback."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_assignments.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-123456")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("UPLOADS_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("GEMINI_API_KEY", "")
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


def test_professor_creates_assignment_and_student_gets_help_fallback(client: TestClient) -> None:
    prof_token = _login(client, "PROF001", "ProfPass!123")
    student_token = _login(client, "2024CSE001", "StudentPass!123")

    create_res = client.post(
        "/api/assignments",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "title": "Linear Regression Lab",
            "description": "Implement OLS from scratch using NumPy.",
            "subject_code": "CS401",
            "branch": "CSE",
            "semester": 4,
            "due_date": "2027-01-15",
        },
    )
    assert create_res.status_code == 201
    assignment_id = create_res.json()["id"]

    # Student lists assignments
    list_res = client.get("/api/assignments", headers={"Authorization": f"Bearer {student_token}"})
    assert list_res.status_code == 200
    assert any(a["id"] == assignment_id for a in list_res.json())

    # Student cannot create assignments
    forbidden_res = client.post(
        "/api/assignments",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "title": "Unauthorized",
            "description": "Should fail",
            "subject_code": "CS401",
            "branch": "CSE",
            "semester": 4,
            "due_date": "2027-01-15",
        },
    )
    assert forbidden_res.status_code == 403

    # AI helper fallback works without GEMINI_API_KEY
    help_res = client.post(
        f"/api/assignments/{assignment_id}/help",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"query": "How should I start?", "mode": "plan"},
    )
    assert help_res.status_code == 200
    assert help_res.json()["source"] == "fallback"
    assert "Study Plan" in help_res.json()["response"]

    # Student submits assignment with a PDF file from computer (on time)
    sub_res = client.post(
        f"/api/assignments/{assignment_id}/submit",
        headers={"Authorization": f"Bearer {student_token}"},
        data={"submission_note": "OLS lab PDF"},
        files={"file": ("ols_solution.pdf", b"%PDF-1.4 test content", "application/pdf")},
    )
    assert sub_res.status_code == 201
    assert sub_res.json()["is_late"] is False
    sub_id = sub_res.json()["id"]

    # Professor views submissions and downloads the PDF
    subs_list = client.get(
        f"/api/assignments/{assignment_id}/submissions",
        headers={"Authorization": f"Bearer {prof_token}"},
    )
    assert subs_list.status_code == 200
    assert len(subs_list.json()) == 1
    assert subs_list.json()[0]["reg_no"] == "2024CSE001"

    dl_res = client.get(
        f"/api/assignments/{assignment_id}/submissions/{sub_id}/download",
        headers={"Authorization": f"Bearer {prof_token}"},
    )
    assert dl_res.status_code == 200
    assert dl_res.content.startswith(b"%PDF-1.4")

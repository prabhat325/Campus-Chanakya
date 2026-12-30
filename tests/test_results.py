"""Tests for exam result entry, 10-point grading, SGPA/CGPA, and RBAC."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.api.results import compute_grade
from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_results.db"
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


def test_grade_scale() -> None:
    assert compute_grade(92) == ("A+", 10.0)
    assert compute_grade(82) == ("A", 9.0)
    assert compute_grade(35) == ("F", 0.0)


def test_professor_submits_results_and_student_computes_sgpa_cgpa(client: TestClient) -> None:
    prof_token = _login(client, "PROF001", "ProfPass!123")
    student_token = _login(client, "2024CSE001", "StudentPass!123")

    # Submit two subjects for student 1
    res1 = client.post(
        "/api/results",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "semester": 4,
            "subject_code": "CS401",
            "subject_name": "Machine Learning",
            "items": [{"student_id": 1, "internal_marks": 35, "external_marks": 56, "credits": 4}],
        },
    )
    assert res1.status_code == 200

    res2 = client.post(
        "/api/results",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "semester": 4,
            "subject_code": "CS402",
            "subject_name": "Operating Systems",
            "items": [{"student_id": 1, "internal_marks": 30, "external_marks": 50, "credits": 4}],
        },
    )
    assert res2.status_code == 200

    # Student views transcript
    stu_res = client.get("/api/results/me", headers={"Authorization": f"Bearer {student_token}"})
    assert stu_res.status_code == 200
    body = stu_res.json()
    assert body["cgpa"] == 9.5
    assert body["total_credits"] == 8
    assert body["semesters"][0]["sgpa"] == 9.5

    # Student cannot submit results
    forbidden = client.post(
        "/api/results",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "semester": 4,
            "subject_code": "CS401",
            "subject_name": "Machine Learning",
            "items": [{"student_id": 1, "internal_marks": 40, "external_marks": 60, "credits": 4}],
        },
    )
    assert forbidden.status_code == 403

"""End-to-end multi-role journey tests across Admin, Professor, and Student flows."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_e2e.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-123456")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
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


def test_full_campus_lifecycle_admin_prof_student(client: TestClient) -> None:
    # 1. Admin logs in, bulk-enrolls a student, generates & approves timetable, uploads notice
    admin_token = client.post(
        "/api/auth/login", json={"identifier": "admin", "password": "AdminPass!123"}
    ).json()["access_token"]
    admin_h = {"Authorization": f"Bearer {admin_token}"}

    csv_res = client.post(
        "/api/admin/students/bulk-csv",
        headers=admin_h,
        files={
            "file": (
                "batch.csv",
                b"reg_no,name,email,branch,semester,batch\n2024CSE099,E2E Scholar,e2e@campuschanakya.edu,CSE,4,A\n",
                "text/csv",
            )
        },
    )
    assert csv_res.status_code == 201
    assert csv_res.json()["inserted"] == 1

    gen = client.post(
        "/api/admin/timetable/generate",
        headers=admin_h,
        json={
            "courses": [
                {
                    "subject_code": "CS499",
                    "subject_name": "Deep Learning",
                    "slot_type": "lecture",
                    "branch": "CSE",
                    "semester": 4,
                    "batch": "A",
                    "teacher_id": 1,
                }
            ],
            "generations": 20,
        },
    )
    assert gen.status_code == 200
    assert gen.json()["clashes"] == 0
    assert (
        client.post(
            "/api/admin/timetable/approve",
            headers=admin_h,
            json={"slots": gen.json()["draft"], "replace_existing": False},
        ).status_code
        == 201
    )

    # 2. Student logs in -> forced password reset -> uses portal modules
    stu_login = client.post(
        "/api/auth/login", json={"identifier": "2024CSE099", "password": "Student!2026"}
    )
    assert stu_login.status_code == 200
    assert stu_login.json()["must_change_password"] is True
    stu_token = stu_login.json()["access_token"]
    stu_h = {"Authorization": f"Bearer {stu_token}"}

    assert (
        client.post(
            "/api/auth/change-password",
            headers=stu_h,
            json={"current_password": "Student!2026", "new_password": "MyNewPassword!99"},
        ).status_code
        == 200
    )

    # 3. Professor logs in -> marks attendance -> creates assignment -> enters marks -> checks risk
    prof_token = client.post(
        "/api/auth/login", json={"identifier": "PROF001", "password": "ProfPass!123"}
    ).json()["access_token"]
    prof_h = {"Authorization": f"Bearer {prof_token}"}

    students = client.get("/api/admin/students", headers=admin_h).json()
    e2e_stu_id = next(s["id"] for s in students if s["reg_no"] == "2024CSE099")

    assert (
        client.post(
            "/api/attendance/mark",
            headers=prof_h,
            json={
                "timetable_id": 1,
                "date": "2026-12-31",
                "records": [{"student_id": e2e_stu_id, "status": "present"}],
            },
        ).status_code
        == 200
    )

    asg = client.post(
        "/api/assignments",
        headers=prof_h,
        json={
            "title": "E2E Project",
            "description": "Build and test full stack.",
            "subject_code": "CS499",
            "branch": "CSE",
            "semester": 4,
            "due_date": "2027-02-01",
        },
    ).json()

    assert (
        client.post(
            "/api/results",
            headers=prof_h,
            json={
                "semester": 3,
                "subject_code": "CS301",
                "subject_name": "Algorithms",
                "items": [{"student_id": e2e_stu_id, "internal_marks": 34, "external_marks": 52, "credits": 4}],
            },
        ).status_code
        == 200
    )
    assert client.get("/api/professor/risk", headers=prof_h).status_code == 200

    # 4. Student submits assignment, checks SGPA forecast, simulates What-If, gets recommendations, posts to feed
    assert (
        client.post(
            f"/api/assignments/{asg['id']}/submit",
            headers=stu_h,
            data={"submission_note": "https://github.com/e2e/solution"},
        ).status_code
        == 201
    )
    assert client.get("/api/student/prediction", headers=stu_h).json()["status"] == "ok"
    assert (
        client.post(
            "/api/student/prediction/simulate",
            headers=stu_h,
            json={"attendance_pct": 90.0, "internal_marks_avg": 35.0, "assignment_on_time_rate": 1.0},
        ).status_code
        == 200
    )
    assert client.get("/api/student/recommendations", headers=stu_h).status_code == 200
    assert (
        client.post(
            "/api/feed",
            headers=stu_h,
            json={"title": "E2E Discussion", "content": "Looking forward to the new Deep Learning course!", "category": "Academics"},
        ).status_code
        == 201
    )

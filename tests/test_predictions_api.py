"""Tests for F1 /api/student/prediction and F2 /api/professor/risk endpoints."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.app.core.database import db_session
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test_predictions.db"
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


def test_student_prediction_insufficient_then_ok_and_logged(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    prof_token = _login(client, "PROF001", "ProfPass!123")

    # Initially no results/attendance -> insufficient_data
    res1 = client.get(
        "/api/student/prediction",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert res1.status_code == 200
    assert res1.json()["status"] == "insufficient_data"
    assert res1.json()["predicted_sgpa"] is None

    # Add results via professor
    client.post(
        "/api/results",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "semester": 3,
            "subject_code": "CS301",
            "subject_name": "Algorithms",
            "items": [{"student_id": 1, "internal_marks": 32, "external_marks": 52, "credits": 4}],
        },
    )

    res2 = client.get(
        "/api/student/prediction",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert res2.status_code == 200
    body = res2.json()
    assert body["status"] == "ok"
    assert 0.0 <= body["predicted_sgpa"] <= 10.0
    assert body["is_advisory"] is True
    assert len(body["factors"]) >= 1

    # Verify prediction was logged with model_name and model_version
    with db_session() as conn:
        logged = conn.execute("SELECT * FROM predictions WHERE student_id = 1").fetchall()
        assert len(logged) >= 1
        assert logged[0]["model_name"]
        assert logged[0]["model_version"]


def test_professor_risk_is_class_scoped_and_rbac_enforced(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    prof1_token = _login(client, "PROF001", "ProfPass!123")
    prof2_token = _login(client, "PROF002", "ProfPass!123")

    # Student cannot access professor risk endpoint
    assert (
        client.get(
            "/api/professor/risk",
            headers={"Authorization": f"Bearer {student_token}"},
        ).status_code
        == 403
    )

    # PROF001 teaches CSE Sem 4 Batch A -> sees students
    r1 = client.get(
        "/api/professor/risk",
        headers={"Authorization": f"Bearer {prof1_token}"},
    )
    assert r1.status_code == 200
    assert len(r1.json()["students"]) >= 1

    # PROF002 has no assigned classes -> sees empty list
    r2 = client.get(
        "/api/professor/risk",
        headers={"Authorization": f"Bearer {prof2_token}"},
    )
    assert r2.status_code == 200
    assert r2.json()["students"] == []


def test_what_if_sgpa_simulator_responds_to_higher_inputs(client: TestClient) -> None:
    student_token = _login(client, "2024CSE001", "StudentPass!123")
    low_sim = client.post(
        "/api/student/prediction/simulate",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"attendance_pct": 55.0, "internal_marks_avg": 15.0, "assignment_on_time_rate": 0.4},
    )
    high_sim = client.post(
        "/api/student/prediction/simulate",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"attendance_pct": 95.0, "internal_marks_avg": 38.0, "assignment_on_time_rate": 1.0},
    )
    assert low_sim.status_code == 200
    assert high_sim.status_code == 200
    assert high_sim.json()["predicted_sgpa"] > low_sim.json()["predicted_sgpa"]


def test_rule_fallback_preserves_high_performer_sgpa(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from backend.app.services import prediction_service

    monkeypatch.setattr(prediction_service, "SGPA_MODEL_PATH", tmp_path / "missing.pkl")
    prof_token = _login(client, "PROF001", "ProfPass!123")
    stu_token = _login(client, "2024CSE001", "StudentPass!123")

    client.post(
        "/api/results",
        headers={"Authorization": f"Bearer {prof_token}"},
        json={
            "semester": 3,
            "subject_code": "CS301",
            "subject_name": "Algorithms",
            "items": [{"student_id": 1, "internal_marks": 36, "external_marks": 54, "credits": 4}],
        },
    )
    res = client.get("/api/student/prediction", headers={"Authorization": f"Bearer {stu_token}"})
    assert res.status_code == 200
    assert res.json()["model_name"] == "rule_fallback"
    assert res.json()["predicted_sgpa"] >= 9.0

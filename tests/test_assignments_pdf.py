"""Tests for per-subject seeded assignments and 5-question PDF generation."""

from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from backend.app.core.config import get_settings
from backend.database.seed import seed_database


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Create an isolated TestClient backed by a temporary SQLite database with demo data."""
    db_file = tmp_path / "test_assignments.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-123456")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("SEED_STUDENT_PASSWORD", "StudentPass!123")

    from backend.app.main import create_app

    get_settings.cache_clear()
    seed_database(include_demo_data=True, force_password_change=False)
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def test_every_subject_has_assignment_and_5_question_pdf(client: TestClient) -> None:
    login = client.post(
        "/api/auth/login",
        json={"identifier": "2024CSE001", "password": "StudentPass!123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/assignments", headers=headers)
    assert res.status_code == 200
    items = res.json()
    subject_codes = {item["subject_code"] for item in items}
    assert {"CS401", "CS402", "CS403", "CS404", "CS405L", "CS406L"}.issubset(subject_codes)

    first_id = items[0]["id"]
    pdf_res = client.get(f"/api/assignments/{first_id}/pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"].startswith("application/pdf")
    assert pdf_res.content.startswith(b"%PDF-1.4")
    assert pdf_res.content.rstrip().endswith(b"%%EOF")

    for q_num in range(1, 6):
        assert f"Q{q_num}.".encode("latin-1") in pdf_res.content

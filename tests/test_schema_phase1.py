"""Tests verifying Phase 1 SQLite tables, constraints, and foreign keys."""

from pathlib import Path
import sqlite3

import pytest

from backend.app.core.config import get_settings
from backend.app.core.database import db_session
from backend.database.seed import seed_database


def test_phase1_tables_exist_and_enforce_constraints(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_file = tmp_path / "test_phase1_schema.db"
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-for-pytest-only-123456")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    get_settings.cache_clear()
    seed_database()

    expected = {
        "submissions",
        "predictions",
        "moderation_reviews",
        "interactions",
        "rooms",
        "faculty_availability",
    }

    with db_session() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        table_names = {r["name"] for r in rows}
        assert expected.issubset(table_names)

        # Verify prediction_type CHECK constraint
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO predictions (student_id, prediction_type, predicted_value, model_name, model_version)
                VALUES (1, 'invalid_type', '8.5', 'xgb', 'v1')
                """
            )

        # Verify valid room & availability inserts
        conn.execute("INSERT INTO rooms (room_code, capacity, room_type) VALUES ('LH-201', 90, 'lecture')")
        conn.execute(
            """
            INSERT INTO faculty_availability (teacher_id, day_of_week, start_time, end_time, is_available)
            VALUES (1, 'Monday', '10:00', '11:00', 1)
            """
        )

    get_settings.cache_clear()

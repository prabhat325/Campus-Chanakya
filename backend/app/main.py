"""FastAPI application entrypoint for Campus Chanakya."""

from contextlib import asynccontextmanager
import os
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.admin import router as admin_router
from backend.app.api.announcements import router as announcements_router
from backend.app.api.assignments import router as assignments_router
from backend.app.api.attendance import router as attendance_router
from backend.app.api.auth import router as auth_router
from backend.app.api.clubs import router as clubs_router
from backend.app.api.feed import router as feed_router
from backend.app.api.moderation import router as moderation_router
from backend.app.api.predictions import router as predictions_router
from backend.app.api.recommendations import router as recommendations_router
from backend.app.api.results import router as results_router
from backend.app.api.timetable import admin_timetable_router, router as timetable_router
from backend.app.core.config import get_settings
from backend.database.schema import init_db
from backend.database.seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize SQLite schema on startup (and optionally seed demo data)."""
    init_db()
    if os.getenv("AUTO_SEED_DEMO", "").lower() == "true":
        seed_database(include_demo_data=True, force_password_change=False)
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="2.0.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", tags=["health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth_router)
    app.include_router(timetable_router)
    app.include_router(attendance_router)
    app.include_router(assignments_router)
    app.include_router(announcements_router)
    app.include_router(results_router)
    app.include_router(clubs_router)
    app.include_router(feed_router)
    app.include_router(admin_router)
    app.include_router(predictions_router)
    app.include_router(moderation_router)
    app.include_router(recommendations_router)
    app.include_router(admin_timetable_router)
    return app


app = create_app()

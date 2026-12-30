"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
import os

from dotenv import load_dotenv

# Load .env from repository root if present
ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / ".env")


class Settings:
    """Centralized application settings."""

    def __init__(self) -> None:
        self.app_name: str = "Campus Chanakya API"
        self.secret_key: str = os.getenv("SECRET_KEY", "").strip()
        if not self.secret_key or self.secret_key == "replace-with-a-long-random-secret-key":
            raise RuntimeError(
                "SECRET_KEY environment variable must be set to a secure random value."
            )

        self.algorithm: str = os.getenv("ALGORITHM", "HS256")
        self.access_token_expire_minutes: int = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
        )
        self.database_url: str = os.getenv(
            "DATABASE_URL", f"sqlite:///{ROOT_DIR / 'backend' / 'data' / 'college.db'}"
        )
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
        self.uploads_dir: Path = Path(
            os.getenv("UPLOADS_DIR", str(ROOT_DIR / "uploads"))
        )
        self.cors_origins: list[str] = [
            origin.strip()
            for origin in os.getenv(
                "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
            ).split(",")
            if origin.strip()
        ]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()

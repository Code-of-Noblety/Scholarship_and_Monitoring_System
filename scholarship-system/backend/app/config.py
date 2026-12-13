"""Settings. Values come from environment variables (or a .env file)."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent      # the backend/ folder
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost/scholarship_db",
    )

    # Uploaded documents are kept on disk, outside the public frontend folder.
    UPLOAD_FOLDER = os.environ.get(
        "UPLOAD_FOLDER", str(BASE_DIR / "instance" / "uploads")
    )
    MAX_UPLOAD_BYTES = 2 * 1024 * 1024            # 2 MB per document
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024         # 2 MB x 4 documents + slack

    # The browser UI is served by Flask from the frontend/ folder.
    FRONTEND_DIR = str(BASE_DIR.parent / "frontend")

    # Login cookie: not readable by JavaScript, not sent from other sites.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

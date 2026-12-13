"""Shared test setup: a fresh in-memory database for every test."""

import io
import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.seed import seed_demo_data

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
PDF = b"%PDF-1.4\n" + b"0" * 64


@pytest.fixture()
def app(tmp_path):
    class Config(TestConfig):
        UPLOAD_FOLDER = str(tmp_path / "uploads")

    app = create_app(Config)
    with app.app_context():
        db.create_all()
        seed_demo_data()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, username, password):
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.get_json()
    return client


@pytest.fixture()
def admin(app):
    client = app.test_client()
    return login(client, "admin", "Admin2026!")


@pytest.fixture()
def student(app):
    client = app.test_client()
    return login(client, "student", "Student2026!")


def upload(client, **files):
    """upload(client, file_1=PNG) -> posts multipart with those files."""
    data = {key: (io.BytesIO(content), "scan.png") for key, content in files.items()}
    return client.post("/api/documents", data=data, content_type="multipart/form-data")

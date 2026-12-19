"""Shared pytest fixtures: a fresh seeded in-memory database for every test."""
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from starclass import create_app  # noqa: E402
from starclass.extensions import db  # noqa: E402
from starclass.seed import seed_database  # noqa: E402

STUDENT = ("student@starclass.edu", "Student@123")
TEACHER = ("teacher@starclass.edu", "Teacher@123")
OTHER_TEACHER = ("mei.lin@starclass.edu", "Teacher@123")
OTHER_STUDENT = ("liam.zhang@student.starclass.edu", "Student@123")
ADMIN = ("admin@starclass.edu", "Admin@12345")


@pytest.fixture()
def app():
    application = create_app({
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "TESTING": True,
        "BCRYPT_ROUNDS": 4,
        "JWT_SECRET_KEY": "test-jwt-secret-key-starclass-0123456789-abcdef",
        "SECRET_KEY": "test-flask-secret-key-starclass-0123456789",
    })
    with application.app_context():
        db.create_all()
        seed_database()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def login(client):
    def _login(email, password):
        response = client.post("/api/auth/login", json={"email": email, "password": password})
        assert response.status_code == 200, response.get_json()
        token = response.get_json()["data"]["token"]
        return {"Authorization": f"Bearer {token}"}

    return _login


@pytest.fixture()
def student_headers(login):
    return login(*STUDENT)


@pytest.fixture()
def teacher_headers(login):
    return login(*TEACHER)


@pytest.fixture()
def other_teacher_headers(login):
    return login(*OTHER_TEACHER)


@pytest.fixture()
def other_student_headers(login):
    return login(*OTHER_STUDENT)


@pytest.fixture()
def admin_headers(login):
    return login(*ADMIN)

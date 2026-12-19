"""API tests: registration, login, JWT protection, profile and password changes."""
from starclass.extensions import db
from starclass.models import User


def register(client, email="new.student@student.starclass.edu", password="StrongPass@123", role="student", **extra):
    payload = {"full_name": "New Student", "email": email, "password": password, "role": role}
    payload.update(extra)
    return client.post("/api/auth/register", json=payload)


def test_register_creates_hashed_account_and_returns_token(client, app):
    response = register(client, student_no="SC9999001")
    assert response.status_code == 201
    body = response.get_json()
    assert body["code"] == 0
    assert body["data"]["token"]
    assert body["data"]["user"]["email"] == "new.student@student.starclass.edu"
    assert "password" not in body["data"]["user"]
    with app.app_context():
        user = User.query.filter_by(email="new.student@student.starclass.edu").first()
        assert user is not None
        assert user.password_hash != "StrongPass@123"
        assert user.password_hash.startswith("$2")


def test_register_validation_and_duplicate_email(client):
    assert register(client, email="student@starclass.edu").status_code == 409
    assert register(client, email="not-an-email").status_code == 400
    assert register(client, password="short").status_code == 400
    assert register(client, role="admin").status_code == 400
    assert register(client, email="blank@student.starclass.edu", full_name=" ").status_code == 400


def test_login_success_and_failure(client):
    bad = client.post("/api/auth/login", json={"email": "student@starclass.edu", "password": "WrongPass@123"})
    assert bad.status_code == 401
    assert bad.get_json()["code"] == 40103

    missing = client.post("/api/auth/login", json={"email": "student@starclass.edu", "password": ""})
    assert missing.status_code == 400

    good = client.post("/api/auth/login", json={"email": "STUDENT@starclass.edu", "password": "Student@123"})
    assert good.status_code == 200
    data = good.get_json()["data"]
    assert data["token_type"] == "Bearer"
    assert data["user"]["role"] == "student"


def test_me_requires_valid_bearer_token(client, student_headers):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Basic abc"}).status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.value"}).status_code == 401
    me = client.get("/api/auth/me", headers=student_headers)
    assert me.status_code == 200
    assert me.get_json()["data"]["email"] == "student@starclass.edu"


def test_profile_update_and_password_change(client, student_headers):
    response = client.put(
        "/api/auth/profile",
        headers=student_headers,
        json={"full_name": "Elena P. Petrova", "bio": "Updated bio", "student_no": "SC2026999", "avatar_color": "teal"},
    )
    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["full_name"] == "Elena P. Petrova"
    assert data["avatar_color"] == "teal"

    # Invalid avatar color is rejected.
    assert client.put("/api/auth/profile", headers=student_headers, json={"avatar_color": "neon"}).status_code == 400

    # Wrong current password is rejected, correct one succeeds.
    wrong = client.put("/api/auth/password", headers=student_headers,
                       json={"current_password": "Nope@12345", "new_password": "NewPass@123"})
    assert wrong.status_code == 400
    changed = client.put("/api/auth/password", headers=student_headers,
                         json={"current_password": "Student@123", "new_password": "NewPass@123"})
    assert changed.status_code == 200
    assert client.post("/api/auth/login", json={"email": "student@starclass.edu", "password": "Student@123"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "student@starclass.edu", "password": "NewPass@123"}).status_code == 200


def test_blocked_user_cannot_login_or_use_existing_token(client, admin_headers):
    created = register(client, email="blocked.user@student.starclass.edu", password="Blocked@123").get_json()["data"]
    user_id = created["user"]["id"]
    token = created["token"]
    block = client.put(f"/api/admin/users/{user_id}", headers=admin_headers, json={"status": "blocked"})
    assert block.status_code == 200
    assert block.get_json()["data"]["status"] == "blocked"
    login = client.post("/api/auth/login", json={"email": "blocked.user@student.starclass.edu", "password": "Blocked@123"})
    assert login.status_code == 403
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 403


def test_logout_endpoint_requires_auth(client, student_headers):
    assert client.post("/api/auth/logout").status_code == 401
    assert client.post("/api/auth/logout", headers=student_headers).status_code == 200

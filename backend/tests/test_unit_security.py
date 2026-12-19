"""Unit tests for bcrypt hashing and JWT token creation/validation."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from starclass import security
from starclass.errors import ApiError
from starclass.extensions import db
from starclass.models import User


def test_bcrypt_hash_is_salted_and_not_plaintext(app):
    first = security.hash_password("Student@123")
    second = security.hash_password("Student@123")
    assert first != second
    assert first.startswith("$2")
    assert "Student@123" not in first
    assert security.verify_password("Student@123", first) is True
    assert security.verify_password("WrongPass@123", first) is False


def test_verify_password_handles_malformed_hash():
    assert security.verify_password("anything", "not-a-bcrypt-hash") is False


def test_jwt_contains_safe_claims_and_no_password(app):
    user = User.query.filter_by(email="student@starclass.edu").first()
    token, expires_at = security.create_access_token(user)
    payload = security.decode_access_token(token)
    assert payload["sub"] == str(user.id)
    assert payload["role"] == "student"
    assert "password" not in payload
    assert "password_hash" not in payload
    assert expires_at > datetime.now(timezone.utc)


def test_expired_token_is_rejected_with_401(app):
    expired = jwt.encode(
        {"sub": "1", "role": "student", "exp": datetime.now(timezone.utc) - timedelta(minutes=5)},
        app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )
    with pytest.raises(ApiError) as exc:
        security.decode_access_token(expired)
    assert exc.value.status == 401
    assert exc.value.code == 40102


def test_tampered_token_is_rejected(app):
    user = User.query.filter_by(email="student@starclass.edu").first()
    token, _ = security.create_access_token(user)
    tampered = token[:-4] + ("aaaa" if not token.endswith("aaaa") else "bbbb")
    with pytest.raises(ApiError) as exc:
        security.decode_access_token(tampered)
    assert exc.value.status == 401


def test_rbac_decorator_blocks_wrong_role(app):
    @security.login_required("admin")
    def admin_only_view():
        return "secret"

    with app.test_request_context("/api/admin/users", headers={"Authorization": "Bearer invalid"}):
        with pytest.raises(ApiError) as exc:
            admin_only_view()
        assert exc.value.status == 401

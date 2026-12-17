"""Authentication and profile endpoints."""
from flask import Blueprint, g

from ..responses import json_body, success
from ..security import login_required
from ..serializers import serialize_user
from ..services import AuthService
from ..config import Config

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = json_body()
    user, token = AuthService.register(data)
    return success(
        {"token": token, "token_type": "Bearer", "user": serialize_user(user)},
        "Account created successfully. Welcome to StarClass!",
        201,
    )


@auth_bp.post("/login")
def login():
    data = json_body()
    user, token, _expires_at = AuthService.login(data)
    return success(
        {"token": token, "token_type": "Bearer", "user": serialize_user(user)},
        "Logged in successfully.",
    )


@auth_bp.post("/logout")
@login_required()
def logout():
    # JWTs are stateless; the client discards the token. Endpoint provided for audit/UX symmetry.
    return success(None, "Logged out successfully.")


@auth_bp.get("/me")
@login_required()
def me():
    return success(serialize_user(g.current_user))


@auth_bp.put("/profile")
@login_required()
def update_profile():
    user = AuthService.update_profile(g.current_user, json_body())
    return success(serialize_user(user), "Profile updated successfully.")


@auth_bp.put("/password")
@login_required()
def change_password():
    AuthService.change_password(g.current_user, json_body())
    return success(None, "Password changed successfully.")

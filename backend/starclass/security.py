"""Password hashing (bcrypt), JWT issuing/validation and RBAC decorators."""
from datetime import datetime, timedelta, timezone
from functools import wraps

import bcrypt
import jwt
from flask import current_app, g, request

from .errors import ApiError
from .extensions import db
from .models import User


def hash_password(password):
    """Hash a plaintext password with bcrypt using a unique per-password salt."""
    rounds = int(current_app.config.get("BCRYPT_ROUNDS", 12)) if current_app else 12
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=rounds)).decode("utf-8")


def verify_password(password, password_hash):
    """Verify a password against a stored bcrypt hash without leaking errors."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(user):
    """Create a signed HS256 JWT containing only non-sensitive claims."""
    now = datetime.now(timezone.utc)
    hours = int(current_app.config.get("JWT_EXPIRES_HOURS", 24))
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "name": user.full_name,
        "iat": now,
        "exp": now + timedelta(hours=hours),
    }
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config.get("JWT_ALGORITHM", "HS256"),
    )
    return token, now + timedelta(hours=hours)


def decode_access_token(token):
    """Decode and validate a JWT, raising 401 ApiErrors for invalid/expired tokens."""
    try:
        return jwt.decode(
            token,
            current_app.config["JWT_SECRET_KEY"],
            algorithms=[current_app.config.get("JWT_ALGORITHM", "HS256")],
        )
    except jwt.ExpiredSignatureError:
        raise ApiError("Your session has expired. Please log in again.", 401, 40102)
    except jwt.InvalidTokenError:
        raise ApiError("Invalid authentication token.", 401, 40101)


def extract_bearer_token():
    header = request.headers.get("Authorization", "")
    if not header:
        raise ApiError("Authentication required. Please log in.", 401, 40101)
    parts = header.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise ApiError("Invalid authorization header.", 401, 40101)
    return parts[1].strip()


def get_current_user():
    """Resolve and return the active user for the current request (or raise 401/403)."""
    payload = decode_access_token(extract_bearer_token())
    subject = payload.get("sub")
    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        raise ApiError("Invalid authentication token.", 401, 40101)
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("Account no longer exists.", 401, 40101)
    if user.status == "blocked":
        raise ApiError("Your account has been blocked. Please contact the administrator.", 403, 40302)
    return user


def login_required(*roles):
    """Protect a route with JWT authentication and optional role-based access control."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if roles and user.role not in roles:
                raise ApiError("You do not have permission to perform this action.", 403, 40301)
            g.current_user = user
            return view(*args, **kwargs)

        return wrapper

    return decorator


def is_admin(user):
    return user is not None and user.role == "admin"


def is_teacher(user):
    return user is not None and user.role == "teacher"


def is_student(user):
    return user is not None and user.role == "student"


def ensure_owner_or_admin(user, owner_id, resource="resource"):
    """Raise 403 unless the user is an administrator or owns the resource."""
    if user.role == "admin" or owner_id == user.id:
        return
    raise ApiError(f"You do not have permission to modify this {resource}.", 403, 40301)

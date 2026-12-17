"""Authentication and personal profile business logic."""
from ..errors import ApiError
from ..extensions import db
from ..models import User
from ..repositories import UserRepository
from ..security import create_access_token, hash_password, verify_password
from ..utils import (
    AVATAR_COLORS,
    choice,
    optional_text,
    required_text,
    validate_email,
    validate_password,
)
from .common import record_audit


def _avatar_for(email):
    return AVATAR_COLORS[sum(ord(char) for char in email) % len(AVATAR_COLORS)]


class AuthService:
    @staticmethod
    def register(data):
        full_name = required_text(data, "full_name", "Full name", 2, 80)
        email = validate_email(data.get("email"))
        password = validate_password(data.get("password"))
        role = choice(data.get("role", "student"), ("student", "teacher"), "role", "Role")

        student_no = optional_text(data, "student_no", "Student number", 40) or None
        if role == "teacher":
            student_no = None
        if UserRepository.get_by_email(email):
            raise ApiError("An account with this email already exists.", 409, 40901)
        if student_no and UserRepository.get_by_student_no(student_no):
            raise ApiError("This student number is already registered.", 409, 40902)

        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role=role,
            status="active",
            student_no=student_no,
            avatar_color=_avatar_for(email),
        )
        UserRepository.add(user)
        db.session.flush()
        record_audit(user, "user.registered", "user", user.id, f"{role.title()} account created: {email}")
        db.session.commit()
        token, _ = create_access_token(user)
        return user, token

    @staticmethod
    def login(data):
        email = data.get("email")
        password = data.get("password")
        if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:
            raise ApiError("Email and password are required.", 400)
        email = email.strip().lower()
        user = UserRepository.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise ApiError("Invalid email or password.", 401, 40103)
        if user.status == "blocked":
            raise ApiError("Your account has been blocked. Please contact the administrator.", 403, 40302)
        token, expires_at = create_access_token(user)
        return user, token, expires_at

    @staticmethod
    def update_profile(user, data):
        if "full_name" in data:
            user.full_name = required_text(data, "full_name", "Full name", 2, 80)
        if "student_no" in data and user.role == "student":
            student_no = optional_text(data, "student_no", "Student number", 40) or None
            if student_no:
                existing = UserRepository.get_by_student_no(student_no)
                if existing and existing.id != user.id:
                    raise ApiError("This student number is already registered.", 409, 40902)
            user.student_no = student_no
        if "bio" in data:
            user.bio = optional_text(data, "bio", "Bio", 300)
        if "avatar_color" in data and data["avatar_color"]:
            user.avatar_color = choice(data["avatar_color"], AVATAR_COLORS, "avatar_color", "Avatar color")
        db.session.commit()
        return user

    @staticmethod
    def change_password(user, data):
        current_password = data.get("current_password")
        new_password = data.get("new_password")
        if not isinstance(current_password, str) or not current_password:
            raise ApiError("Current password is required.", 400)
        if not verify_password(current_password, user.password_hash):
            raise ApiError("Current password is incorrect.", 400, 40002)
        new_password = validate_password(new_password, "New password")
        if current_password == new_password:
            raise ApiError("New password must be different from the current password.", 400)
        user.password_hash = hash_password(new_password)
        record_audit(user, "user.password_changed", "user", user.id, "Password updated by account owner")
        db.session.commit()
        return user

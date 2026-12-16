"""Reusable validation helpers for dates, strings and credentials."""
import re
from datetime import datetime, timezone

from .errors import ApiError

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

QUESTION_TYPES = ("single_choice", "multiple_choice", "true_false", "short_answer")
DIFFICULTIES = ("easy", "medium", "hard")
QUESTION_TYPE_LABELS = {
    "single_choice": "Single Choice",
    "multiple_choice": "Multiple Choice",
    "true_false": "True / False",
    "short_answer": "Short Answer",
}
COURSE_CATEGORIES = (
    "Computer Science",
    "Data Science",
    "Mathematics",
    "Language",
    "Business",
    "Engineering",
    "General",
)
COVER_COLORS = ("indigo", "violet", "teal", "amber", "rose", "blue", "emerald", "slate")
COURSE_STATUSES = ("draft", "published", "archived")
EXAM_STATUSES = ("draft", "published", "closed")
LIVE_STATUSES = ("scheduled", "live", "ended")
USER_ROLES = ("student", "teacher", "admin")
USER_STATUSES = ("active", "blocked")
AVATAR_COLORS = ("indigo", "violet", "teal", "amber", "rose", "blue", "emerald", "slate")
LIVE_MESSAGE_TYPES = ("chat", "question", "answer")


def utcnow():
    """Return the current UTC time as a naive datetime (stored consistently in SQLite)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def parse_datetime(value, field="datetime", required=True):
    """Parse an ISO-8601 string (with Z/offset or naive UTC) into naive UTC datetime."""
    if value is None or value == "":
        if required:
            raise ApiError(f"{field} is required.", 400)
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        raw = str(value).strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(raw)
        except ValueError:
            raise ApiError(f"{field} must be a valid ISO-8601 date/time.", 400)
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def to_iso(dt):
    """Serialize a naive UTC datetime as an ISO string ending with Z."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.isoformat(timespec="seconds").replace("+00:00", "Z")


def is_valid_email(email):
    return isinstance(email, str) and bool(EMAIL_RE.match(email.strip()))


def validate_email(email, field="email"):
    if not isinstance(email, str) or not is_valid_email(email):
        raise ApiError(f"A valid {field} address is required.", 400)
    email = email.strip().lower()
    if len(email) > 120:
        raise ApiError(f"{field} is too long.", 400)
    return email


def validate_password(password, field="password"):
    if not isinstance(password, str) or not password:
        raise ApiError(f"{field} is required.", 400)
    if len(password) < 8:
        raise ApiError(f"{field} must be at least 8 characters long.", 400)
    if len(password.encode("utf-8")) > 72:
        raise ApiError(f"{field} must not exceed 72 bytes.", 400)
    return password


def required_text(data, field, label=None, min_len=1, max_len=5000):
    label = label or field.replace("_", " ").capitalize()
    value = data.get(field)
    if value is None or not isinstance(value, str) or not value.strip():
        raise ApiError(f"{label} is required.", 400)
    value = value.strip()
    if len(value) < min_len:
        raise ApiError(f"{label} must be at least {min_len} characters long.", 400)
    if len(value) > max_len:
        raise ApiError(f"{label} must not exceed {max_len} characters.", 400)
    return value


def optional_text(data, field, label=None, max_len=5000, default=""):
    label = label or field.replace("_", " ").capitalize()
    value = data.get(field, default)
    if value is None:
        return default
    if not isinstance(value, str):
        raise ApiError(f"{label} must be text.", 400)
    value = value.strip()
    if len(value) > max_len:
        raise ApiError(f"{label} must not exceed {max_len} characters.", 400)
    return value


def choice(value, options, field, label=None):
    label = label or field.replace("_", " ").capitalize()
    if value not in options:
        raise ApiError(f"{label} must be one of: {', '.join(options)}.", 400)
    return value


def parse_int(value, field, min_value=None, max_value=None):
    label = field.replace("_", " ").capitalize()
    if value is None or isinstance(value, bool):
        raise ApiError(f"{label} must be an integer.", 400)
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ApiError(f"{label} must be an integer.", 400)
    if isinstance(value, float) and not value.is_integer():
        raise ApiError(f"{label} must be an integer.", 400)
    if min_value is not None and number < min_value:
        raise ApiError(f"{label} must be at least {min_value}.", 400)
    if max_value is not None and number > max_value:
        raise ApiError(f"{label} must not exceed {max_value}.", 400)
    return number


def parse_bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes", "on")
    return bool(value)

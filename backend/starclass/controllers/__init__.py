"""Controller layer exports (Flask blueprints)."""
from .admin_controller import admin_bp
from .auth_controller import auth_bp
from .courses_controller import courses_bp
from .exams_controller import exams_bp
from .live_controller import live_bp
from .public_controller import public_bp
from .questions_controller import questions_bp

ALL_BLUEPRINTS = (
    auth_bp,
    courses_bp,
    questions_bp,
    exams_bp,
    live_bp,
    admin_bp,
    public_bp,
)

__all__ = ["ALL_BLUEPRINTS"]

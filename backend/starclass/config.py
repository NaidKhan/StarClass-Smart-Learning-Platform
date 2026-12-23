"""Application configuration objects for StarClass backend."""
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"
DEFAULT_DB_PATH = INSTANCE_DIR / "starclass.db"

# Load optional local environment overrides from backend/.env (see backend/.env.example).
load_dotenv(BASE_DIR / ".env")


LAN_ORIGIN_PATTERN = (
    r"http://(?:10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+"
    r"|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+):(?:5173|4173)"
)


class Config:
    """Default runtime configuration (overridable through environment variables)."""

    SECRET_KEY = os.getenv("SECRET_KEY", "starclass-dev-secret-change-in-production")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "starclass-jwt-secret-change-in-production")
    JWT_EXPIRES_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "24"))
    JWT_ALGORITHM = "HS256"

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    JSON_SORT_KEYS = False
    PROPAGATE_EXCEPTIONS = False

    # CORS origins allowed to call the REST API. Comma separated list or "*".
    # Localhost + private LAN addresses so phones/laptops on the same Wi-Fi can connect.
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173,"
        + LAN_ORIGIN_PATTERN,
    )

    BCRYPT_ROUNDS = int(os.getenv("BCRYPT_ROUNDS", "10"))

    @property
    def cors_origin_list(self):
        raw = self.CORS_ORIGINS.strip()
        if raw == "*":
            return "*"
        return [item.strip() for item in raw.split(",") if item.strip()]


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    BCRYPT_ROUNDS = 4
    JWT_SECRET_KEY = "test-jwt-secret"
    SECRET_KEY = "test-secret"


def build_config(overrides=None):
    """Return the base config dictionary merged with optional overrides."""
    config = {
        key: getattr(Config, key)
        for key in dir(Config)
        if key.isupper()
    }
    config["JWT_ACCESS_EXPIRES"] = timedelta(hours=Config.JWT_EXPIRES_HOURS)
    if overrides:
        config.update(overrides)
    return config

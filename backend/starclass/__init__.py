"""Flask application factory for the StarClass REST API."""
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import event
from sqlalchemy.engine import Engine

from .config import build_config
from .controllers import ALL_BLUEPRINTS
from .docs import register_docs
from .errors import register_error_handlers
from .extensions import db


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    """SQLite does not enforce foreign keys unless PRAGMA foreign_keys=ON is set per connection."""
    if dbapi_connection.__class__.__module__.startswith("sqlite3"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def _cors_origins(raw):
    raw = (raw or "*").strip()
    if raw == "*":
        return "*"
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def create_app(config_overrides=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    config = build_config(config_overrides)
    app.config.from_mapping(config)
    app.json.sort_keys = False

    db_uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if db_uri.startswith("sqlite:///") and db_uri != "sqlite:///:memory:":
        db_path = Path(db_uri.replace("sqlite:///", "", 1))
        if not db_path.is_absolute():
            db_path = Path(app.root_path).parent / db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path.as_posix()}"

    db.init_app(app)
    CORS(
        app,
        resources={r"/api/*": {"origins": _cors_origins(app.config.get("CORS_ORIGINS", "*"))}},
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        expose_headers=["Content-Type"],
        max_age=86400,
    )
    register_error_handlers(app)

    for blueprint in ALL_BLUEPRINTS:
        app.register_blueprint(blueprint)

    register_docs(app)

    @app.get("/")
    def api_index():
        return jsonify({
            "code": 0,
            "message": "StarClass API is running.",
            "data": {
                "service": "StarClass Learning Platform API",
                "version": "1.1.0",
                "docs": "/api/docs/",
                "health": "/api/health",
            },
        })

    return app

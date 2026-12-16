"""Custom API exception and global Flask error handlers."""
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from .extensions import db


class ApiError(Exception):
    """Application level error rendered as the unified JSON error envelope."""

    def __init__(self, message, status=400, code=None, data=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code if code is not None else status * 100 + 1
        self.data = data


def error_payload(code, message, data=None):
    return {"code": code, "message": message, "data": data}


def register_error_handlers(app):
    """Register global handlers that always return the unified envelope."""

    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return error_payload(error.code, error.message, error.data), error.status

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        db.session.rollback()
        app.logger.warning("Database integrity error: %s", error.orig)
        return error_payload(40901, "The request conflicts with existing data.", None), 409

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        db.session.rollback()
        app.logger.exception("Database error: %s", error)
        return error_payload(50001, "A database error occurred. Please try again.", None), 500

    @app.errorhandler(404)
    def handle_not_found(error):
        return error_payload(40401, "The requested resource was not found.", None), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return error_payload(40501, "The HTTP method is not allowed for this resource.", None), 405

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        status = error.code or 500
        message = error.description or "Request failed."
        return error_payload(status * 100 + 1, message, None), status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        db.session.rollback()
        app.logger.exception("Unhandled exception: %s", error)
        return error_payload(50001, "An unexpected server error occurred.", None), 500

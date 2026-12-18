"""Administrator-only endpoints for users, audit logs and reports."""
from flask import Blueprint, g, request

from ..responses import json_body, success
from ..security import login_required
from ..services import AdminService

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/users")
@login_required("admin")
def list_users():
    return success(AdminService.list_users(request.args))


@admin_bp.post("/users")
@login_required("admin")
def create_user():
    return success(AdminService.create_user(g.current_user, json_body()), "User created successfully.", 201)


@admin_bp.get("/users/<int:user_id>")
@login_required("admin")
def get_user(user_id):
    return success(AdminService.get_user(user_id))


@admin_bp.put("/users/<int:user_id>")
@login_required("admin")
def update_user(user_id):
    return success(AdminService.update_user(g.current_user, user_id, json_body()), "User updated successfully.")


@admin_bp.delete("/users/<int:user_id>")
@login_required("admin")
def delete_user(user_id):
    AdminService.delete_user(g.current_user, user_id)
    return success(None, "User deleted successfully.")


@admin_bp.get("/audit-logs")
@login_required("admin")
def list_audit_logs():
    return success(AdminService.list_audit_logs(request.args))


@admin_bp.get("/reports")
@login_required("admin")
def reports():
    return success(AdminService.reports())

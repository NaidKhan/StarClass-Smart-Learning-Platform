"""Public, metadata, dashboard and notification endpoints."""
from flask import Blueprint, g

from ..responses import success
from ..security import login_required
from ..services import DashboardService, PublicService

public_bp = Blueprint("public", __name__, url_prefix="/api")


@public_bp.get("/health")
def health():
    return success({"status": "ok", "service": "StarClass API", "version": "1.0.0"})


@public_bp.get("/public/overview")
def public_overview():
    return success(PublicService.overview())


@public_bp.get("/meta")
@login_required()
def meta():
    return success(PublicService.meta(g.current_user))


@public_bp.get("/dashboard")
@login_required()
def dashboard():
    return success(DashboardService.get_dashboard(g.current_user))


@public_bp.get("/notifications")
@login_required()
def notifications():
    return success(DashboardService.notifications(g.current_user))

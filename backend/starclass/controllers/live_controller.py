"""Live session scheduling, hosting and chat endpoints."""
from flask import Blueprint, g, request

from ..responses import json_body, success
from ..security import login_required
from ..services import LiveService

live_bp = Blueprint("live", __name__, url_prefix="/api")


@live_bp.get("/live-sessions")
@login_required()
def list_sessions():
    return success(LiveService.list_sessions(g.current_user, request.args))


@live_bp.post("/live-sessions")
@login_required("teacher", "admin")
def create_session():
    return success(LiveService.create_session(g.current_user, json_body()),
                   "Live session scheduled successfully.", 201)


@live_bp.get("/live-sessions/<int:session_id>")
@login_required()
def get_session(session_id):
    return success(LiveService.get_session(g.current_user, session_id))


@live_bp.put("/live-sessions/<int:session_id>")
@login_required("teacher", "admin")
def update_session(session_id):
    return success(LiveService.update_session(g.current_user, session_id, json_body()),
                   "Live session updated successfully.")


@live_bp.delete("/live-sessions/<int:session_id>")
@login_required("teacher", "admin")
def delete_session(session_id):
    LiveService.delete_session(g.current_user, session_id)
    return success(None, "Live session deleted successfully.")


@live_bp.post("/live-sessions/<int:session_id>/start")
@login_required("teacher", "admin")
def start_session(session_id):
    return success(LiveService.start_session(g.current_user, session_id), "Live session started.")


@live_bp.post("/live-sessions/<int:session_id>/end")
@login_required("teacher", "admin")
def end_session(session_id):
    return success(LiveService.end_session(g.current_user, session_id), "Live session ended.")


@live_bp.get("/live-sessions/<int:session_id>/messages")
@login_required()
def list_messages(session_id):
    after_id = request.args.get("after_id", 0)
    return success(LiveService.list_messages(g.current_user, session_id, after_id))


@live_bp.post("/live-sessions/<int:session_id>/messages")
@login_required()
def post_message(session_id):
    return success(
        LiveService.post_message(g.current_user, session_id, json_body()),
        "Message sent.", 201,
    )

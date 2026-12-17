"""Question bank endpoints."""
from flask import Blueprint, g, request

from ..responses import json_body, success
from ..security import login_required
from ..services import QuestionService

questions_bp = Blueprint("questions", __name__, url_prefix="/api")


@questions_bp.get("/questions")
@login_required("teacher", "admin")
def list_questions():
    return success(QuestionService.list_questions(g.current_user, request.args))


@questions_bp.post("/questions")
@login_required("teacher", "admin")
def create_question():
    return success(QuestionService.create_question(g.current_user, json_body()), "Question created successfully.", 201)


@questions_bp.get("/questions/<int:question_id>")
@login_required("teacher", "admin")
def get_question(question_id):
    return success(QuestionService.get_question(g.current_user, question_id))


@questions_bp.put("/questions/<int:question_id>")
@login_required("teacher", "admin")
def update_question(question_id):
    return success(QuestionService.update_question(g.current_user, question_id, json_body()),
                   "Question updated successfully.")


@questions_bp.delete("/questions/<int:question_id>")
@login_required("teacher", "admin")
def delete_question(question_id):
    QuestionService.delete_question(g.current_user, question_id)
    return success(None, "Question deleted successfully.")

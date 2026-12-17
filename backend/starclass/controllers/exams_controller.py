"""Exam management, delivery, submission and grading endpoints."""
from flask import Blueprint, g, request

from ..responses import json_body, success
from ..security import login_required
from ..services import ExamService

exams_bp = Blueprint("exams", __name__, url_prefix="/api")


@exams_bp.get("/exams")
@login_required()
def list_exams():
    return success(ExamService.list_exams(g.current_user, request.args))


@exams_bp.post("/exams")
@login_required("teacher", "admin")
def create_exam():
    return success(ExamService.create_exam(g.current_user, json_body()), "Exam created successfully.", 201)


@exams_bp.get("/exams/<int:exam_id>")
@login_required()
def get_exam(exam_id):
    return success(ExamService.get_exam(g.current_user, exam_id))


@exams_bp.put("/exams/<int:exam_id>")
@login_required("teacher", "admin")
def update_exam(exam_id):
    return success(ExamService.update_exam(g.current_user, exam_id, json_body()), "Exam updated successfully.")


@exams_bp.delete("/exams/<int:exam_id>")
@login_required("teacher", "admin")
def delete_exam(exam_id):
    ExamService.delete_exam(g.current_user, exam_id)
    return success(None, "Exam deleted successfully.")


@exams_bp.post("/exams/<int:exam_id>/questions")
@login_required("teacher", "admin")
def add_exam_question(exam_id):
    return success(ExamService.add_question(g.current_user, exam_id, json_body()),
                   "Question added to exam.", 201)


@exams_bp.put("/exams/<int:exam_id>/questions/<int:exam_question_id>")
@login_required("teacher", "admin")
def update_exam_question(exam_id, exam_question_id):
    return success(
        ExamService.update_exam_question(g.current_user, exam_id, exam_question_id, json_body()),
        "Exam question updated successfully.",
    )


@exams_bp.delete("/exams/<int:exam_id>/questions/<int:question_id>")
@login_required("teacher", "admin")
def remove_exam_question(exam_id, question_id):
    return success(ExamService.remove_question(g.current_user, exam_id, question_id),
                   "Question removed from exam.")


@exams_bp.post("/exams/<int:exam_id>/publish")
@login_required("teacher", "admin")
def publish_exam(exam_id):
    return success(ExamService.publish_exam(g.current_user, exam_id), "Exam published successfully.")


@exams_bp.post("/exams/<int:exam_id>/close")
@login_required("teacher", "admin")
def close_exam(exam_id):
    return success(ExamService.close_exam(g.current_user, exam_id), "Exam closed successfully.")


@exams_bp.post("/exams/<int:exam_id>/start")
@login_required("student")
def start_exam(exam_id):
    return success(ExamService.start_exam(g.current_user, exam_id), "Exam started. Good luck!")


@exams_bp.post("/exams/<int:exam_id>/submit")
@login_required("student")
def submit_exam(exam_id):
    return success(ExamService.submit_exam(g.current_user, exam_id, json_body()), "Exam submitted successfully.")


@exams_bp.get("/exams/<int:exam_id>/attempts")
@login_required("teacher", "admin")
def list_exam_attempts(exam_id):
    return success(ExamService.list_exam_attempts(g.current_user, exam_id))


@exams_bp.get("/attempts/my")
@login_required("student")
def list_my_attempts():
    return success(ExamService.list_my_attempts(g.current_user))


@exams_bp.get("/attempts/<int:attempt_id>")
@login_required()
def get_attempt(attempt_id):
    return success(ExamService.get_attempt(g.current_user, attempt_id))


@exams_bp.put("/attempts/<int:attempt_id>/grade")
@login_required("teacher", "admin")
def grade_attempt(attempt_id):
    return success(ExamService.grade_attempt(g.current_user, attempt_id, json_body()),
                   "Attempt graded successfully.")

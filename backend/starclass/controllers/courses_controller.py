"""Course, enrollment, chapter, announcement and discussion endpoints."""
from flask import Blueprint, g, request

from ..responses import json_body, success
from ..security import login_required
from ..services import CourseService

courses_bp = Blueprint("courses", __name__, url_prefix="/api")


# ---- Courses ---------------------------------------------------------
@courses_bp.get("/courses")
@login_required()
def list_courses():
    return success(CourseService.list_courses(g.current_user, request.args))


@courses_bp.post("/courses")
@login_required("teacher", "admin")
def create_course():
    return success(CourseService.create_course(g.current_user, json_body()), "Course created successfully.", 201)


@courses_bp.get("/courses/<int:course_id>")
@login_required()
def get_course(course_id):
    return success(CourseService.get_course(g.current_user, course_id))


@courses_bp.put("/courses/<int:course_id>")
@login_required("teacher", "admin")
def update_course(course_id):
    return success(CourseService.update_course(g.current_user, course_id, json_body()), "Course updated successfully.")


@courses_bp.delete("/courses/<int:course_id>")
@login_required("teacher", "admin")
def delete_course(course_id):
    CourseService.delete_course(g.current_user, course_id)
    return success(None, "Course deleted successfully.")


# ---- Enrollment ------------------------------------------------------
@courses_bp.post("/courses/<int:course_id>/enroll")
@login_required("student")
def enroll_course(course_id):
    return success(CourseService.enroll(g.current_user, course_id), "Enrolled in course successfully.", 201)


@courses_bp.delete("/courses/<int:course_id>/enroll")
@login_required("student")
def unenroll_course(course_id):
    CourseService.unenroll(g.current_user, course_id)
    return success(None, "You have left the course.")


@courses_bp.get("/courses/<int:course_id>/students")
@login_required("teacher", "admin")
def list_course_students(course_id):
    return success(CourseService.list_students(g.current_user, course_id))


@courses_bp.delete("/courses/<int:course_id>/students/<int:student_id>")
@login_required("teacher", "admin")
def remove_course_student(course_id, student_id):
    CourseService.remove_student(g.current_user, course_id, student_id)
    return success(None, "Student removed from the course.")


# ---- Chapters --------------------------------------------------------
@courses_bp.get("/courses/<int:course_id>/chapters")
@login_required()
def list_chapters(course_id):
    return success(CourseService.list_chapters(g.current_user, course_id))


@courses_bp.post("/courses/<int:course_id>/chapters")
@login_required("teacher", "admin")
def create_chapter(course_id):
    return success(CourseService.create_chapter(g.current_user, course_id, json_body()), "Chapter created successfully.", 201)


@courses_bp.put("/chapters/<int:chapter_id>")
@login_required("teacher", "admin")
def update_chapter(chapter_id):
    return success(CourseService.update_chapter(g.current_user, chapter_id, json_body()), "Chapter updated successfully.")


@courses_bp.delete("/chapters/<int:chapter_id>")
@login_required("teacher", "admin")
def delete_chapter(chapter_id):
    CourseService.delete_chapter(g.current_user, chapter_id)
    return success(None, "Chapter deleted successfully.")


# ---- Announcements ---------------------------------------------------
@courses_bp.get("/courses/<int:course_id>/announcements")
@login_required()
def list_announcements(course_id):
    return success(CourseService.list_announcements(g.current_user, course_id))


@courses_bp.post("/courses/<int:course_id>/announcements")
@login_required("teacher", "admin")
def create_announcement(course_id):
    return success(CourseService.create_announcement(g.current_user, course_id, json_body()),
                   "Announcement posted successfully.", 201)


@courses_bp.put("/announcements/<int:announcement_id>")
@login_required("teacher", "admin")
def update_announcement(announcement_id):
    return success(CourseService.update_announcement(g.current_user, announcement_id, json_body()),
                   "Announcement updated successfully.")


@courses_bp.delete("/announcements/<int:announcement_id>")
@login_required("teacher", "admin")
def delete_announcement(announcement_id):
    CourseService.delete_announcement(g.current_user, announcement_id)
    return success(None, "Announcement deleted successfully.")


# ---- Discussions -----------------------------------------------------
@courses_bp.get("/courses/<int:course_id>/discussions")
@login_required()
def list_discussions(course_id):
    return success(CourseService.list_discussions(g.current_user, course_id))


@courses_bp.post("/courses/<int:course_id>/discussions")
@login_required()
def create_discussion(course_id):
    return success(CourseService.create_discussion(g.current_user, course_id, json_body()),
                   "Discussion posted successfully.", 201)


@courses_bp.delete("/discussions/<int:discussion_id>")
@login_required()
def delete_discussion(discussion_id):
    CourseService.delete_discussion(g.current_user, discussion_id)
    return success(None, "Discussion deleted successfully.")


@courses_bp.post("/discussions/<int:discussion_id>/replies")
@login_required()
def create_reply(discussion_id):
    return success(CourseService.create_reply(g.current_user, discussion_id, json_body()),
                   "Reply posted successfully.", 201)


@courses_bp.delete("/discussion-replies/<int:reply_id>")
@login_required()
def delete_reply(reply_id):
    return success(CourseService.delete_reply(g.current_user, reply_id), "Reply deleted successfully.")

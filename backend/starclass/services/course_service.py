"""Course, enrollment, chapter, announcement and discussion business logic."""
import re
from pathlib import Path

from ..errors import ApiError
from ..extensions import db
from ..models import (
    Announcement,
    Chapter,
    Course,
    Discussion,
    DiscussionReply,
    Enrollment,
)
from ..repositories import CourseRepository, ExamRepository, UserRepository
from ..serializers import (
    request_phase,
    serialize_announcement,
    serialize_chapter,
    serialize_course_summary,
    serialize_discussion,
    serialize_exam_summary,
    serialize_live_session,
    serialize_reply,
)
from ..utils import (
    COURSE_CATEGORIES,
    COURSE_STATUSES,
    COVER_COLORS,
    choice,
    optional_text,
    parse_bool,
    parse_int,
    required_text,
    utcnow,
)
from .common import record_audit

CODE_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-]{1,23}$")
MATERIAL_FILE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{1,120}\.(pptx|pdf)$")
MATERIALS_DIR = Path(__file__).resolve().parents[3] / "frontend" / "public" / "course_materials"


def _is_safe_material_file(name):
    if not MATERIAL_FILE_RE.match(name):
        return False
    return (MATERIALS_DIR / name).is_file()


def _is_owner_or_admin(user, course):
    return user.role == "admin" or (user.role == "teacher" and course.teacher_id == user.id)


def ensure_can_view(user, course):
    if user.role == "admin" or course.teacher_id == user.id:
        return
    if course.status == "published":
        return
    if user.role == "student" and CourseRepository.get_enrollment(course.id, user.id):
        return
    raise ApiError("You do not have permission to view this course.", 403, 40301)


def ensure_participant(user, course):
    """Owner teacher, admin, or an enrolled student may participate in course activities."""
    if user.role == "admin" or course.teacher_id == user.id:
        return
    if user.role == "student" and CourseRepository.get_enrollment(course.id, user.id):
        return
    raise ApiError("Enroll in this course to access this content.", 403, 40301)


def course_progress(course, user):
    published_exams = [exam for exam in course.exams if exam.status in ("published", "closed")]
    taken = 0
    if user.role == "student":
        for exam in published_exams:
            attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
            if attempt and attempt.status != "in_progress":
                taken += 1
    total = len(published_exams)
    return {
        "exams_taken": taken,
        "exams_total": total,
        "progress": round((taken / total) * 100) if total else 0,
    }


def _extra_for(user, course):
    enrollment = None
    if user.role == "student":
        enrollment = CourseRepository.get_enrollment(course.id, user.id)
    extra = {
        "is_enrolled": enrollment is not None,
        "can_manage": _is_owner_or_admin(user, course),
        "progress": course_progress(course, user),
    }
    if enrollment is not None:
        extra["enrolled_at"] = enrollment.enrolled_at.isoformat() + "Z"
    return extra


def _get_course_or_404(course_id):
    course = CourseRepository.get(course_id)
    if course is None:
        raise ApiError("Course not found.", 404, 40402)
    return course


def _validate_code(code, current_id=None):
    code = code.strip().upper()
    if not CODE_RE.match(code):
        raise ApiError("Course code must be 2-24 characters using letters, numbers or hyphens.", 400)
    existing = CourseRepository.get_by_code(code)
    if existing and existing.id != current_id:
        raise ApiError("A course with this code already exists.", 409, 40903)
    return code


class CourseService:
    @staticmethod
    def list_courses(user, args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=12)
        search = (args.get("search") or "").strip()
        category = (args.get("category") or "").strip()
        status = (args.get("status") or "").strip()
        enrolled = parse_bool(args.get("enrolled"), False)
        mine = parse_bool(args.get("mine"), False)

        if category and category not in COURSE_CATEGORIES:
            raise ApiError("Invalid category filter.", 400)
        if status and status not in COURSE_STATUSES:
            raise ApiError("Invalid status filter.", 400)

        student_id = None
        teacher_id = None
        if user.role == "student":
            status = "published" if not enrolled else ""
            if enrolled:
                student_id = user.id
            else:
                status = "published"
        elif user.role == "teacher":
            if mine or not parse_bool(args.get("all"), False):
                teacher_id = user.id
                if not status and not enrolled:
                    # Teachers see all of their own courses (including drafts) by default.
                    pass
        else:  # admin
            if mine:
                teacher_id = user.id

        courses, total = CourseRepository.paginate(
            search=search,
            category=category,
            status=status,
            teacher_id=teacher_id,
            student_id=student_id,
            page=page,
            per_page=per_page,
        )
        items = [serialize_course_summary(course, _extra_for(user, course)) for course in courses]
        return {"items": items, "total": total, "page": page, "per_page": per_page,
                "pages": (total + per_page - 1) // per_page if per_page else 0}

    @staticmethod
    def get_course(user, course_id):
        course = _get_course_or_404(course_id)
        ensure_can_view(user, course)
        data = serialize_course_summary(course, _extra_for(user, course))

        participant = user.role == "admin" or course.teacher_id == user.id or (
            user.role == "student" and CourseRepository.get_enrollment(course.id, user.id) is not None
        )
        can_manage = _is_owner_or_admin(user, course)
        now = utcnow()

        data["chapters"] = [serialize_chapter(chapter) for chapter in course.chapters]
        data["announcements"] = [
            serialize_announcement(item)
            for item in sorted(course.announcements, key=lambda a: a.created_at, reverse=True)
        ]
        data["teacher_profile"] = {
            "id": course.teacher.id,
            "full_name": course.teacher.full_name,
            "email": course.teacher.email,
            "bio": course.teacher.bio or "",
            "avatar_color": course.teacher.avatar_color,
            "courses_count": len(CourseRepository.list_by_teacher(course.teacher_id)),
        }

        if participant:
            exams_payload = []
            for exam in sorted(course.exams, key=lambda e: e.start_at, reverse=True):
                if user.role == "student" and exam.status == "draft":
                    continue
                my_attempt = None
                if user.role == "student":
                    my_attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
                item = serialize_exam_summary(exam, my_attempt=my_attempt)
                item["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
                exams_payload.append(item)
            data["exams"] = exams_payload
            data["live_sessions"] = [
                serialize_live_session(session)
                for session in sorted(course.live_sessions, key=lambda s: s.start_at, reverse=True)
            ]
            data["discussions"] = [
                serialize_discussion(item, include_replies=False)
                for item in sorted(course.discussions, key=lambda d: d.created_at, reverse=True)
            ]
            data["can_participate"] = True
        else:
            data["exams"] = []
            data["live_sessions"] = []
            data["discussions"] = []
            data["can_participate"] = False

        if can_manage:
            data["enrolled_students_preview"] = [
                {
                    "id": enrollment.student.id,
                    "full_name": enrollment.student.full_name,
                    "email": enrollment.student.email,
                    "student_no": enrollment.student.student_no,
                    "avatar_color": enrollment.student.avatar_color,
                    "enrolled_at": enrollment.enrolled_at.isoformat() + "Z",
                }
                for enrollment in sorted(course.enrollments, key=lambda e: e.enrolled_at, reverse=True)[:8]
            ]
        return data

    @staticmethod
    def create_course(user, data):
        title = required_text(data, "title", "Course title", 3, 140)
        code = _validate_code(required_text(data, "code", "Course code", 2, 24))
        description = required_text(data, "description", "Description", 10, 4000)
        category = choice(data.get("category"), COURSE_CATEGORIES, "category", "Category")
        cover_color = choice(data.get("cover_color", "indigo"), COVER_COLORS, "cover_color", "Cover color")
        status = choice(data.get("status", "draft"), COURSE_STATUSES, "status", "Status")

        if user.role == "admin":
            teacher_id = parse_int(data.get("teacher_id"), "teacher_id", 1)
            teacher = UserRepository.get(teacher_id)
            if teacher is None or teacher.role not in ("teacher", "admin"):
                raise ApiError("Please select a valid teacher for this course.", 400)
            if teacher.status != "active":
                raise ApiError("Selected teacher account is blocked.", 400)
        else:
            teacher_id = user.id

        course = Course(
            title=title, code=code, description=description, category=category,
            cover_color=cover_color, status=status, teacher_id=teacher_id,
        )
        CourseRepository.add(course)
        db.session.flush()
        record_audit(user, "course.created", "course", course.id, f"Created course {course.code} - {course.title}")
        db.session.commit()
        return CourseService.get_course(user, course.id)

    @staticmethod
    def update_course(user, course_id, data):
        course = _get_course_or_404(course_id)
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to modify this course.", 403, 40301)
        if "title" in data:
            course.title = required_text(data, "title", "Course title", 3, 140)
        if "code" in data:
            course.code = _validate_code(required_text(data, "code", "Course code", 2, 24), course.id)
        if "description" in data:
            course.description = required_text(data, "description", "Description", 10, 4000)
        if "category" in data:
            course.category = choice(data["category"], COURSE_CATEGORIES, "category", "Category")
        if "cover_color" in data:
            course.cover_color = choice(data["cover_color"], COVER_COLORS, "cover_color", "Cover color")
        if "status" in data:
            course.status = choice(data["status"], COURSE_STATUSES, "status", "Status")
        if "teacher_id" in data and user.role == "admin":
            teacher = UserRepository.get(parse_int(data["teacher_id"], "teacher_id", 1))
            if teacher is None or teacher.role not in ("teacher", "admin"):
                raise ApiError("Please select a valid teacher for this course.", 400)
            course.teacher_id = teacher.id
        record_audit(user, "course.updated", "course", course.id, f"Updated course {course.code}")
        db.session.commit()
        return CourseService.get_course(user, course.id)

    @staticmethod
    def delete_course(user, course_id):
        course = _get_course_or_404(course_id)
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to delete this course.", 403, 40301)
        title, code = course.title, course.code
        CourseRepository.delete(course)
        record_audit(user, "course.deleted", "course", course_id, f"Deleted course {code} - {title}")
        db.session.commit()

    # ---- Enrollment --------------------------------------------------
    @staticmethod
    def enroll(user, course_id):
        if user.role != "student":
            raise ApiError("Only students can enroll in courses.", 403, 40301)
        course = _get_course_or_404(course_id)
        if course.status != "published":
            raise ApiError("This course is not open for enrollment.", 400)
        if CourseRepository.get_enrollment(course.id, user.id):
            raise ApiError("You are already enrolled in this course.", 409, 40904)
        enrollment = Enrollment(course_id=course.id, student_id=user.id)
        CourseRepository.add_enrollment(enrollment)
        record_audit(user, "course.enrolled", "course", course.id, f"Enrolled in {course.code}")
        db.session.commit()
        return CourseService.get_course(user, course.id)

    @staticmethod
    def unenroll(user, course_id):
        if user.role != "student":
            raise ApiError("Only students can manage course enrollment.", 403, 40301)
        course = _get_course_or_404(course_id)
        enrollment = CourseRepository.get_enrollment(course.id, user.id)
        if enrollment is None:
            raise ApiError("You are not enrolled in this course.", 404, 40403)
        CourseRepository.delete_enrollment(enrollment)
        record_audit(user, "course.unenrolled", "course", course.id, f"Left course {course.code}")
        db.session.commit()

    @staticmethod
    def list_students(user, course_id):
        course = _get_course_or_404(course_id)
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to view course enrollments.", 403, 40301)
        exams = [exam for exam in course.exams if exam.status in ("published", "closed")]
        rows = []
        for enrollment in sorted(course.enrollments, key=lambda e: e.enrolled_at, reverse=True):
            student = enrollment.student
            taken = 0
            scores = []
            for exam in exams:
                attempt = ExamRepository.get_attempt_for_student(exam.id, student.id)
                if attempt and attempt.status != "in_progress":
                    taken += 1
                    if attempt.status == "graded":
                        from ..serializers import exam_total_points

                        total = exam_total_points(exam)
                        if total:
                            scores.append((attempt.score / total) * 100)
            rows.append({
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email,
                "student_no": student.student_no,
                "avatar_color": student.avatar_color,
                "enrolled_at": enrollment.enrolled_at.isoformat() + "Z",
                "exams_taken": taken,
                "exams_total": len(exams),
                "average_percentage": round(sum(scores) / len(scores), 1) if scores else None,
            })
        return rows

    @staticmethod
    def remove_student(user, course_id, student_id):
        course = _get_course_or_404(course_id)
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to manage course enrollments.", 403, 40301)
        enrollment = CourseRepository.get_enrollment(course.id, student_id)
        if enrollment is None:
            raise ApiError("Enrollment not found.", 404, 40403)
        CourseRepository.delete_enrollment(enrollment)
        record_audit(user, "course.student_removed", "course", course.id, f"Removed student {student_id} from {course.code}")
        db.session.commit()

    # ---- Chapters ----------------------------------------------------
    @staticmethod
    def list_chapters(user, course_id):
        course = _get_course_or_404(course_id)
        ensure_can_view(user, course)
        return [serialize_chapter(chapter) for chapter in course.chapters]

    @staticmethod
    def create_chapter(user, course_id, data):
        course = _get_course_or_404(course_id)
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to modify this course.", 403, 40301)
        next_order = max([chapter.order_index for chapter in course.chapters], default=-1) + 1
        chapter = Chapter(
            course_id=course.id,
            title=required_text(data, "title", "Chapter title", 2, 160),
            content=optional_text(data, "content", "Chapter content", 12000),
            resource_url=optional_text(data, "resource_url", "Resource URL", 500),
            material_file=optional_text(data, "material_file", "Material file", 255),
            material_title=optional_text(data, "material_title", "Material title", 160),
            order_index=parse_int(data.get("order_index", next_order), "order_index", 0, 999),
        )
        if chapter.resource_url and not chapter.resource_url.startswith(("http://", "https://")):
            raise ApiError("Resource URL must start with http:// or https://.", 400)
        if chapter.material_file and not _is_safe_material_file(chapter.material_file):
            raise ApiError("Material file must be a PPTX or PDF filename from the course-materials library.", 400)
        CourseRepository.add_chapter(chapter)
        course.updated_at = utcnow()
        db.session.commit()
        return serialize_chapter(chapter)

    @staticmethod
    def update_chapter(user, chapter_id, data):
        chapter = CourseRepository.get_chapter(chapter_id)
        if chapter is None:
            raise ApiError("Chapter not found.", 404, 40404)
        course = chapter.course
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to modify this chapter.", 403, 40301)
        if "title" in data:
            chapter.title = required_text(data, "title", "Chapter title", 2, 160)
        if "content" in data:
            chapter.content = optional_text(data, "content", "Chapter content", 12000)
        if "resource_url" in data:
            resource_url = optional_text(data, "resource_url", "Resource URL", 500)
            if resource_url and not resource_url.startswith(("http://", "https://")):
                raise ApiError("Resource URL must start with http:// or https://.", 400)
            chapter.resource_url = resource_url
        if "material_file" in data:
            material_file = optional_text(data, "material_file", "Material file", 255)
            if material_file and not _is_safe_material_file(material_file):
                raise ApiError("Material file must be a PPTX or PDF filename from the course-materials library.", 400)
            chapter.material_file = material_file
        if "material_title" in data:
            chapter.material_title = optional_text(data, "material_title", "Material title", 160)
        if "order_index" in data:
            chapter.order_index = parse_int(data["order_index"], "order_index", 0, 999)
        course.updated_at = utcnow()
        db.session.commit()
        return serialize_chapter(chapter)

    @staticmethod
    def delete_chapter(user, chapter_id):
        chapter = CourseRepository.get_chapter(chapter_id)
        if chapter is None:
            raise ApiError("Chapter not found.", 404, 40404)
        course = chapter.course
        if not _is_owner_or_admin(user, course):
            raise ApiError("You do not have permission to delete this chapter.", 403, 40301)
        CourseRepository.delete_chapter(chapter)
        course.updated_at = utcnow()
        db.session.commit()

    # ---- Announcements ----------------------------------------------
    @staticmethod
    def list_announcements(user, course_id):
        course = _get_course_or_404(course_id)
        ensure_can_view(user, course)
        return [
            serialize_announcement(item)
            for item in sorted(course.announcements, key=lambda a: a.created_at, reverse=True)
        ]

    @staticmethod
    def create_announcement(user, course_id, data):
        course = _get_course_or_404(course_id)
        if not _is_owner_or_admin(user, course):
            raise ApiError("Only the course teacher can post announcements.", 403, 40301)
        announcement = Announcement(
            course_id=course.id, author_id=user.id,
            title=required_text(data, "title", "Title", 3, 180),
            content=required_text(data, "content", "Content", 1, 5000),
        )
        CourseRepository.add_announcement(announcement)
        course.updated_at = utcnow()
        db.session.commit()
        return serialize_announcement(announcement)

    @staticmethod
    def update_announcement(user, announcement_id, data):
        announcement = CourseRepository.get_announcement(announcement_id)
        if announcement is None:
            raise ApiError("Announcement not found.", 404, 40405)
        if not _is_owner_or_admin(user, announcement.course):
            raise ApiError("You do not have permission to modify this announcement.", 403, 40301)
        if "title" in data:
            announcement.title = required_text(data, "title", "Title", 3, 180)
        if "content" in data:
            announcement.content = required_text(data, "content", "Content", 1, 5000)
        db.session.commit()
        return serialize_announcement(announcement)

    @staticmethod
    def delete_announcement(user, announcement_id):
        announcement = CourseRepository.get_announcement(announcement_id)
        if announcement is None:
            raise ApiError("Announcement not found.", 404, 40405)
        if not _is_owner_or_admin(user, announcement.course):
            raise ApiError("You do not have permission to delete this announcement.", 403, 40301)
        CourseRepository.delete_announcement(announcement)
        db.session.commit()

    # ---- Discussions -------------------------------------------------
    @staticmethod
    def list_discussions(user, course_id):
        course = _get_course_or_404(course_id)
        ensure_participant(user, course)
        return [
            serialize_discussion(item)
            for item in sorted(course.discussions, key=lambda d: d.created_at, reverse=True)
        ]

    @staticmethod
    def create_discussion(user, course_id, data):
        course = _get_course_or_404(course_id)
        ensure_participant(user, course)
        discussion = Discussion(
            course_id=course.id, author_id=user.id,
            title=required_text(data, "title", "Title", 3, 180),
            content=required_text(data, "content", "Content", 1, 5000),
        )
        CourseRepository.add_discussion(discussion)
        db.session.commit()
        return serialize_discussion(discussion)

    @staticmethod
    def delete_discussion(user, discussion_id):
        discussion = CourseRepository.get_discussion(discussion_id)
        if discussion is None:
            raise ApiError("Discussion not found.", 404, 40406)
        course = discussion.course
        if not (user.role == "admin" or course.teacher_id == user.id or discussion.author_id == user.id):
            raise ApiError("You do not have permission to delete this discussion.", 403, 40301)
        CourseRepository.delete_discussion(discussion)
        db.session.commit()

    @staticmethod
    def create_reply(user, discussion_id, data):
        discussion = CourseRepository.get_discussion(discussion_id)
        if discussion is None:
            raise ApiError("Discussion not found.", 404, 40406)
        ensure_participant(user, discussion.course)
        reply = DiscussionReply(
            discussion_id=discussion.id, author_id=user.id,
            content=required_text(data, "content", "Reply", 1, 3000),
        )
        CourseRepository.add_reply(reply)
        db.session.commit()
        return serialize_discussion(discussion)

    @staticmethod
    def delete_reply(user, reply_id):
        reply = CourseRepository.get_reply(reply_id)
        if reply is None:
            raise ApiError("Reply not found.", 404, 40407)
        discussion = reply.discussion
        course = discussion.course
        if not (user.role == "admin" or course.teacher_id == user.id or reply.author_id == user.id):
            raise ApiError("You do not have permission to delete this reply.", 403, 40301)
        CourseRepository.delete_reply(reply)
        db.session.commit()
        return serialize_discussion(discussion)

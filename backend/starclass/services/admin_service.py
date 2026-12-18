"""Administrator user management, audit trail and report generation."""
from ..errors import ApiError
from ..extensions import db
from ..models import User
from ..repositories import AdminRepository, CourseRepository, UserRepository
from ..security import hash_password
from ..serializers import (
    exam_total_points,
    serialize_audit_log,
    serialize_user,
    user_brief,
)
from ..utils import (
    AVATAR_COLORS,
    USER_ROLES,
    USER_STATUSES,
    choice,
    optional_text,
    parse_int,
    required_text,
    to_iso,
    utcnow,
    validate_email,
    validate_password,
)
from .common import record_audit


def _get_user_or_404(user_id):
    user = UserRepository.get(user_id)
    if user is None:
        raise ApiError("User not found.", 404, 40414)
    return user


def _validate_student_no(student_no, current_id=None):
    student_no = (student_no or "").strip() or None
    if student_no and len(student_no) > 40:
        raise ApiError("Student number must not exceed 40 characters.", 400)
    if student_no:
        existing = UserRepository.get_by_student_no(student_no)
        if existing and existing.id != current_id:
            raise ApiError("This student number is already registered.", 409, 40902)
    return student_no


def _avatar_for(email):
    return AVATAR_COLORS[sum(ord(char) for char in email) % len(AVATAR_COLORS)]


class AdminService:
    @staticmethod
    def list_users(args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=10)
        search = (args.get("search") or "").strip()
        role = (args.get("role") or "").strip()
        status = (args.get("status") or "").strip()
        if role and role not in USER_ROLES:
            raise ApiError("Invalid role filter.", 400)
        if status and status not in USER_STATUSES:
            raise ApiError("Invalid status filter.", 400)
        rows, total = UserRepository.paginate(search=search, role=role, status=status, page=page, per_page=per_page)
        return {
            "items": [serialize_user(row) for row in rows],
            "total": total, "page": page, "per_page": per_page,
            "pages": (total + per_page - 1) // per_page if per_page else 0,
        }

    @staticmethod
    def get_user(user_id):
        return serialize_user(_get_user_or_404(user_id))

    @staticmethod
    def create_user(actor, data):
        full_name = required_text(data, "full_name", "Full name", 2, 80)
        email = validate_email(data.get("email"))
        password = validate_password(data.get("password"))
        role = choice(data.get("role", "student"), USER_ROLES, "role", "Role")
        status = choice(data.get("status", "active"), USER_STATUSES, "status", "Status")
        student_no = _validate_student_no(optional_text(data, "student_no", "Student number", 40)) if role == "student" else None
        bio = optional_text(data, "bio", "Bio", 300)
        if UserRepository.get_by_email(email):
            raise ApiError("An account with this email already exists.", 409, 40901)
        user = User(
            full_name=full_name, email=email, password_hash=hash_password(password),
            role=role, status=status, student_no=student_no, bio=bio,
            avatar_color=_avatar_for(email),
        )
        UserRepository.add(user)
        db.session.flush()
        record_audit(actor, "admin.user_created", "user", user.id, f"Created {role} account {email}")
        db.session.commit()
        return serialize_user(user)

    @staticmethod
    def update_user(actor, user_id, data):
        user = _get_user_or_404(user_id)

        new_role = choice(data["role"], USER_ROLES, "role", "Role") if "role" in data else user.role
        new_status = choice(data["status"], USER_STATUSES, "status", "Status") if "status" in data else user.status

        if user.id == actor.id and (new_role != user.role or new_status != user.status):
            raise ApiError("You cannot change your own role or account status.", 400, 40003)
        if user.role == "admin" and (new_role != "admin" or new_status == "blocked"):
            active_admins = [u for u in UserRepository.list_by_role("admin", active_only=True) if u.id != user.id]
            if not active_admins:
                raise ApiError("At least one active administrator account is required.", 400, 40004)

        if "full_name" in data:
            user.full_name = required_text(data, "full_name", "Full name", 2, 80)
        if "email" in data:
            email = validate_email(data.get("email"))
            existing = UserRepository.get_by_email(email)
            if existing and existing.id != user.id:
                raise ApiError("An account with this email already exists.", 409, 40901)
            user.email = email
        if "student_no" in data:
            user.student_no = _validate_student_no(optional_text(data, "student_no", "Student number", 40), user.id) if new_role == "student" else None
        if new_role != "student":
            user.student_no = None
        if "bio" in data:
            user.bio = optional_text(data, "bio", "Bio", 300)
        if data.get("password"):
            user.password_hash = hash_password(validate_password(data["password"]))
        if "avatar_color" in data and data["avatar_color"] in AVATAR_COLORS:
            user.avatar_color = data["avatar_color"]
        user.role = new_role
        user.status = new_status
        record_audit(actor, "admin.user_updated", "user", user.id, f"Updated account {user.email} (role={new_role}, status={new_status})")
        db.session.commit()
        return serialize_user(user)

    @staticmethod
    def delete_user(actor, user_id):
        user = _get_user_or_404(user_id)
        if user.id == actor.id:
            raise ApiError("You cannot delete your own account.", 400, 40003)
        if user.role in ("teacher", "admin") and CourseRepository.list_by_teacher(user.id):
            raise ApiError("This user teaches courses. Delete or reassign the courses before deleting the account.", 409, 40916)
        if user.role == "admin":
            active_admins = [u for u in UserRepository.list_by_role("admin", active_only=True) if u.id != user.id]
            if not active_admins:
                raise ApiError("At least one active administrator account is required.", 400, 40004)
        email, role = user.email, user.role
        UserRepository.delete(user)
        record_audit(actor, "admin.user_deleted", "user", user_id, f"Deleted {role} account {email}")
        db.session.commit()

    @staticmethod
    def list_audit_logs(args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=20)
        rows, total = AdminRepository.paginate_logs(page=page, per_page=per_page)
        return {
            "items": [serialize_audit_log(row) for row in rows],
            "total": total, "page": page, "per_page": per_page,
            "pages": (total + per_page - 1) // per_page if per_page else 0,
        }

    @staticmethod
    def course_performance():
        rows = []
        for course in CourseRepository.list_all():
            students_count = len(course.enrollments)
            exams = [exam for exam in course.exams if exam.status in ("published", "closed")]
            attempts = []
            for exam in exams:
                total_points = exam_total_points(exam)
                for attempt in exam.attempts:
                    if attempt.status == "graded":
                        pct = (attempt.score / total_points * 100) if total_points else 0
                        attempts.append((attempt, pct))
            percentages = [pct for _, pct in attempts]
            passed = 0
            for attempt, pct in attempts:
                if pct >= attempt.exam.pass_score:
                    passed += 1
            rows.append({
                "id": course.id,
                "title": course.title,
                "code": course.code,
                "category": course.category,
                "status": course.status,
                "cover_color": course.cover_color,
                "teacher": user_brief(course.teacher),
                "students_count": students_count,
                "exams_count": len(exams),
                "questions_count": len(course.questions),
                "live_sessions_count": len(course.live_sessions),
                "attempts_count": len(attempts),
                "pending_grading_count": sum(1 for exam in course.exams for a in exam.attempts if a.status == "submitted"),
                "average_percentage": round(sum(percentages) / len(percentages), 1) if percentages else None,
                "pass_rate": round((passed / len(attempts)) * 100, 1) if attempts else None,
            })
        rows.sort(key=lambda item: item["students_count"], reverse=True)
        return rows

    @staticmethod
    def reports():
        courses = AdminService.course_performance()
        role_counts = UserRepository.count_by_role()
        graded_courses = [row for row in courses if row["average_percentage"] is not None]
        return {
            "generated_at": to_iso(utcnow()),
            "summary": {
                "total_users": sum(role_counts.values()),
                "students": role_counts.get("student", 0),
                "teachers": role_counts.get("teacher", 0),
                "admins": role_counts.get("admin", 0),
                "total_courses": len(courses),
                "total_attempts": sum(row["attempts_count"] for row in courses),
                "average_percentage": round(
                    sum(row["average_percentage"] for row in graded_courses) / len(graded_courses), 1
                ) if graded_courses else None,
            },
            "courses": courses,
            "top_students": AdminRepository.top_students(limit=10),
            "recent_audit_logs": [serialize_audit_log(log) for log in AdminRepository.recent_logs(limit=12)],
        }

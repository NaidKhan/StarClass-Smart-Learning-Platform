"""Public landing data and shared metadata for frontend forms."""
from ..repositories import AdminRepository, CourseRepository, LiveRepository, UserRepository
from ..serializers import serialize_course_summary, user_brief
from ..utils import (
    AVATAR_COLORS,
    COURSE_CATEGORIES,
    COURSE_STATUSES,
    COVER_COLORS,
    DIFFICULTIES,
    EXAM_STATUSES,
    LIVE_STATUSES,
    QUESTION_TYPE_LABELS,
    QUESTION_TYPES,
    USER_ROLES,
)


class PublicService:
    @staticmethod
    def overview():
        role_counts = UserRepository.count_by_role()
        published_courses = CourseRepository.list_all_published()
        all_courses = CourseRepository.list_all()
        all_exams = [exam for course in all_courses for exam in course.exams]
        featured = sorted(
            published_courses,
            key=lambda course: (len(course.enrollments), len(course.exams), course.id),
            reverse=True,
        )[:6]
        categories = {}
        for course in published_courses:
            categories[course.category] = categories.get(course.category, 0) + 1
        return {
            "stats": {
                "students": role_counts.get("student", 0),
                "teachers": role_counts.get("teacher", 0),
                "courses": len(published_courses),
                "exams": len([exam for exam in all_exams if exam.status in ("published", "closed")]),
                "live_now": LiveRepository.count_live(),
                "live_sessions": sum(len(course.live_sessions) for course in all_courses),
                "questions": sum(len(course.questions) for course in all_courses),
            },
            "featured_courses": [
                serialize_course_summary(course, {"is_enrolled": False, "can_manage": False})
                for course in featured
            ],
            "categories": [
                {"name": name, "count": count}
                for name, count in sorted(categories.items(), key=lambda item: item[1], reverse=True)
            ],
        }

    @staticmethod
    def meta(user):
        data = {
            "categories": list(COURSE_CATEGORIES),
            "cover_colors": list(COVER_COLORS),
            "question_types": [
                {"value": value, "label": QUESTION_TYPE_LABELS[value]} for value in QUESTION_TYPES
            ],
            "difficulties": list(DIFFICULTIES),
            "course_statuses": list(COURSE_STATUSES),
            "exam_statuses": list(EXAM_STATUSES),
            "live_statuses": list(LIVE_STATUSES),
            "user_roles": list(USER_ROLES),
            "avatar_colors": list(AVATAR_COLORS),
            "teachers": [],
        }
        if user.role == "admin":
            teachers = [
                user_brief(t) for t in UserRepository.list_by_role("teacher", active_only=True)
            ]
            admins = [
                user_brief(a) for a in UserRepository.list_by_role("admin", active_only=True)
            ]
            data["teachers"] = teachers + admins
        return data

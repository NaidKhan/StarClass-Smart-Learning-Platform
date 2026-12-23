"""Global role-aware search across courses, exams, live sessions, questions and users."""
from ..repositories import (
    CourseRepository,
    ExamRepository,
    LiveRepository,
    QuestionRepository,
    UserRepository,
)
from ..utils import QUESTION_TYPE_LABELS


def _item(item_id, title, subtitle, link, kind):
    return {"id": item_id, "title": title, "subtitle": subtitle, "link": link, "kind": kind}


class SearchService:
    @staticmethod
    def search(user, query):
        q = (query or "").strip()
        if len(q) < 2:
            return {"query": q, "groups": [], "total": 0}
        groups = []

        # Courses
        if user.role == "student":
            rows, total = CourseRepository.paginate(search=q, status="published", per_page=5)
        elif user.role == "teacher":
            rows, total = CourseRepository.paginate(search=q, teacher_id=user.id, per_page=5)
        else:
            rows, total = CourseRepository.paginate(search=q, per_page=5)
        if rows:
            groups.append({
                "type": "courses", "label": "Courses", "count": total,
                "items": [
                    _item(c.id, c.title, f"{c.code} · {c.category} · {c.teacher.full_name if c.teacher else ''}",
                          f"/app/courses/{c.id}", "course")
                    for c in rows
                ],
            })

        # Exams
        if user.role == "student":
            course_ids = CourseRepository.enrolled_course_ids(user.id)
            rows, total = ExamRepository.paginate(search=q, student_course_ids=course_ids, per_page=5) if course_ids else ([], 0)
        elif user.role == "teacher":
            rows, total = ExamRepository.paginate(search=q, teacher_id=user.id, per_page=5)
        else:
            rows, total = ExamRepository.paginate(search=q, per_page=5)
        if rows:
            groups.append({
                "type": "exams", "label": "Exams", "count": total,
                "items": [
                    _item(e.id, e.title, f"{e.course.code if e.course else ''} · {e.status} · {e.duration_minutes} min",
                          f"/app/manage/exams/{e.id}" if user.role in ("teacher", "admin") else "/app/exams", "exam")
                    for e in rows
                ],
            })

        # Live sessions
        if user.role == "student":
            rows, total = LiveRepository.paginate(search=q, student_id=user.id, per_page=5)
        elif user.role == "teacher":
            rows, total = LiveRepository.paginate(search=q, teacher_id=user.id, per_page=5)
        else:
            rows, total = LiveRepository.paginate(search=q, per_page=5)
        if rows:
            groups.append({
                "type": "live_sessions", "label": "Live sessions", "count": total,
                "items": [
                    _item(s.id, s.title, f"{s.course.code if s.course else ''} · {s.status} · {s.teacher.full_name if s.teacher else ''}",
                          f"/app/live/{s.id}/room", "live")
                    for s in rows
                ],
            })

        # Question bank (staff only)
        if user.role in ("teacher", "admin"):
            rows, total = QuestionRepository.paginate(search=q, teacher_id=user.id if user.role == "teacher" else None, per_page=5)
            if rows:
                groups.append({
                    "type": "questions", "label": "Question bank", "count": total,
                    "items": [
                        _item(item.id, (item.stem[:96] + "…") if len(item.stem) > 96 else item.stem,
                              f"{item.course.code if item.course else ''} · {QUESTION_TYPE_LABELS.get(item.type, item.type)} · {item.difficulty}",
                              "/app/questions", "question")
                        for item in rows
                    ],
                })

        # Users (admin only)
        if user.role == "admin":
            rows, total = UserRepository.paginate(search=q, page=1, per_page=5)
            if rows:
                groups.append({
                    "type": "users", "label": "Users", "count": total,
                    "items": [
                        _item(u.id, u.full_name, f"{u.email} · {u.role} · {u.status}", "/app/admin/users", "user")
                        for u in rows
                    ],
                })

        return {"query": q, "groups": groups, "total": sum(group["count"] for group in groups)}

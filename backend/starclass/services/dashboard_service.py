"""Role-aware dashboard aggregation and notification feeds."""
from ..repositories import (
    AdminRepository,
    CourseRepository,
    ExamRepository,
    LiveRepository,
    QuestionRepository,
    UserRepository,
)
from ..serializers import (
    exam_total_points,
    request_phase,
    serialize_announcement,
    serialize_attempt_summary,
    serialize_audit_log,
    serialize_course_summary,
    serialize_exam_summary,
    serialize_live_session,
    serialize_user,
    user_brief,
)
from ..utils import to_iso, utcnow
from .admin_service import AdminService
from .course_service import course_progress


def _course_extra(user, course, enrolled_at=None):
    extra = {
        "is_enrolled": enrolled_at is not None,
        "can_manage": user.role == "admin" or course.teacher_id == user.id,
        "progress": course_progress(course, user),
    }
    if enrolled_at is not None:
        extra["enrolled_at"] = to_iso(enrolled_at)
    return extra


def _graded_percentage(attempt):
    total = exam_total_points(attempt.exam)
    return (attempt.score / total * 100) if total else 0.0


def _sort_live_first(sessions, now):
    def key(session):
        if session.status == "live":
            return (0, session.start_at)
        if session.status == "scheduled" and session.end_at >= now:
            return (1, session.start_at)
        return (2, session.start_at)
    return sorted(sessions, key=key)


class DashboardService:
    @staticmethod
    def _student_data(user):
        now = utcnow()
        enrollments = sorted(
            CourseRepository.list_enrollments(user.id),
            key=lambda item: item.enrolled_at,
            reverse=True,
        )
        enrollments = [item for item in enrollments if item.course and item.course.status != "draft"]
        courses = [item.course for item in enrollments]

        enrolled_courses = [
            serialize_course_summary(item.course, _course_extra(user, item.course, item.enrolled_at))
            for item in enrollments
        ]

        all_exams = []
        my_attempts = []
        for course in courses:
            for exam in course.exams:
                if exam.status not in ("published", "closed"):
                    continue
                attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
                item = serialize_exam_summary(exam, my_attempt=attempt)
                item["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
                item["_raw_start"] = exam.start_at
                item["_raw_end"] = exam.end_at
                item["_attempt_status"] = attempt.status if attempt else None
                all_exams.append(item)
                if attempt is not None:
                    my_attempts.append(attempt)

        pending_exams = []
        for item in all_exams:
            if item["_attempt_status"] in ("submitted", "graded"):
                continue
            if item["phase"] in ("active", "upcoming"):
                pending_exams.append(item)
        pending_exams.sort(key=lambda item: (0 if item["phase"] == "active" else 1,
                                             item["_raw_end"] if item["phase"] == "active" else item["_raw_start"]))
        upcoming_exams = []
        for item in pending_exams[:5]:
            clean = {key: value for key, value in item.items() if not key.startswith("_")}
            clean["my_attempt"] = item.get("my_attempt")
            upcoming_exams.append(clean)

        sessions = []
        for course in courses:
            for session in course.live_sessions:
                if session.status == "ended":
                    continue
                if session.status == "scheduled" and session.end_at < now:
                    continue
                sessions.append(session)
        sessions = _sort_live_first(sessions, now)[:5]
        live_sessions = [serialize_live_session(session) for session in sessions]
        for item, session in zip(live_sessions, sessions):
            item["can_manage"] = False

        completed_attempts = [a for a in my_attempts if a.status in ("submitted", "graded")]
        completed_attempts.sort(key=lambda a: a.submitted_at or a.started_at, reverse=True)
        recent_results = [
            serialize_attempt_summary(attempt, hide_unreleased=True)
            for attempt in completed_attempts[:4]
        ]

        announcements = []
        for course in courses:
            announcements.extend(course.announcements)
        announcements.sort(key=lambda item: item.created_at, reverse=True)
        recent_announcements = [serialize_announcement(item) for item in announcements[:5]]

        graded_attempts = [a for a in my_attempts if a.status == "graded" and a.exam.results_released]
        percentages = [_graded_percentage(a) for a in graded_attempts]
        live_now = len([s for s in sessions if s.status == "live"])
        stats = {
            "enrolled_courses": len(enrolled_courses),
            "pending_exams": len(pending_exams),
            "completed_exams": len([a for a in my_attempts if a.status in ("submitted", "graded")]),
            "graded_exams": len(graded_attempts),
            "average_score": round(sum(percentages) / len(percentages), 1) if percentages else None,
            "live_now": live_now,
        }
        return {
            "stats": stats,
            "enrolled_courses": enrolled_courses,
            "upcoming_exams": upcoming_exams,
            "live_sessions": live_sessions,
            "recent_results": recent_results,
            "recent_announcements": recent_announcements,
        }

    @staticmethod
    def _teacher_data(user):
        now = utcnow()
        courses = CourseRepository.list_by_teacher(user.id)
        students = set()
        for course in courses:
            for enrollment in course.enrollments:
                students.add(enrollment.student_id)

        exams = [exam for course in courses for exam in course.exams]
        attempts = [attempt for exam in exams for attempt in exam.attempts]
        pending_attempts = [a for a in attempts if a.status == "submitted"]
        pending_attempts.sort(key=lambda a: a.submitted_at or a.started_at)
        recent = [a for a in attempts if a.status in ("submitted", "graded")]
        recent.sort(key=lambda a: a.submitted_at or a.started_at, reverse=True)
        recent_attempts = [serialize_attempt_summary(attempt) for attempt in recent[:6]]
        for item, attempt in zip(recent_attempts, recent[:6]):
            item["exam_id"] = attempt.exam_id

        sessions = [session for course in courses for session in course.live_sessions]
        live_sessions_raw = [
            s for s in sessions
            if s.status == "live" or (s.status == "scheduled" and s.end_at >= now)
        ]
        live_sessions_raw = _sort_live_first(live_sessions_raw, now)[:4]
        live_sessions = [serialize_live_session(session) for session in live_sessions_raw]
        for item, session in zip(live_sessions, live_sessions_raw):
            item["can_manage"] = True

        graded = [a for a in attempts if a.status == "graded"]
        all_percentages = [_graded_percentage(a) for a in graded]
        course_performance = []
        enrollments_chart = []
        for course in sorted(courses, key=lambda c: len(c.enrollments), reverse=True):
            course_exams = [exam for exam in course.exams if exam.status in ("published", "closed")]
            course_graded = [
                attempt for exam in course_exams for attempt in exam.attempts if attempt.status == "graded"
            ]
            percentages = [_graded_percentage(a) for a in course_graded]
            pending = sum(1 for exam in course_exams for a in exam.attempts if a.status == "submitted")
            course_performance.append({
                "id": course.id,
                "title": course.title,
                "code": course.code,
                "cover_color": course.cover_color,
                "status": course.status,
                "students_count": len(course.enrollments),
                "exams_count": len(course_exams),
                "questions_count": len(course.questions),
                "live_sessions_count": len(course.live_sessions),
                "pending_grading_count": pending,
                "average_percentage": round(sum(percentages) / len(percentages), 1) if percentages else None,
            })
            enrollments_chart.append({"name": course.code, "students": len(course.enrollments)})

        stats = {
            "courses": len(courses),
            "students": len(students),
            "questions": QuestionRepository.count_for_teacher(user.id),
            "exams": len(exams),
            "published_exams": len([e for e in exams if e.status == "published"]),
            "live_sessions": len(sessions),
            "pending_grading": len(pending_attempts),
            "average_score": round(sum(all_percentages) / len(all_percentages), 1) if all_percentages else None,
        }
        return {
            "stats": stats,
            "course_performance": course_performance[:8],
            "enrollments_chart": enrollments_chart[:6],
            "recent_attempts": recent_attempts,
            "live_sessions": live_sessions,
            "pending_attempts": [serialize_attempt_summary(a) for a in pending_attempts[:5]],
            "live_now": LiveRepository.count_live(),
        }

    @staticmethod
    def _admin_data(user):
        now = utcnow()
        role_counts = UserRepository.count_by_role()
        courses = CourseRepository.list_all()
        courses_performance = AdminService.course_performance()
        all_categories = CourseRepository.count_by_category()
        exams = [exam for course in courses for exam in course.exams]
        all_attempts = [attempt for exam in exams for attempt in exam.attempts]
        pending = [a for a in all_attempts if a.status == "submitted"]
        graded = [a for a in all_attempts if a.status == "graded"]
        percentages = [_graded_percentage(a) for a in graded]

        course_averages = [
            {"name": row["code"], "average": row["average_percentage"] or 0, "students": row["students_count"]}
            for row in courses_performance[:6]
        ]

        stats = {
            "total_users": sum(role_counts.values()),
            "students": role_counts.get("student", 0),
            "teachers": role_counts.get("teacher", 0),
            "admins": role_counts.get("admin", 0),
            "courses": len(courses),
            "published_courses": len([c for c in courses if c.status == "published"]),
            "exams": len(exams),
            "questions": QuestionRepository.count_for_teacher(),
            "live_sessions": sum(len(c.live_sessions) for c in courses),
            "live_now": LiveRepository.count_live(),
            "enrollments": sum(len(c.enrollments) for c in courses),
            "pending_grading": len(pending),
            "average_percentage": round(sum(percentages) / len(percentages), 1) if percentages else None,
        }
        return {
            "stats": stats,
            "users_by_role": [
                {"name": "Students", "key": "student", "value": role_counts.get("student", 0)},
                {"name": "Teachers", "key": "teacher", "value": role_counts.get("teacher", 0)},
                {"name": "Admins", "key": "admin", "value": role_counts.get("admin", 0)},
            ],
            "courses_by_category": [
                {"name": name, "value": value} for name, value in sorted(all_categories.items(), key=lambda item: item[1], reverse=True)
            ],
            "enrollments_by_course": AdminRepository.enrollments_by_course(limit=6),
            "course_averages": course_averages,
            "course_performance": courses_performance[:5],
            "recent_users": [serialize_user(u) for u in UserRepository.recent(6)],
            "recent_logs": [serialize_audit_log(log) for log in AdminRepository.recent_logs(8)],
            "pending_attempts": [serialize_attempt_summary(a) for a in pending[:5]],
        }

    @staticmethod
    def get_dashboard(user):
        if user.role == "student":
            return DashboardService._student_data(user)
        if user.role == "teacher":
            return DashboardService._teacher_data(user)
        return DashboardService._admin_data(user)

    @staticmethod
    def notifications(user):
        now = utcnow()
        items = []

        def add(kind, title, description, time_value, link, priority=0):
            items.append({
                "id": f"{kind}-{len(items)}",
                "type": kind,
                "title": title,
                "description": description,
                "created_at": to_iso(time_value) if time_value else None,
                "link": link,
                "priority": priority,
            })

        if user.role == "student":
            enrollments = CourseRepository.list_enrollments(user.id)
            for enrollment in enrollments:
                course = enrollment.course
                if not course or course.status == "draft":
                    continue
                for session in course.live_sessions:
                    if session.status == "live":
                        add("live", f"Live now: {session.title}",
                            f"{course.code} · {course.title} — join the live classroom now.",
                            session.start_at, f"/app/live/{session.id}/room", 100)
                for exam in course.exams:
                    if exam.status != "published":
                        continue
                    attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
                    if attempt and attempt.status in ("submitted", "graded"):
                        continue
                    phase = request_phase(exam.start_at, exam.end_at, exam.status, now)
                    if phase == "active":
                        add("exam", f"Exam open: {exam.title}",
                            f"{course.code} · {course.title} — closes {to_iso(exam.end_at)}.",
                            exam.end_at, "/app/exams", 90)
                    elif phase == "upcoming":
                        add("exam", f"Upcoming exam: {exam.title}",
                            f"{course.code} · {course.title} — starts {to_iso(exam.start_at)}.",
                            exam.start_at, "/app/exams", 60)
                for announcement in course.announcements:
                    add("announcement", announcement.title,
                        f"{course.code} · {announcement.content[:140]}",
                        announcement.created_at, f"/app/courses/{course.id}", 30)
            for attempt in ExamRepository.list_attempts_for_student(user.id):
                if attempt.status == "graded":
                    if attempt.exam.results_released:
                        percentage = _graded_percentage(attempt)
                        add("result", f"Result ready: {attempt.exam.title}",
                            f"Score {round(attempt.score, 1)}/{exam_total_points(attempt.exam)} ({round(percentage, 1)}%). Tap to review your answers.",
                            attempt.graded_at or attempt.submitted_at, f"/app/results/{attempt.id}", 50)
                    else:
                        add("result", f"Submission recorded: {attempt.exam.title}",
                            "Your teacher has not released the results for this exam yet. You will be notified when they are available.",
                            attempt.submitted_at, f"/app/results/{attempt.id}", 40)
        elif user.role == "teacher":
            courses = CourseRepository.list_by_teacher(user.id)
            for course in courses:
                for session in course.live_sessions:
                    if session.status == "live":
                        add("live", f"You are live: {session.title}",
                            f"{course.code} · Host controls and chat are ready.",
                            session.start_at, f"/app/live/{session.id}/room", 100)
                    elif session.status == "scheduled" and session.end_at >= now:
                        add("live", f"Upcoming live session: {session.title}",
                            f"{course.code} · Starts {to_iso(session.start_at)}.",
                            session.start_at, "/app/manage/live", 55)
                for exam in course.exams:
                    for attempt in exam.attempts:
                        if attempt.status == "submitted":
                            add("grading", f"Grading needed: {attempt.student.full_name}",
                                f"{exam.title} · {course.code} — short answers are waiting for review.",
                                attempt.submitted_at, f"/app/manage/exams/{exam.id}/attempts", 85)
        else:
            courses = CourseRepository.list_all()
            pending_count = 0
            for course in courses:
                for exam in course.exams:
                    for attempt in exam.attempts:
                        if attempt.status == "submitted" and pending_count < 5:
                            pending_count += 1
                            add("grading", f"Pending grading: {attempt.student.full_name}",
                                f"{exam.title} · {course.code}",
                                attempt.submitted_at, f"/app/manage/exams/{exam.id}/attempts", 80)
            for log in AdminRepository.recent_logs(6):
                actor = log.user.full_name if log.user else "System"
                add("system", log.action.replace(".", " ").replace("_", " ").title(),
                    f"{actor} · {log.detail}", log.created_at, "/app/admin/reports", 40)
            for recent_user in UserRepository.recent(3):
                add("user", f"New account: {recent_user.full_name}",
                    f"{recent_user.role.title()} · {recent_user.email}",
                    recent_user.created_at, "/app/admin/users", 45)

        items.sort(key=lambda item: (item["priority"], item["created_at"] or ""), reverse=True)
        items = items[:30]
        return {"items": items, "unread_count": len(items)}

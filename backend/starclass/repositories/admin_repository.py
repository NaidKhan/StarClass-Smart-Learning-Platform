"""Data-access methods for audit logs and dashboard aggregates."""
from ..extensions import db
from ..models import AuditLog, Course, Enrollment, Exam, ExamAttempt, LiveSession, Question, User
from .base import paginate_statement


class AdminRepository:
    @staticmethod
    def add_log(log):
        db.session.add(log)
        return log

    @staticmethod
    def paginate_logs(page=1, per_page=20):
        statement = db.select(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def recent_logs(limit=8):
        statement = db.select(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit)
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def count(table):
        return int(db.session.scalar(db.select(db.func.count()).select_from(table)) or 0)

    @staticmethod
    def enrollments_by_course(limit=6):
        rows = db.session.execute(
            db.select(Course.id, Course.title, Course.code, db.func.count(Enrollment.id))
            .outerjoin(Enrollment, Enrollment.course_id == Course.id)
            .group_by(Course.id)
            .order_by(db.func.count(Enrollment.id).desc())
            .limit(limit)
        ).all()
        return [
            {"id": course_id, "title": title, "code": code, "enrollments": count}
            for course_id, title, code, count in rows
        ]

    @staticmethod
    def exam_average_by_course(limit=6):
        rows = db.session.execute(
            db.select(
                Course.title,
                db.func.avg(ExamAttempt.score),
                db.func.count(ExamAttempt.id),
            )
            .join(Exam, Exam.course_id == Course.id)
            .join(ExamAttempt, ExamAttempt.exam_id == Exam.id)
            .where(ExamAttempt.status == "graded")
            .group_by(Course.id)
            .order_by(db.func.avg(ExamAttempt.score).desc())
            .limit(limit)
        ).all()
        return [
            {"course": title, "average_score": round(float(avg or 0), 1), "attempts": count}
            for title, avg, count in rows
        ]

    @staticmethod
    def average_score_overall():
        value = db.session.scalar(
            db.select(db.func.avg(ExamAttempt.score)).where(ExamAttempt.status == "graded")
        )
        return round(float(value or 0), 1)

    @staticmethod
    def top_students(limit=8):
        """Rank students by average percentage across graded attempts (normalised by exam total points)."""
        attempts = db.session.execute(
            db.select(ExamAttempt)
            .join(Exam, Exam.id == ExamAttempt.exam_id)
            .where(ExamAttempt.status == "graded")
        ).scalars().all()
        stats = {}
        for attempt in attempts:
            student = attempt.student
            if student is None or student.role != "student":
                continue
            exam = attempt.exam
            total_points = sum(item.points for item in exam.exam_questions)
            percentage = (attempt.score / total_points * 100) if total_points else 0.0
            entry = stats.setdefault(student.id, {
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email,
                "student_no": student.student_no,
                "avatar_color": student.avatar_color,
                "attempts": 0,
                "total_percentage": 0.0,
            })
            entry["attempts"] += 1
            entry["total_percentage"] += percentage
        ranking = []
        for entry in stats.values():
            ranking.append({
                "id": entry["id"],
                "full_name": entry["full_name"],
                "email": entry["email"],
                "student_no": entry["student_no"],
                "avatar_color": entry["avatar_color"],
                "role": "student",
                "attempts": entry["attempts"],
                "average_score": round(entry["total_percentage"] / entry["attempts"], 1),
            })
        ranking.sort(key=lambda item: (-item["average_score"], -item["attempts"], item["full_name"]))
        return ranking[:limit]

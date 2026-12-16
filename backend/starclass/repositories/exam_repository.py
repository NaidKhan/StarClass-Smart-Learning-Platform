"""Data-access methods for exams, attempts, answers and grading."""
from ..extensions import db
from ..models import AttemptAnswer, Exam, ExamAttempt, ExamQuestion
from .base import paginate_statement


class ExamRepository:
    @staticmethod
    def get(exam_id):
        return db.session.get(Exam, exam_id)

    @staticmethod
    def add(exam):
        db.session.add(exam)
        return exam

    @staticmethod
    def delete(exam):
        db.session.delete(exam)

    @staticmethod
    def paginate(search="", course_id=None, status="", phases=None, teacher_id=None, student_course_ids=None, page=1, per_page=12):
        """Flexible exam listing used by services to build role-aware views."""
        statement = db.select(Exam).order_by(Exam.start_at.desc(), Exam.id.desc())
        if search:
            term = f"%{search.strip()}%"
            statement = statement.where(
                db.or_(Exam.title.ilike(term), Exam.description.ilike(term))
            )
        if course_id is not None:
            statement = statement.where(Exam.course_id == course_id)
        if status:
            statement = statement.where(Exam.status == status)
        if teacher_id is not None:
            statement = statement.where(Exam.teacher_id == teacher_id)
        if student_course_ids is not None:
            statement = statement.where(Exam.course_id.in_(student_course_ids))
            statement = statement.where(Exam.status.in_(["published", "closed"]))
        if phases:
            from ..utils import utcnow

            now = utcnow()
            conditions = []
            if "upcoming" in phases:
                conditions.append(db.and_(Exam.status == "published", Exam.start_at > now))
            if "active" in phases:
                conditions.append(db.and_(Exam.status == "published", Exam.start_at <= now, Exam.end_at >= now))
            if "ended" in phases:
                conditions.append(db.or_(Exam.status == "closed", Exam.end_at < now))
            if conditions:
                statement = statement.where(db.or_(*conditions))
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def get_exam_question(exam_id, question_id):
        return db.session.scalar(
            db.select(ExamQuestion).where(
                ExamQuestion.exam_id == exam_id, ExamQuestion.question_id == question_id
            )
        )

    @staticmethod
    def get_exam_question_by_id(exam_question_id):
        return db.session.get(ExamQuestion, exam_question_id)

    @staticmethod
    def add_exam_question(exam_question):
        db.session.add(exam_question)
        return exam_question

    @staticmethod
    def delete_exam_question(exam_question):
        db.session.delete(exam_question)

    @staticmethod
    def max_order_index(exam_id):
        value = db.session.scalar(
            db.select(db.func.max(ExamQuestion.order_index)).where(ExamQuestion.exam_id == exam_id)
        )
        return int(value) if value is not None else -1

    # ---- Attempts ----------------------------------------------------
    @staticmethod
    def get_attempt(attempt_id):
        return db.session.get(ExamAttempt, attempt_id)

    @staticmethod
    def get_attempt_for_student(exam_id, student_id):
        return db.session.scalar(
            db.select(ExamAttempt).where(
                ExamAttempt.exam_id == exam_id, ExamAttempt.student_id == student_id
            )
        )

    @staticmethod
    def add_attempt(attempt):
        db.session.add(attempt)
        return attempt

    @staticmethod
    def delete_attempt(attempt):
        db.session.delete(attempt)

    @staticmethod
    def list_attempts_for_exam(exam_id, page=None, per_page=None):
        statement = (
            db.select(ExamAttempt)
            .where(ExamAttempt.exam_id == exam_id)
            .order_by(ExamAttempt.submitted_at.desc().nullslast(), ExamAttempt.id.desc())
        )
        if page is None:
            return list(db.session.execute(statement).scalars().all())
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def list_attempts_for_student(student_id):
        statement = (
            db.select(ExamAttempt)
            .where(ExamAttempt.student_id == student_id)
            .order_by(ExamAttempt.started_at.desc(), ExamAttempt.id.desc())
        )
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def count_pending_for_teacher(teacher_id=None):
        statement = db.select(db.func.count(ExamAttempt.id)).join(Exam, ExamAttempt.exam_id == Exam.id).where(
            ExamAttempt.status == "submitted"
        )
        if teacher_id is not None:
            statement = statement.where(Exam.teacher_id == teacher_id)
        return int(db.session.scalar(statement) or 0)

    @staticmethod
    def get_answer(answer_id):
        return db.session.get(AttemptAnswer, answer_id)

    @staticmethod
    def add_answer(answer):
        db.session.add(answer)
        return answer

    @staticmethod
    def get_answer_for_question(attempt_id, question_id):
        return db.session.scalar(
            db.select(AttemptAnswer).where(
                AttemptAnswer.attempt_id == attempt_id, AttemptAnswer.question_id == question_id
            )
        )

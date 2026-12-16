"""Data-access methods for the question bank."""
from ..extensions import db
from ..models import ExamQuestion, Question
from .base import paginate_statement


class QuestionRepository:
    @staticmethod
    def get(question_id):
        return db.session.get(Question, question_id)

    @staticmethod
    def add(question):
        db.session.add(question)
        return question

    @staticmethod
    def delete(question):
        db.session.delete(question)

    @staticmethod
    def paginate(search="", course_id=None, qtype="", difficulty="", teacher_id=None, page=1, per_page=10):
        statement = db.select(Question).order_by(Question.updated_at.desc(), Question.id.desc())
        if search:
            term = f"%{search.strip()}%"
            statement = statement.where(
                db.or_(Question.stem.ilike(term), Question.explanation.ilike(term))
            )
        if course_id is not None:
            statement = statement.where(Question.course_id == course_id)
        if qtype:
            statement = statement.where(Question.type == qtype)
        if difficulty:
            statement = statement.where(Question.difficulty == difficulty)
        if teacher_id is not None:
            statement = statement.where(Question.teacher_id == teacher_id)
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def is_used_in_exam(question_id):
        return db.session.scalar(
            db.select(db.func.count(ExamQuestion.id)).where(ExamQuestion.question_id == question_id)
        ) > 0

    @staticmethod
    def usage_counts():
        rows = db.session.execute(
            db.select(ExamQuestion.question_id, db.func.count(ExamQuestion.id)).group_by(
                ExamQuestion.question_id
            )
        ).all()
        return {question_id: count for question_id, count in rows}

    @staticmethod
    def count_for_teacher(teacher_id=None):
        statement = db.select(db.func.count(Question.id))
        if teacher_id is not None:
            statement = statement.where(Question.teacher_id == teacher_id)
        return int(db.session.scalar(statement) or 0)

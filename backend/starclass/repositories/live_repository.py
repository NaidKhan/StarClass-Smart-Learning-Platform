"""Data-access methods for live sessions and live chat messages."""
from ..extensions import db
from ..models import Course, Enrollment, LiveMessage, LiveParticipantState, LiveSession
from .base import paginate_statement


class LiveRepository:
    @staticmethod
    def get(session_id):
        return db.session.get(LiveSession, session_id)

    @staticmethod
    def add(session):
        db.session.add(session)
        return session

    @staticmethod
    def delete(session):
        db.session.delete(session)

    @staticmethod
    def get_by_meeting_code(code):
        return db.session.scalar(db.select(LiveSession).where(LiveSession.meeting_code == code))

    @staticmethod
    def paginate(search="", course_id=None, status="", teacher_id=None, student_id=None, page=1, per_page=12):
        statement = db.select(LiveSession).order_by(LiveSession.start_at.desc(), LiveSession.id.desc())
        if search:
            term = f"%{search.strip()}%"
            statement = statement.where(
                db.or_(LiveSession.title.ilike(term), LiveSession.description.ilike(term))
            )
        if course_id is not None:
            statement = statement.where(LiveSession.course_id == course_id)
        if status:
            statement = statement.where(LiveSession.status == status)
        if teacher_id is not None:
            statement = statement.where(LiveSession.teacher_id == teacher_id)
        if student_id is not None:
            statement = statement.join(Enrollment, Enrollment.course_id == LiveSession.course_id).where(
                Enrollment.student_id == student_id
            )
            statement = statement.join(Course, Course.id == LiveSession.course_id).where(
                Course.status == "published"
            )
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def list_for_teacher(teacher_id, limit=None):
        statement = db.select(LiveSession).where(LiveSession.teacher_id == teacher_id).order_by(
            LiveSession.start_at.asc()
        )
        if limit:
            statement = statement.limit(limit)
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def messages_after(session_id, after_id=0):
        statement = (
            db.select(LiveMessage)
            .where(LiveMessage.session_id == session_id, LiveMessage.id > after_id)
            .order_by(LiveMessage.id.asc())
        )
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def add_message(message):
        db.session.add(message)
        return message

    @staticmethod
    def get_participant_state(session_id, user_id):
        return db.session.scalar(
            db.select(LiveParticipantState).where(
                LiveParticipantState.session_id == session_id,
                LiveParticipantState.user_id == user_id,
            )
        )

    @staticmethod
    def add_participant_state(state):
        db.session.add(state)
        return state

    @staticmethod
    def count_live():
        return int(db.session.scalar(db.select(db.func.count(LiveSession.id)).where(LiveSession.status == "live")) or 0)

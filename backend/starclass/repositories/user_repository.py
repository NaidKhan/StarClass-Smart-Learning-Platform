"""Data-access methods for users."""
from ..extensions import db
from ..models import User
from .base import paginate_statement


class UserRepository:
    @staticmethod
    def get(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_email(email):
        return db.session.scalar(db.select(User).where(User.email == email.lower()))

    @staticmethod
    def get_by_student_no(student_no):
        if not student_no:
            return None
        return db.session.scalar(db.select(User).where(User.student_no == student_no))

    @staticmethod
    def add(user):
        db.session.add(user)
        return user

    @staticmethod
    def delete(user):
        db.session.delete(user)

    @staticmethod
    def paginate(search="", role="", status="", page=1, per_page=12):
        statement = db.select(User).order_by(User.created_at.desc(), User.id.desc())
        if search:
            term = f"%{search.strip()}%"
            statement = statement.where(
                db.or_(User.full_name.ilike(term), User.email.ilike(term), User.student_no.ilike(term))
            )
        if role:
            statement = statement.where(User.role == role)
        if status:
            statement = statement.where(User.status == status)
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def list_by_role(role, active_only=False):
        statement = db.select(User).where(User.role == role).order_by(User.full_name.asc())
        if active_only:
            statement = statement.where(User.status == "active")
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def recent(limit=6):
        statement = db.select(User).order_by(User.created_at.desc(), User.id.desc()).limit(limit)
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def count_by_role():
        rows = db.session.execute(
            db.select(User.role, db.func.count(User.id)).group_by(User.role)
        ).all()
        return {role: count for role, count in rows}

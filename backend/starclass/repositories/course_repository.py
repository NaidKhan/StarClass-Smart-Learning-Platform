"""Data-access methods for courses, enrollments, chapters and announcements."""
from ..extensions import db
from ..models import (
    Announcement,
    Chapter,
    Course,
    Discussion,
    DiscussionReply,
    Enrollment,
)
from .base import paginate_statement


class CourseRepository:
    @staticmethod
    def get(course_id):
        return db.session.get(Course, course_id)

    @staticmethod
    def get_by_code(code):
        return db.session.scalar(db.select(Course).where(Course.code == code.upper()))

    @staticmethod
    def add(course):
        db.session.add(course)
        return course

    @staticmethod
    def delete(course):
        db.session.delete(course)

    @staticmethod
    def paginate(search="", category="", status="", teacher_id=None, student_id=None, page=1, per_page=12):
        statement = db.select(Course).order_by(Course.updated_at.desc(), Course.id.desc())
        if search:
            term = f"%{search.strip()}%"
            statement = statement.where(
                db.or_(Course.title.ilike(term), Course.code.ilike(term), Course.description.ilike(term))
            )
        if category:
            statement = statement.where(Course.category == category)
        if status:
            statement = statement.where(Course.status == status)
        if teacher_id is not None:
            statement = statement.where(Course.teacher_id == teacher_id)
        if student_id is not None:
            statement = statement.join(Enrollment, Enrollment.course_id == Course.id).where(
                Enrollment.student_id == student_id, Course.status != "draft"
            )
        return paginate_statement(statement, page, per_page)

    @staticmethod
    def list_featured(limit=6):
        statement = (
            db.select(Course)
            .where(Course.status == "published")
            .order_by(Course.created_at.desc())
            .limit(limit)
        )
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def list_all_published():
        statement = db.select(Course).where(Course.status == "published").order_by(Course.title.asc())
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def list_by_teacher(teacher_id):
        statement = db.select(Course).where(Course.teacher_id == teacher_id).order_by(Course.updated_at.desc())
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def list_all():
        return list(db.session.execute(db.select(Course).order_by(Course.title.asc())).scalars().all())

    @staticmethod
    def count_by_category():
        rows = db.session.execute(
            db.select(Course.category, db.func.count(Course.id)).group_by(Course.category)
        ).all()
        return {category: count for category, count in rows}

    # ---- Enrollments -------------------------------------------------
    @staticmethod
    def get_enrollment(course_id, student_id):
        return db.session.scalar(
            db.select(Enrollment).where(
                Enrollment.course_id == course_id, Enrollment.student_id == student_id
            )
        )

    @staticmethod
    def list_enrollments(student_id):
        statement = (
            db.select(Enrollment)
            .where(Enrollment.student_id == student_id)
            .order_by(Enrollment.enrolled_at.desc())
        )
        return list(db.session.execute(statement).scalars().all())

    @staticmethod
    def enrolled_course_ids(student_id):
        rows = db.session.execute(
            db.select(Enrollment.course_id).where(Enrollment.student_id == student_id)
        ).scalars().all()
        return list(rows)

    @staticmethod
    def add_enrollment(enrollment):
        db.session.add(enrollment)
        return enrollment

    @staticmethod
    def delete_enrollment(enrollment):
        db.session.delete(enrollment)

    # ---- Chapters ----------------------------------------------------
    @staticmethod
    def get_chapter(chapter_id):
        return db.session.get(Chapter, chapter_id)

    @staticmethod
    def add_chapter(chapter):
        db.session.add(chapter)
        return chapter

    @staticmethod
    def delete_chapter(chapter):
        db.session.delete(chapter)

    # ---- Announcements ----------------------------------------------
    @staticmethod
    def get_announcement(announcement_id):
        return db.session.get(Announcement, announcement_id)

    @staticmethod
    def add_announcement(announcement):
        db.session.add(announcement)
        return announcement

    @staticmethod
    def delete_announcement(announcement):
        db.session.delete(announcement)

    # ---- Discussions -------------------------------------------------
    @staticmethod
    def get_discussion(discussion_id):
        return db.session.get(Discussion, discussion_id)

    @staticmethod
    def add_discussion(discussion):
        db.session.add(discussion)
        return discussion

    @staticmethod
    def delete_discussion(discussion):
        db.session.delete(discussion)

    @staticmethod
    def get_reply(reply_id):
        return db.session.get(DiscussionReply, reply_id)

    @staticmethod
    def add_reply(reply):
        db.session.add(reply)
        return reply

    @staticmethod
    def delete_reply(reply):
        db.session.delete(reply)

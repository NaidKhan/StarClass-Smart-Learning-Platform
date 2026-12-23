"""SQLAlchemy ORM models for StarClass.

The schema is normalized to Third Normal Form (3NF). Every relationship is
enforced with foreign keys at the database level (SQLite PRAGMA foreign_keys=ON).
"""
from .extensions import db
from .utils import utcnow


class User(db.Model):
    __tablename__ = "users"
    __table_args__ = (
        db.CheckConstraint("role IN ('student','teacher','admin')", name="ck_users_role"),
        db.CheckConstraint("status IN ('active','blocked')", name="ck_users_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student", index=True)
    status = db.Column(db.String(20), nullable=False, default="active")
    student_no = db.Column(db.String(40), unique=True, nullable=True)
    bio = db.Column(db.String(300), nullable=False, default="")
    avatar_color = db.Column(db.String(20), nullable=False, default="indigo")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (
        db.CheckConstraint("status IN ('draft','published','archived')", name="ck_courses_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False, index=True)
    code = db.Column(db.String(24), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    category = db.Column(db.String(60), nullable=False, index=True)
    cover_color = db.Column(db.String(20), nullable=False, default="indigo")
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    status = db.Column(db.String(20), nullable=False, default="draft", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")
    chapters = db.relationship(
        "Chapter", back_populates="course", cascade="all, delete-orphan",
        order_by="Chapter.order_index, Chapter.id",
    )
    enrollments = db.relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")
    questions = db.relationship("Question", back_populates="course", cascade="all, delete-orphan")
    exams = db.relationship("Exam", back_populates="course", cascade="all, delete-orphan")
    live_sessions = db.relationship("LiveSession", back_populates="course", cascade="all, delete-orphan")
    announcements = db.relationship("Announcement", back_populates="course", cascade="all, delete-orphan")
    discussions = db.relationship("Discussion", back_populates="course", cascade="all, delete-orphan")


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = (
        db.UniqueConstraint("course_id", "student_id", name="uq_enrollments_course_student"),
    )

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    enrolled_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    course = db.relationship("Course", back_populates="enrollments")
    student = db.relationship("User", foreign_keys=[student_id], lazy="joined")


class Chapter(db.Model):
    __tablename__ = "chapters"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(160), nullable=False)
    content = db.Column(db.Text, nullable=False, default="")
    resource_url = db.Column(db.String(500), nullable=False, default="")
    material_file = db.Column(db.String(255), nullable=False, default="")
    material_title = db.Column(db.String(160), nullable=False, default="")
    order_index = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    course = db.relationship("Course", back_populates="chapters")


class Question(db.Model):
    __tablename__ = "questions"
    __table_args__ = (
        db.CheckConstraint(
            "type IN ('single_choice','multiple_choice','true_false','short_answer')",
            name="ck_questions_type",
        ),
        db.CheckConstraint("difficulty IN ('easy','medium','hard')", name="ck_questions_difficulty"),
    )

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    type = db.Column(db.String(24), nullable=False, index=True)
    difficulty = db.Column(db.String(12), nullable=False, default="medium", index=True)
    stem = db.Column(db.Text, nullable=False)
    correct_answer = db.Column(db.Text, nullable=False, default="")
    explanation = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    course = db.relationship("Course", back_populates="questions", lazy="joined")
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")
    options = db.relationship(
        "QuestionOption", back_populates="question", cascade="all, delete-orphan",
        order_by="QuestionOption.option_key",
    )


class QuestionOption(db.Model):
    __tablename__ = "question_options"
    __table_args__ = (
        db.UniqueConstraint("question_id", "option_key", name="uq_question_options_key"),
    )

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(
        db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    option_key = db.Column(db.String(4), nullable=False)
    option_text = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)

    question = db.relationship("Question", back_populates="options")


class Exam(db.Model):
    __tablename__ = "exams"
    __table_args__ = (
        db.CheckConstraint("status IN ('draft','published','closed')", name="ck_exams_status"),
        db.CheckConstraint("duration_minutes > 0", name="ck_exams_duration"),
    )

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    title = db.Column(db.String(160), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    start_at = db.Column(db.DateTime, nullable=False)
    end_at = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False, default=60)
    pass_score = db.Column(db.Integer, nullable=False, default=60)
    status = db.Column(db.String(20), nullable=False, default="draft", index=True)
    shuffle_questions = db.Column(db.Boolean, nullable=False, default=False)
    show_answers = db.Column(db.Boolean, nullable=False, default=True)
    results_released = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    course = db.relationship("Course", back_populates="exams", lazy="joined")
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")
    exam_questions = db.relationship(
        "ExamQuestion", back_populates="exam", cascade="all, delete-orphan",
        order_by="ExamQuestion.order_index, ExamQuestion.id",
    )
    attempts = db.relationship("ExamAttempt", back_populates="exam", cascade="all, delete-orphan")


class ExamQuestion(db.Model):
    __tablename__ = "exam_questions"
    __table_args__ = (
        db.UniqueConstraint("exam_id", "question_id", name="uq_exam_questions_exam_question"),
        db.CheckConstraint("points > 0", name="ck_exam_questions_points"),
    )

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(
        db.Integer, db.ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_id = db.Column(
        db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    points = db.Column(db.Integer, nullable=False, default=5)
    order_index = db.Column(db.Integer, nullable=False, default=0)

    exam = db.relationship("Exam", back_populates="exam_questions")
    question = db.relationship("Question", lazy="joined")


class ExamAttempt(db.Model):
    __tablename__ = "exam_attempts"
    __table_args__ = (
        db.UniqueConstraint("exam_id", "student_id", name="uq_exam_attempts_exam_student"),
        db.CheckConstraint(
            "status IN ('in_progress','submitted','graded')", name="ck_exam_attempts_status"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(
        db.Integer, db.ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    started_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    submitted_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="in_progress", index=True)
    objective_score = db.Column(db.Float, nullable=False, default=0.0)
    subjective_score = db.Column(db.Float, nullable=False, default=0.0)
    score = db.Column(db.Float, nullable=False, default=0.0)
    tab_switch_count = db.Column(db.Integer, nullable=False, default=0)
    graded_by = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    graded_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    exam = db.relationship("Exam", back_populates="attempts", lazy="joined")
    student = db.relationship("User", foreign_keys=[student_id], lazy="joined")
    grader = db.relationship("User", foreign_keys=[graded_by], lazy="joined")
    answers = db.relationship(
        "AttemptAnswer", back_populates="attempt", cascade="all, delete-orphan",
        order_by="AttemptAnswer.id",
    )


class AttemptAnswer(db.Model):
    __tablename__ = "attempt_answers"
    __table_args__ = (
        db.UniqueConstraint("attempt_id", "question_id", name="uq_attempt_answers_attempt_question"),
    )

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(
        db.Integer, db.ForeignKey("exam_attempts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    question_id = db.Column(
        db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    answer_text = db.Column(db.Text, nullable=True)
    is_correct = db.Column(db.Boolean, nullable=True)
    points_awarded = db.Column(db.Float, nullable=False, default=0.0)
    graded = db.Column(db.Boolean, nullable=False, default=False)
    teacher_feedback = db.Column(db.Text, nullable=False, default="")
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    attempt = db.relationship("ExamAttempt", back_populates="answers")
    question = db.relationship("Question", lazy="joined")


class LiveSession(db.Model):
    __tablename__ = "live_sessions"
    __table_args__ = (
        db.CheckConstraint("status IN ('scheduled','live','ended')", name="ck_live_sessions_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    title = db.Column(db.String(160), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    start_at = db.Column(db.DateTime, nullable=False)
    end_at = db.Column(db.DateTime, nullable=False)
    meeting_code = db.Column(db.String(24), unique=True, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="scheduled", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    course = db.relationship("Course", back_populates="live_sessions", lazy="joined")
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")
    messages = db.relationship(
        "LiveMessage", back_populates="session", cascade="all, delete-orphan",
        order_by="LiveMessage.id",
    )
    participant_states = db.relationship(
        "LiveParticipantState", back_populates="session", cascade="all, delete-orphan",
    )


class LiveParticipantState(db.Model):
    """Per-session microphone/camera/hand state for a participant (student or host)."""

    __tablename__ = "live_participant_states"
    __table_args__ = (
        db.UniqueConstraint("session_id", "user_id", name="uq_live_participant_states_session_user"),
    )

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("live_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    is_muted = db.Column(db.Boolean, nullable=False, default=False)
    is_video_on = db.Column(db.Boolean, nullable=False, default=True)
    hand_raised = db.Column(db.Boolean, nullable=False, default=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    session = db.relationship("LiveSession", back_populates="participant_states")
    user = db.relationship("User", foreign_keys=[user_id], lazy="joined")


class LiveMessage(db.Model):
    __tablename__ = "live_messages"
    __table_args__ = (
        db.CheckConstraint(
            "message_type IN ('chat','question','answer')", name="ck_live_messages_type"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(
        db.Integer, db.ForeignKey("live_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(16), nullable=False, default="chat")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    session = db.relationship("LiveSession", back_populates="messages")
    user = db.relationship("User", foreign_keys=[user_id], lazy="joined")


class Announcement(db.Model):
    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(180), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    course = db.relationship("Course", back_populates="announcements", lazy="joined")
    author = db.relationship("User", foreign_keys=[author_id], lazy="joined")


class Discussion(db.Model):
    __tablename__ = "discussions"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(180), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    course = db.relationship("Course", back_populates="discussions", lazy="joined")
    author = db.relationship("User", foreign_keys=[author_id], lazy="joined")
    replies = db.relationship(
        "DiscussionReply", back_populates="discussion", cascade="all, delete-orphan",
        order_by="DiscussionReply.created_at",
    )


class DiscussionReply(db.Model):
    __tablename__ = "discussion_replies"

    id = db.Column(db.Integer, primary_key=True)
    discussion_id = db.Column(
        db.Integer, db.ForeignKey("discussions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    discussion = db.relationship("Discussion", back_populates="replies")
    author = db.relationship("User", foreign_keys=[author_id], lazy="joined")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action = db.Column(db.String(80), nullable=False, index=True)
    entity_type = db.Column(db.String(40), nullable=False, default="system")
    entity_id = db.Column(db.Integer, nullable=True)
    detail = db.Column(db.String(500), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    user = db.relationship("User", foreign_keys=[user_id], lazy="joined")

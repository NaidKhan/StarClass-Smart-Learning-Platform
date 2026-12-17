"""Question bank business logic (CRUD + validation + search/filter)."""
import re

from ..errors import ApiError
from ..extensions import db
from ..models import Course, Question, QuestionOption
from ..grading import normalize_true_false
from ..repositories import CourseRepository, QuestionRepository
from ..serializers import serialize_question
from ..utils import (
    DIFFICULTIES,
    QUESTION_TYPES,
    choice,
    optional_text,
    parse_int,
    required_text,
)
from .common import record_audit

OPTION_KEY_RE = re.compile(r"^[A-Z]$")


def _validate_course_for_question(user, course_id):
    course = CourseRepository.get(course_id)
    if course is None:
        raise ApiError("Course not found.", 404, 40402)
    if user.role != "admin" and course.teacher_id != user.id:
        raise ApiError("You can only manage questions for your own courses.", 403, 40301)
    return course


def _parse_question_payload(data, existing=None):
    """Validate and normalize fields shared by create and update."""
    qtype = choice(
        data.get("type", existing.type if existing else None),
        QUESTION_TYPES, "type", "Question type",
    )
    difficulty = choice(
        data.get("difficulty", existing.difficulty if existing else "medium"),
        DIFFICULTIES, "difficulty", "Difficulty",
    )
    stem = required_text(data, "stem", "Question stem", 3, 5000)
    explanation = optional_text(data, "explanation", "Explanation", 3000)

    parsed = {"type": qtype, "difficulty": difficulty, "stem": stem, "explanation": explanation,
              "correct_answer": "", "options": []}

    if qtype in ("single_choice", "multiple_choice"):
        raw_options = data.get("options")
        if not isinstance(raw_options, list) or len(raw_options) < 2:
            raise ApiError("Choice questions require at least two options.", 400)
        if len(raw_options) > 6:
            raise ApiError("A question can have at most six options.", 400)
        options = []
        seen_keys = set()
        for index, raw in enumerate(raw_options):
            if not isinstance(raw, dict):
                raise ApiError("Each option must be an object with text and is_correct.", 400)
            key = str(raw.get("key") or chr(65 + index)).strip().upper()
            if not OPTION_KEY_RE.match(key):
                raise ApiError("Option keys must be single letters A-F.", 400)
            if key in seen_keys:
                raise ApiError(f"Duplicate option key: {key}.", 400)
            seen_keys.add(key)
            text = str(raw.get("text") or "").strip()
            if not text:
                raise ApiError(f"Option {key} text is required.", 400)
            if len(text) > 500:
                raise ApiError(f"Option {key} text must not exceed 500 characters.", 400)
            options.append({"key": key, "text": text, "is_correct": bool(raw.get("is_correct"))})
        correct_count = sum(1 for item in options if item["is_correct"])
        if qtype == "single_choice" and correct_count != 1:
            raise ApiError("A single choice question must have exactly one correct option.", 400)
        if qtype == "multiple_choice" and correct_count < 1:
            raise ApiError("A multiple choice question must have at least one correct option.", 400)
        parsed["options"] = sorted(options, key=lambda item: item["key"])
    elif qtype == "true_false":
        correct = normalize_true_false(data.get("correct_answer"))
        if correct is None:
            raise ApiError("True / False questions require correct_answer to be true or false.", 400)
        parsed["correct_answer"] = correct
    else:  # short_answer
        parsed["correct_answer"] = optional_text(data, "correct_answer", "Reference answer", 5000)
    return parsed


def _apply_payload(question, parsed):
    question.type = parsed["type"]
    question.difficulty = parsed["difficulty"]
    question.stem = parsed["stem"]
    question.explanation = parsed["explanation"]
    question.correct_answer = parsed["correct_answer"]
    # Delete existing option rows first so replacing options never violates the
    # UNIQUE(question_id, option_key) constraint during flush.
    question.options.clear()
    db.session.flush()
    question.options = [
        QuestionOption(option_key=item["key"], option_text=item["text"], is_correct=item["is_correct"])
        for item in parsed["options"]
    ]


def _get_question_or_404(question_id):
    question = QuestionRepository.get(question_id)
    if question is None:
        raise ApiError("Question not found.", 404, 40408)
    return question


def _ensure_can_manage(user, question):
    if user.role == "admin" or question.teacher_id == user.id:
        return
    raise ApiError("You do not have permission to modify this question.", 403, 40301)


class QuestionService:
    @staticmethod
    def list_questions(user, args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=10)
        search = (args.get("search") or "").strip()
        qtype = (args.get("type") or "").strip()
        difficulty = (args.get("difficulty") or "").strip()
        course_id = None
        if args.get("course_id"):
            course_id = parse_int(args.get("course_id"), "course_id", 1)
        if qtype and qtype not in QUESTION_TYPES:
            raise ApiError("Invalid question type filter.", 400)
        if difficulty and difficulty not in DIFFICULTIES:
            raise ApiError("Invalid difficulty filter.", 400)
        teacher_id = None if user.role == "admin" and not args.get("mine") else (
            user.id if user.role == "teacher" else None
        )
        if user.role == "teacher":
            teacher_id = user.id
        rows, total = QuestionRepository.paginate(
            search=search, course_id=course_id, qtype=qtype, difficulty=difficulty,
            teacher_id=teacher_id, page=page, per_page=per_page,
        )
        usage = QuestionRepository.usage_counts()
        items = [serialize_question(q, include_answer=True, usage_count=usage.get(q.id, 0)) for q in rows]
        return {"items": items, "total": total, "page": page, "per_page": per_page,
                "pages": (total + per_page - 1) // per_page if per_page else 0}

    @staticmethod
    def get_question(user, question_id):
        question = _get_question_or_404(question_id)
        _ensure_can_manage(user, question)
        usage = QuestionRepository.usage_counts().get(question.id, 0)
        return serialize_question(question, include_answer=True, usage_count=usage)

    @staticmethod
    def create_question(user, data):
        course_id = parse_int(data.get("course_id"), "course_id", 1)
        course = _validate_course_for_question(user, course_id)
        parsed = _parse_question_payload(data)
        question = Question(
            course_id=course.id,
            teacher_id=course.teacher_id if user.role == "admin" else user.id,
            type=parsed["type"], difficulty=parsed["difficulty"], stem=parsed["stem"],
            correct_answer=parsed["correct_answer"], explanation=parsed["explanation"],
        )
        _apply_payload(question, parsed)
        QuestionRepository.add(question)
        db.session.flush()
        record_audit(user, "question.created", "question", question.id, f"Question added to {course.code}")
        db.session.commit()
        return serialize_question(question, include_answer=True, usage_count=0)

    @staticmethod
    def update_question(user, question_id, data):
        question = _get_question_or_404(question_id)
        _ensure_can_manage(user, question)
        if "course_id" in data:
            new_course_id = parse_int(data.get("course_id"), "course_id", 1)
            if new_course_id != question.course_id:
                new_course = _validate_course_for_question(user, new_course_id)
                if QuestionRepository.is_used_in_exam(question.id):
                    raise ApiError("A question used in an exam cannot be moved to another course.", 409, 40905)
                question.course_id = new_course.id
                question.course = new_course
                if user.role == "admin":
                    question.teacher_id = new_course.teacher_id
        parsed = _parse_question_payload(data, existing=question)
        if parsed["type"] != question.type and QuestionRepository.is_used_in_exam(question.id):
            raise ApiError("Question type cannot be changed while it is used in an exam.", 409, 40905)
        _apply_payload(question, parsed)
        record_audit(user, "question.updated", "question", question.id, "Question updated")
        db.session.commit()
        usage = QuestionRepository.usage_counts().get(question.id, 0)
        return serialize_question(question, include_answer=True, usage_count=usage)

    @staticmethod
    def delete_question(user, question_id):
        question = _get_question_or_404(question_id)
        _ensure_can_manage(user, question)
        if QuestionRepository.is_used_in_exam(question.id):
            raise ApiError("This question is used in one or more exams and cannot be deleted.", 409, 40905)
        QuestionRepository.delete(question)
        record_audit(user, "question.deleted", "question", question_id, "Question deleted from bank")
        db.session.commit()

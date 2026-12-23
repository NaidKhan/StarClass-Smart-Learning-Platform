"""Exam lifecycle, delivery, submission, auto-grading and manual grading logic."""
import random

from ..errors import ApiError
from ..extensions import db
from ..grading import grade_objective, is_objective
from ..models import AttemptAnswer, Exam, ExamAttempt, ExamQuestion
from ..repositories import (
    CourseRepository,
    ExamRepository,
    QuestionRepository,
)
from ..serializers import (
    exam_total_points,
    request_phase,
    serialize_attempt_detail,
    serialize_attempt_summary,
    serialize_exam_detail,
    serialize_exam_summary,
)
from ..utils import (
    EXAM_STATUSES,
    choice,
    optional_text,
    parse_bool,
    parse_datetime,
    parse_int,
    required_text,
    to_iso,
    utcnow,
)
from .common import record_audit


def _get_exam_or_404(exam_id):
    exam = ExamRepository.get(exam_id)
    if exam is None:
        raise ApiError("Exam not found.", 404, 40409)
    return exam


def _ensure_exam_manager(user, exam):
    if user.role == "admin" or exam.teacher_id == user.id:
        return
    raise ApiError("You do not have permission to manage this exam.", 403, 40301)


def _course_for_exam(user, data, existing=None):
    course_id = data.get("course_id", existing.course_id if existing else None)
    course_id = parse_int(course_id, "course_id", 1)
    course = CourseRepository.get(course_id)
    if course is None:
        raise ApiError("Course not found.", 404, 40402)
    if user.role != "admin" and course.teacher_id != user.id:
        raise ApiError("You can only create exams for your own courses.", 403, 40301)
    return course


def _parse_exam_payload(data, user, existing=None):
    course = _course_for_exam(user, data, existing) if (existing is None or "course_id" in data) else existing.course
    title = required_text(data, "title", "Exam title", 3, 160) if (existing is None or "title" in data) else existing.title
    description = optional_text(data, "description", "Description", 5000) if (existing is None or "description" in data) else existing.description

    if existing is None:
        start_at = parse_datetime(data.get("start_at"), "start_at")
        end_at = parse_datetime(data.get("end_at"), "end_at")
        duration = parse_int(data.get("duration_minutes", 60), "duration_minutes", 1, 600)
        pass_score = parse_int(data.get("pass_score", 60), "pass_score", 0, 100)
    else:
        start_at = parse_datetime(data.get("start_at"), "start_at") if "start_at" in data else existing.start_at
        end_at = parse_datetime(data.get("end_at"), "end_at") if "end_at" in data else existing.end_at
        duration = parse_int(data.get("duration_minutes", existing.duration_minutes), "duration_minutes", 1, 600)
        pass_score = parse_int(data.get("pass_score", existing.pass_score), "pass_score", 0, 100)
    if end_at <= start_at:
        raise ApiError("Exam end time must be after the start time.", 400)

    shuffle = parse_bool(data.get("shuffle_questions", existing.shuffle_questions if existing else False))
    show_answers = parse_bool(data.get("show_answers", existing.show_answers if existing else True))
    return {
        "course": course, "title": title, "description": description,
        "start_at": start_at, "end_at": end_at, "duration_minutes": duration,
        "pass_score": pass_score, "shuffle_questions": shuffle, "show_answers": show_answers,
    }


def _exam_analytics(exam):
    attempts = list(exam.attempts)
    total_points = exam_total_points(exam)
    graded = [a for a in attempts if a.status == "graded"]
    submitted = [a for a in attempts if a.status in ("submitted", "graded")]
    percentages = [((a.score / total_points) * 100) if total_points else 0 for a in graded]
    passed = len([p for p in percentages if p >= exam.pass_score])
    return {
        "total_attempts": len(attempts),
        "submitted_count": len(submitted),
        "graded_count": len(graded),
        "pending_grading_count": len([a for a in attempts if a.status == "submitted"]),
        "in_progress_count": len([a for a in attempts if a.status == "in_progress"]),
        "average_score": round(sum(a.score for a in graded) / len(graded), 2) if graded else None,
        "average_percentage": round(sum(percentages) / len(percentages), 1) if percentages else None,
        "highest_percentage": round(max(percentages), 1) if percentages else None,
        "lowest_percentage": round(min(percentages), 1) if percentages else None,
        "pass_rate": round((passed / len(graded)) * 100, 1) if graded else None,
        "passed_count": passed,
    }


def _attempt_payload(attempt, exam):
    """Build the question payload shown to a student while an attempt is in progress."""
    items = sorted(exam.exam_questions, key=lambda eq: (eq.order_index, eq.id))
    if exam.shuffle_questions:
        rng = random.Random(attempt.id * 7919 + exam.id)
        items = list(items)
        rng.shuffle(items)
    questions = []
    for index, eq in enumerate(items):
        question = eq.question
        questions.append({
            "id": question.id,
            "exam_question_id": eq.id,
            "order_index": index,
            "type": question.type,
            "difficulty": question.difficulty,
            "stem": question.stem,
            "options": [
                {"key": option.option_key, "text": option.option_text}
                for option in sorted(question.options, key=lambda item: item.option_key)
            ],
            "points": eq.points,
        })
    return {
        "attempt": {
            "id": attempt.id,
            "started_at": to_iso(attempt.started_at),
            "expires_at": to_iso(attempt.expires_at),
            "status": attempt.status,
            "tab_switch_count": attempt.tab_switch_count,
        },
        "server_now": to_iso(utcnow()),
        "exam": {
            "id": exam.id,
            "title": exam.title,
            "description": exam.description,
            "duration_minutes": exam.duration_minutes,
            "pass_score": exam.pass_score,
            "show_answers": bool(exam.show_answers),
            "shuffle_questions": bool(exam.shuffle_questions),
            "results_released": bool(exam.results_released),
            "total_points": exam_total_points(exam),
            "course": {"id": exam.course.id, "title": exam.course.title, "code": exam.course.code},
        },
        "saved_answers": {
            answer.question_id: answer.answer_text
            for answer in attempt.answers
            if answer.answer_text not in (None, "")
        },
        "questions": questions,
    }


class ExamService:
    @staticmethod
    def list_exams(user, args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=12)
        search = (args.get("search") or "").strip()
        status = (args.get("status") or "").strip()
        phases_raw = (args.get("phase") or "").strip()
        if status and status not in EXAM_STATUSES:
            raise ApiError("Invalid exam status filter.", 400)
        course_id = parse_int(args.get("course_id"), "course_id", 1) if args.get("course_id") else None

        phases = None
        if phases_raw:
            phases = [item.strip() for item in phases_raw.split(",") if item.strip()]
            invalid = [item for item in phases if item not in ("upcoming", "active", "ended")]
            if invalid:
                raise ApiError("Invalid exam phase filter.", 400)

        teacher_id = None
        student_course_ids = None
        if user.role == "student":
            student_course_ids = CourseRepository.enrolled_course_ids(user.id)
            if not student_course_ids:
                return {"items": [], "total": 0, "page": page, "per_page": per_page, "pages": 0}
            if status and status not in ("published", "closed"):
                status = "published"
        elif user.role == "teacher":
            teacher_id = user.id
        # admin sees every exam

        rows, total = ExamRepository.paginate(
            search=search, course_id=course_id, status=status, phases=phases,
            teacher_id=teacher_id, student_course_ids=student_course_ids,
            page=page, per_page=per_page,
        )
        now = utcnow()
        items = []
        for exam in rows:
            my_attempt = None
            if user.role == "student":
                my_attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
            item = serialize_exam_summary(exam, my_attempt=my_attempt)
            item["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
            items.append(item)
        return {"items": items, "total": total, "page": page, "per_page": per_page,
                "pages": (total + per_page - 1) // per_page if per_page else 0}

    @staticmethod
    def get_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        now = utcnow()
        if user.role == "student":
            if exam.status == "draft":
                raise ApiError("Exam not found.", 404, 40409)
            if not CourseRepository.get_enrollment(exam.course_id, user.id):
                raise ApiError("Enroll in this course to view this exam.", 403, 40301)
            attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
            data = serialize_exam_summary(exam, my_attempt=attempt)
            data["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
            data["can_manage"] = False
            return data

        _ensure_exam_manager(user, exam)
        data = serialize_exam_detail(exam, include_questions=True, include_answer=True)
        data["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
        data["analytics"] = _exam_analytics(exam)
        data["can_manage"] = True
        data["is_locked"] = len(exam.attempts) > 0
        return data

    @staticmethod
    def create_exam(user, data):
        parsed = _parse_exam_payload(data, user)
        exam = Exam(
            course_id=parsed["course"].id, teacher_id=parsed["course"].teacher_id,
            title=parsed["title"], description=parsed["description"],
            start_at=parsed["start_at"], end_at=parsed["end_at"],
            duration_minutes=parsed["duration_minutes"], pass_score=parsed["pass_score"],
            shuffle_questions=parsed["shuffle_questions"], show_answers=parsed["show_answers"],
            status="draft", results_released=False,
        )
        ExamRepository.add(exam)
        db.session.flush()
        record_audit(user, "exam.created", "exam", exam.id, f"Created exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def update_exam(user, exam_id, data):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError(
                "This exam already has student attempts. Only closing the exam is allowed.",
                409, 40906,
            )
        parsed = _parse_exam_payload(data, user, existing=exam)
        exam.course_id = parsed["course"].id
        exam.teacher_id = parsed["course"].teacher_id
        exam.title = parsed["title"]
        exam.description = parsed["description"]
        exam.start_at = parsed["start_at"]
        exam.end_at = parsed["end_at"]
        exam.duration_minutes = parsed["duration_minutes"]
        exam.pass_score = parsed["pass_score"]
        exam.shuffle_questions = parsed["shuffle_questions"]
        exam.show_answers = parsed["show_answers"]
        record_audit(user, "exam.updated", "exam", exam.id, f"Updated exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def delete_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("This exam has attempts and cannot be deleted. Close it instead.", 409, 40907)
        title = exam.title
        ExamRepository.delete(exam)
        record_audit(user, "exam.deleted", "exam", exam_id, f"Deleted exam '{title}'")
        db.session.commit()

    # ---- Exam questions ---------------------------------------------
    @staticmethod
    def add_question(user, exam_id, data):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("Exam questions are locked once students have started the exam.", 409, 40906)
        question_id = parse_int(data.get("question_id"), "question_id", 1)
        question = QuestionRepository.get(question_id)
        if question is None:
            raise ApiError("Question not found.", 404, 40408)
        if question.course_id != exam.course_id:
            raise ApiError("The question must belong to the same course as the exam.", 400)
        if ExamRepository.get_exam_question(exam.id, question.id):
            raise ApiError("This question is already in the exam.", 409, 40908)
        points = parse_int(data.get("points", 5), "points", 1, 100)
        order_index = parse_int(
            data.get("order_index", ExamRepository.max_order_index(exam.id) + 1),
            "order_index", 0, 999,
        )
        ExamRepository.add_exam_question(
            ExamQuestion(exam_id=exam.id, question_id=question.id, points=points, order_index=order_index)
        )
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def update_exam_question(user, exam_id, exam_question_id, data):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("Exam questions are locked once students have started the exam.", 409, 40906)
        eq = ExamRepository.get_exam_question_by_id(exam_question_id)
        if eq is None or eq.exam_id != exam.id:
            raise ApiError("Exam question not found.", 404, 40410)
        if "points" in data:
            eq.points = parse_int(data["points"], "points", 1, 100)
        if "order_index" in data:
            eq.order_index = parse_int(data["order_index"], "order_index", 0, 999)
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def remove_question(user, exam_id, question_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("Exam questions are locked once students have started the exam.", 409, 40906)
        eq = ExamRepository.get_exam_question(exam.id, question_id)
        if eq is None:
            raise ApiError("Exam question not found.", 404, 40410)
        ExamRepository.delete_exam_question(eq)
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def publish_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if not exam.exam_questions:
            raise ApiError("Add at least one question before publishing the exam.", 400)
        if exam.end_at <= utcnow():
            raise ApiError("The exam end time is in the past. Update the schedule first.", 400)
        exam.status = "published"
        record_audit(user, "exam.published", "exam", exam.id, f"Published exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def close_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        exam.status = "closed"
        record_audit(user, "exam.closed", "exam", exam.id, f"Closed exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    # ---- Student delivery -------------------------------------------
    @staticmethod
    def start_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can take exams.", 403, 40301)
        if not CourseRepository.get_enrollment(exam.course_id, user.id):
            raise ApiError("Enroll in this course before taking the exam.", 403, 40301)

        existing = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if existing is not None:
            if existing.status == "in_progress":
                return _attempt_payload(existing, exam)
            raise ApiError("You have already submitted this exam.", 409, 40909)

        now = utcnow()
        if exam.status == "closed":
            raise ApiError("This exam has ended.", 409, 40910)
        if exam.status != "published":
            raise ApiError("This exam is not currently available.", 409, 40910)
        if now < exam.start_at:
            raise ApiError("This exam has not started yet.", 409, 40910)
        if now > exam.end_at:
            raise ApiError("This exam has ended.", 409, 40910)
        if not exam.exam_questions:
            raise ApiError("This exam has no questions yet.", 409, 40910)

        from datetime import timedelta

        expires_at = min(now + timedelta(minutes=exam.duration_minutes), exam.end_at)
        attempt = ExamAttempt(
            exam_id=exam.id, student_id=user.id, started_at=now, expires_at=expires_at,
            status="in_progress", objective_score=0, subjective_score=0, score=0,
        )
        ExamRepository.add_attempt(attempt)
        db.session.commit()
        return _attempt_payload(attempt, exam)

    @staticmethod
    def _parse_answer_map(raw_answers):
        if not isinstance(raw_answers, list):
            raise ApiError("answers must be a list of {question_id, answer} objects.", 400)
        answer_map = {}
        for item in raw_answers:
            if not isinstance(item, dict):
                raise ApiError("Each answer must be an object with question_id and answer.", 400)
            qid = parse_int(item.get("question_id"), "question_id", 1)
            answer_map[qid] = item.get("answer")
        return answer_map

    @staticmethod
    def _finalize_attempt(attempt, exam, answer_map, tab_switch_count=None):
        """Grade the supplied answers and finalize an in-progress attempt."""
        for eq in exam.exam_questions:
            question = eq.question
            normalized, is_correct, _ = grade_objective(question, answer_map.get(question.id))
            if is_objective(question.type):
                points_awarded = float(eq.points) if is_correct else 0.0
                graded = True
            else:
                points_awarded = 0.0
                graded = False
            existing = next((row for row in attempt.answers if row.question_id == question.id), None)
            if existing is None:
                attempt.answers.append(AttemptAnswer(
                    question_id=question.id, answer_text=normalized, is_correct=is_correct,
                    points_awarded=points_awarded, graded=graded, teacher_feedback="",
                ))
            else:
                existing.answer_text = normalized
                existing.is_correct = is_correct
                existing.points_awarded = points_awarded
                existing.graded = graded
                existing.teacher_feedback = ""

        has_short_answer = any(not is_objective(eq.question.type) for eq in exam.exam_questions)
        objective_score = 0.0
        for eq in exam.exam_questions:
            if is_objective(eq.question.type):
                row = next((a for a in attempt.answers if a.question_id == eq.question.id), None)
                if row and row.is_correct:
                    objective_score += float(eq.points)
        now = utcnow()
        attempt.objective_score = objective_score
        attempt.subjective_score = 0.0
        attempt.score = objective_score
        if tab_switch_count is not None:
            attempt.tab_switch_count = tab_switch_count
        attempt.submitted_at = now
        if has_short_answer:
            attempt.status = "submitted"
        else:
            attempt.status = "graded"
            attempt.graded_at = now
        return attempt

    @staticmethod
    def autosave_exam(user, exam_id, data):
        """Persist in-progress answers server-side so teachers can monitor and force-submit."""
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can autosave exam answers.", 403, 40301)
        attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if attempt is None:
            raise ApiError("You have not started this exam.", 400)
        if attempt.status != "in_progress":
            raise ApiError("This exam has already been submitted.", 409, 40909)
        answer_map = ExamService._parse_answer_map(data.get("answers", []))
        if "tab_switch_count" in data and data.get("tab_switch_count") is not None:
            attempt.tab_switch_count = parse_int(data.get("tab_switch_count"), "tab_switch_count", 0, 1000)

        allowed_questions = {eq.question.id: eq.question for eq in exam.exam_questions}
        saved = 0
        for question_id, raw_answer in answer_map.items():
            question = allowed_questions.get(question_id)
            if question is None:
                continue
            normalized, _, _ = grade_objective(question, raw_answer)
            if normalized in (None, ""):
                normalized = None
            else:
                saved += 1
            row = next((a for a in attempt.answers if a.question_id == question_id), None)
            if row is None:
                attempt.answers.append(AttemptAnswer(
                    question_id=question_id, answer_text=normalized, is_correct=None,
                    points_awarded=0.0, graded=False, teacher_feedback="",
                ))
            else:
                row.answer_text = normalized
                row.is_correct = None
                row.points_awarded = 0.0
                row.graded = False
                row.teacher_feedback = ""
        db.session.commit()
        return {"saved_count": saved, "saved_at": to_iso(utcnow()), "tab_switch_count": attempt.tab_switch_count}

    @staticmethod
    def get_attempt_state(user, exam_id):
        """Lightweight state poll for the exam-taking page (deadline extensions / force submit)."""
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can check their attempt state.", 403, 40301)
        attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if attempt is None:
            raise ApiError("No attempt found for this exam.", 404, 40411)
        return {
            "attempt": {
                "id": attempt.id,
                "status": attempt.status,
                "expires_at": to_iso(attempt.expires_at),
                "submitted_at": to_iso(attempt.submitted_at),
                "tab_switch_count": attempt.tab_switch_count,
            },
            "server_now": to_iso(utcnow()),
            "saved_count": sum(1 for row in attempt.answers if row.answer_text not in (None, "")),
        }

    @staticmethod
    def submit_exam(user, exam_id, data):
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can submit exams.", 403, 40301)
        attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if attempt is None:
            raise ApiError("You have not started this exam.", 400)
        if attempt.status != "in_progress":
            raise ApiError("This exam has already been submitted.", 409, 40909)

        answer_map = ExamService._parse_answer_map(data.get("answers", []))
        tab_switch_count = parse_int(data.get("tab_switch_count", attempt.tab_switch_count or 0),
                                     "tab_switch_count", 0, 1000)
        ExamService._finalize_attempt(attempt, exam, answer_map, tab_switch_count)
        db.session.commit()
        return serialize_attempt_detail(
            attempt, reveal_answers=bool(exam.show_answers), hide_unreleased=True
        )

    # ---- Results and grading ----------------------------------------
    @staticmethod
    def list_my_attempts(user):
        attempts = ExamRepository.list_attempts_for_student(user.id)
        return [serialize_attempt_summary(attempt, hide_unreleased=True) for attempt in attempts]

    @staticmethod
    def get_attempt(user, attempt_id):
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        is_staff = user.role == "admin" or exam.teacher_id == user.id
        if not is_staff and attempt.student_id != user.id:
            raise ApiError("You do not have permission to view this attempt.", 403, 40301)
        reveal = is_staff or (bool(exam.show_answers) and attempt.status != "in_progress")
        return serialize_attempt_detail(
            attempt, reveal_answers=reveal, hide_unreleased=not is_staff
        )

    @staticmethod
    def extend_attempt(user, attempt_id, data):
        """Teacher control: grant extra minutes to an in-progress attempt."""
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        _ensure_exam_manager(user, exam)
        if attempt.status != "in_progress":
            raise ApiError("Only an in-progress attempt can be extended.", 409, 40911)
        minutes = parse_int(data.get("minutes", 5), "minutes", 1, 120)
        from datetime import timedelta

        now = utcnow()
        base = max(attempt.expires_at, now)
        attempt.expires_at = base + timedelta(minutes=minutes)
        record_audit(
            user, "attempt.extended", "attempt", attempt.id,
            f"Extended {attempt.student.full_name}'s attempt for '{exam.title}' by {minutes} min",
        )
        db.session.commit()
        return {
            "attempt": serialize_attempt_summary(attempt),
            "added_minutes": minutes,
            "expires_at": to_iso(attempt.expires_at),
        }

    @staticmethod
    def force_submit_attempt(user, attempt_id):
        """Teacher control: finalize an in-progress attempt from its autosaved answers."""
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        _ensure_exam_manager(user, exam)
        if attempt.status != "in_progress":
            raise ApiError("Only an in-progress attempt can be force-submitted.", 409, 40911)
        answer_map = {
            row.question_id: row.answer_text
            for row in attempt.answers
            if row.answer_text not in (None, "")
        }
        ExamService._finalize_attempt(attempt, exam, answer_map)
        record_audit(
            user, "attempt.force_submitted", "attempt", attempt.id,
            f"Force-submitted {attempt.student.full_name}'s attempt for '{exam.title}'",
        )
        db.session.commit()
        return serialize_attempt_detail(attempt, reveal_answers=True)

    @staticmethod
    def release_results(user, exam_id, data):
        """Teacher control: release or withhold exam results for students."""
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if "released" not in data or not isinstance(data.get("released"), bool):
            raise ApiError("released must be true or false.", 400)
        exam.results_released = data["released"]
        action = "exam.results_released" if exam.results_released else "exam.results_withheld"
        state = "released" if exam.results_released else "withheld"
        record_audit(user, action, "exam", exam.id, f"Results {state} for exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def list_exam_attempts(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        in_progress = sorted(
            [a for a in exam.attempts if a.status == "in_progress"],
            key=lambda a: (a.started_at or a.expires_at, a.id),
            reverse=True,
        )
        completed = sorted(
            [a for a in exam.attempts if a.status != "in_progress"],
            key=lambda a: (a.submitted_at is not None, a.submitted_at or a.started_at or a.expires_at, a.id),
            reverse=True,
        )
        attempts = in_progress + completed
        return {
            "exam": serialize_exam_summary(exam),
            "analytics": _exam_analytics(exam),
            "attempts": [serialize_attempt_summary(attempt) for attempt in attempts],
            "is_locked": len(attempts) > 0,
        }

    @staticmethod
    def grade_attempt(user, attempt_id, data):
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        _ensure_exam_manager(user, exam)
        if attempt.status == "in_progress":
            raise ApiError("This attempt has not been submitted yet.", 409, 40911)
        raw_grades = data.get("grades")
        if not isinstance(raw_grades, list) or not raw_grades:
            raise ApiError("grades must be a non-empty list.", 400)

        eq_by_question = {eq.question_id: eq for eq in exam.exam_questions}
        answers_by_id = {answer.id: answer for answer in attempt.answers}
        expected_ids = {
            answer.id for answer in attempt.answers
            if not is_objective(answer.question.type)
        }
        if not expected_ids:
            raise ApiError("This attempt has no short-answer questions to grade.", 400)

        validated = []
        provided_ids = set()
        for item in raw_grades:
            if not isinstance(item, dict):
                raise ApiError("Each grade must be an object with answer_id and points_awarded.", 400)
            answer_id = parse_int(item.get("answer_id"), "answer_id", 1)
            answer = answers_by_id.get(answer_id)
            if answer is None:
                raise ApiError("Answer not found in this attempt.", 404, 40412)
            if is_objective(answer.question.type):
                raise ApiError("Only short-answer responses can be graded manually.", 400)
            max_points = eq_by_question[answer.question_id].points
            raw_points = item.get("points_awarded")
            if isinstance(raw_points, bool) or raw_points is None:
                raise ApiError("points_awarded must be a number.", 400)
            try:
                points = float(raw_points)
            except (TypeError, ValueError):
                raise ApiError("points_awarded must be a number.", 400)
            if points < 0 or points > max_points:
                raise ApiError(f"points_awarded for answer {answer_id} must be between 0 and {max_points}.", 400)
            feedback = str(item.get("teacher_feedback", item.get("feedback", "")) or "").strip()
            if len(feedback) > 2000:
                raise ApiError("Teacher feedback must not exceed 2000 characters.", 400)
            provided_ids.add(answer_id)
            validated.append((answer, points, max_points, feedback))

        missing = expected_ids - provided_ids
        if missing:
            raise ApiError("Please grade every short-answer response before finalizing.", 400)

        for answer, points, max_points, feedback in validated:
            answer.points_awarded = points
            answer.is_correct = points >= max_points
            answer.graded = True
            answer.teacher_feedback = feedback

        subjective_score = 0.0
        for answer in attempt.answers:
            if not is_objective(answer.question.type):
                subjective_score += float(answer.points_awarded)
        objective_score = 0.0
        for answer in attempt.answers:
            if is_objective(answer.question.type) and answer.is_correct:
                objective_score += float(eq_by_question[answer.question_id].points)
        attempt.objective_score = objective_score
        attempt.subjective_score = subjective_score
        attempt.score = objective_score + subjective_score
        attempt.status = "graded"
        attempt.graded_by = user.id
        attempt.graded_at = utcnow()
        record_audit(
            user, "attempt.graded", "attempt", attempt.id,
            f"Graded attempt for exam '{exam.title}': {attempt.score}/{exam_total_points(exam)}",
        )
        db.session.commit()
        return serialize_attempt_detail(attempt, reveal_answers=True)

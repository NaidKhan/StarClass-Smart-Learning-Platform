"""Serialization helpers that convert ORM models into API-safe dictionaries."""
from .grading import correct_answer_text, normalize_answer
from .utils import to_iso, utcnow


def user_brief(user):
    if user is None:
        return None
    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "avatar_color": user.avatar_color,
        "student_no": user.student_no,
    }


def serialize_user(user):
    """Full user profile; password_hash is never serialized."""
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "status": user.status,
        "student_no": user.student_no,
        "bio": user.bio or "",
        "avatar_color": user.avatar_color,
        "created_at": to_iso(user.created_at),
        "updated_at": to_iso(user.updated_at),
    }


def serialize_option(option, include_answer=True):
    data = {"id": option.id, "key": option.option_key, "text": option.option_text}
    if include_answer:
        data["is_correct"] = bool(option.is_correct)
    return data


def serialize_question(question, include_answer=True, usage_count=None):
    sorted_options = sorted(question.options, key=lambda item: item.option_key)
    data = {
        "id": question.id,
        "course_id": question.course_id,
        "course": {"id": question.course.id, "title": question.course.title, "code": question.course.code}
        if question.course else None,
        "teacher": user_brief(question.teacher),
        "type": question.type,
        "difficulty": question.difficulty,
        "stem": question.stem,
        "options": [serialize_option(option, include_answer) for option in sorted_options],
        "explanation": question.explanation or "",
        "created_at": to_iso(question.created_at),
        "updated_at": to_iso(question.updated_at),
    }
    if include_answer:
        data["correct_answer"] = correct_answer_text(question)
    if usage_count is not None:
        data["usage_count"] = usage_count
    return data


def serialize_chapter(chapter):
    return {
        "id": chapter.id,
        "course_id": chapter.course_id,
        "title": chapter.title,
        "content": chapter.content,
        "resource_url": chapter.resource_url,
        "material_file": chapter.material_file or "",
        "material_title": chapter.material_title or "",
        "material_url": f"/course_materials/{chapter.material_file}" if chapter.material_file else "",
        "order_index": chapter.order_index,
        "created_at": to_iso(chapter.created_at),
        "updated_at": to_iso(chapter.updated_at),
    }


def serialize_announcement(announcement):
    return {
        "id": announcement.id,
        "course_id": announcement.course_id,
        "course": {"id": announcement.course.id, "title": announcement.course.title, "code": announcement.course.code}
        if announcement.course else None,
        "author": user_brief(announcement.author),
        "title": announcement.title,
        "content": announcement.content,
        "created_at": to_iso(announcement.created_at),
        "updated_at": to_iso(announcement.updated_at),
    }


def serialize_reply(reply):
    return {
        "id": reply.id,
        "discussion_id": reply.discussion_id,
        "author": user_brief(reply.author),
        "content": reply.content,
        "created_at": to_iso(reply.created_at),
    }


def serialize_discussion(discussion, include_replies=True):
    data = {
        "id": discussion.id,
        "course_id": discussion.course_id,
        "author": user_brief(discussion.author),
        "title": discussion.title,
        "content": discussion.content,
        "reply_count": len(discussion.replies),
        "created_at": to_iso(discussion.created_at),
    }
    if include_replies:
        data["replies"] = [serialize_reply(reply) for reply in discussion.replies]
    return data


def exam_total_points(exam):
    return sum(int(item.points) for item in exam.exam_questions)


def serialize_exam_question(exam_question, include_answer=True):
    return {
        "id": exam_question.id,
        "exam_id": exam_question.exam_id,
        "question_id": exam_question.question_id,
        "points": exam_question.points,
        "order_index": exam_question.order_index,
        "question": serialize_question(exam_question.question, include_answer=include_answer),
    }


def attempt_my_summary(attempt, exam=None, hide_unreleased=True):
    """Compact attempt summary attached to exam cards for students."""
    if attempt is None:
        return None
    exam = exam or attempt.exam
    total = exam_total_points(exam)
    percentage = round((attempt.score / total) * 100, 1) if total else 0.0
    unreleased = bool(hide_unreleased and not exam.results_released and attempt.status != "in_progress")
    return {
        "id": attempt.id,
        "status": attempt.status,
        "score": None if unreleased else round(attempt.score, 2),
        "percentage": None if unreleased else percentage,
        "results_released": bool(exam.results_released),
        "started_at": to_iso(attempt.started_at),
        "submitted_at": to_iso(attempt.submitted_at),
        "expires_at": to_iso(attempt.expires_at),
    }


def serialize_exam_summary(exam, my_attempt=None):
    attempts = list(exam.attempts)
    total_points = exam_total_points(exam)
    data = {
        "id": exam.id,
        "course_id": exam.course_id,
        "course": {"id": exam.course.id, "title": exam.course.title, "code": exam.course.code, "cover_color": exam.course.cover_color}
        if exam.course else None,
        "teacher": user_brief(exam.teacher),
        "title": exam.title,
        "description": exam.description,
        "start_at": to_iso(exam.start_at),
        "end_at": to_iso(exam.end_at),
        "duration_minutes": exam.duration_minutes,
        "pass_score": exam.pass_score,
        "status": exam.status,
        "shuffle_questions": bool(exam.shuffle_questions),
        "show_answers": bool(exam.show_answers),
        "results_released": bool(exam.results_released),
        "questions_count": len(exam.exam_questions),
        "total_points": total_points,
        "attempts_count": len(attempts),
        "pending_grading_count": len([a for a in attempts if a.status == "submitted"]),
        "in_progress_count": len([a for a in attempts if a.status == "in_progress"]),
        "created_at": to_iso(exam.created_at),
        "updated_at": to_iso(exam.updated_at),
    }
    data["my_attempt"] = attempt_my_summary(my_attempt, exam) if my_attempt is not None else None
    return data


def serialize_exam_detail(exam, include_questions=True, include_answer=True):
    data = serialize_exam_summary(exam)
    if include_questions:
        data["questions"] = [
            serialize_exam_question(item, include_answer=include_answer)
            for item in exam.exam_questions
        ]
    return data


def serialize_attempt_summary(attempt, hide_unreleased=False):
    exam = attempt.exam
    total_points = exam_total_points(exam)
    percentage = round((attempt.score / total_points) * 100, 1) if total_points else 0.0
    unreleased = bool(hide_unreleased and not exam.results_released and attempt.status != "in_progress")
    answer_activity = [answer.updated_at for answer in attempt.answers if answer.updated_at is not None]
    answered_count = sum(1 for answer in attempt.answers if answer.answer_text not in (None, ""))
    last_activity = max(answer_activity) if answer_activity else attempt.started_at
    return {
        "id": attempt.id,
        "exam_id": exam.id,
        "exam_title": exam.title,
        "exam_status": exam.status,
        "course": {"id": exam.course.id, "title": exam.course.title, "code": exam.course.code, "cover_color": exam.course.cover_color}
        if exam.course else None,
        "student": user_brief(attempt.student),
        "status": attempt.status,
        "results_released": bool(exam.results_released),
        "score": None if unreleased else round(attempt.score, 2),
        "objective_score": None if unreleased else round(attempt.objective_score, 2),
        "subjective_score": None if unreleased else round(attempt.subjective_score, 2),
        "total_points": total_points,
        "percentage": None if unreleased else percentage,
        "pass_score": exam.pass_score,
        "passed": (percentage >= exam.pass_score) if (attempt.status == "graded" and not unreleased) else None,
        "questions_count": len(exam.exam_questions),
        "answered_count": answered_count,
        "last_activity_at": to_iso(last_activity),
        "started_at": to_iso(attempt.started_at),
        "expires_at": to_iso(attempt.expires_at),
        "submitted_at": to_iso(attempt.submitted_at),
        "graded_at": to_iso(attempt.graded_at),
        "graded_by": user_brief(attempt.grader),
        "tab_switch_count": attempt.tab_switch_count,
        "needs_manual_grading": attempt.status == "submitted",
    }


def serialize_attempt_detail(attempt, reveal_answers=True, hide_unreleased=False):
    """Detailed attempt with per-question answers for result pages and grading.

    When results are withheld by the teacher and the viewer is a student,
    scores and answers are omitted until the teacher releases results.
    """
    exam = attempt.exam
    data = serialize_attempt_summary(attempt, hide_unreleased=hide_unreleased)
    unreleased = bool(hide_unreleased and not exam.results_released and attempt.status != "in_progress")
    if unreleased:
        data["answers"] = []
        data["reveal_answers"] = False
        return data
    eq_by_question = {item.question_id: item for item in exam.exam_questions}
    answers_by_question = {answer.question_id: answer for answer in attempt.answers}
    answer_rows = []
    for eq in exam.exam_questions:
        question = eq.question
        answer = answers_by_question.get(question.id)
        raw_answer = answer.answer_text if answer else None
        student_answer = raw_answer
        if question.type in ("single_choice", "multiple_choice", "true_false"):
            student_answer = normalize_answer(question, raw_answer)
        row = {
            "answer_id": answer.id if answer else None,
            "question_id": question.id,
            "exam_question_id": eq.id,
            "order_index": eq.order_index,
            "type": question.type,
            "difficulty": question.difficulty,
            "stem": question.stem,
            "options": [
                {"key": option.option_key, "text": option.option_text}
                for option in sorted(question.options, key=lambda item: item.option_key)
            ],
            "points": eq.points,
            "student_answer": student_answer,
            "points_awarded": round(answer.points_awarded, 2) if answer else 0.0,
            "graded": bool(answer.graded) if answer else False,
            "is_correct": answer.is_correct if (answer and answer.graded and reveal_answers) else None,
            "teacher_feedback": (answer.teacher_feedback if answer else "") or "",
            "correct_answer": correct_answer_text(question) if reveal_answers else None,
            "explanation": (question.explanation or "") if reveal_answers else None,
        }
        answer_rows.append(row)
    data["answers"] = answer_rows
    data["reveal_answers"] = bool(reveal_answers)
    return data


def serialize_live_message(message):
    return {
        "id": message.id,
        "session_id": message.session_id,
        "user": user_brief(message.user),
        "content": message.content,
        "message_type": message.message_type,
        "created_at": to_iso(message.created_at),
    }


def serialize_live_session(session, include_messages=False):
    enrolled_students = [e.student for e in session.course.enrollments if e.student is not None] if session.course else []
    state_map = {state.user_id: state for state in getattr(session, "participant_states", [])}

    def state_for(user_id):
        state = state_map.get(user_id)
        return {
            "is_muted": bool(state.is_muted) if state else False,
            "is_video_on": bool(state.is_video_on) if state else True,
            "hand_raised": bool(state.hand_raised) if state else False,
        }

    participants = []
    if session.teacher is not None:
        participants.append({**user_brief(session.teacher), "is_host": True, **state_for(session.teacher.id)})
    for student in sorted(enrolled_students, key=lambda item: item.full_name):
        participants.append({**user_brief(student), "is_host": False, **state_for(student.id)})
    data = {
        "id": session.id,
        "course_id": session.course_id,
        "course": {"id": session.course.id, "title": session.course.title, "code": session.course.code, "cover_color": session.course.cover_color}
        if session.course else None,
        "teacher": user_brief(session.teacher),
        "title": session.title,
        "description": session.description,
        "start_at": to_iso(session.start_at),
        "end_at": to_iso(session.end_at),
        "meeting_code": session.meeting_code,
        "status": session.status,
        "participant_count": len(participants),
        "participants": participants,
        "muted_count": sum(1 for item in participants if item["is_muted"]),
        "camera_off_count": sum(1 for item in participants if not item["is_video_on"]),
        "hand_raised_count": sum(1 for item in participants if item["hand_raised"]),
        "messages_count": len(session.messages),
        "created_at": to_iso(session.created_at),
        "updated_at": to_iso(session.updated_at),
    }
    if include_messages:
        data["messages"] = [serialize_live_message(message) for message in session.messages]
    return data


def serialize_course_summary(course, extra=None):
    data = {
        "id": course.id,
        "title": course.title,
        "code": course.code,
        "description": course.description,
        "category": course.category,
        "cover_color": course.cover_color,
        "status": course.status,
        "teacher": user_brief(course.teacher),
        "created_at": to_iso(course.created_at),
        "updated_at": to_iso(course.updated_at),
        "stats": {
            "students_count": len(course.enrollments),
            "chapters_count": len(course.chapters),
            "exams_count": len([e for e in course.exams if e.status != "draft"]),
            "live_sessions_count": len(course.live_sessions),
            "questions_count": len(course.questions),
        },
    }
    if extra:
        data.update(extra)
    return data


def serialize_audit_log(log):
    return {
        "id": log.id,
        "user": user_brief(log.user),
        "action": log.action,
        "entity_type": log.entity_type,
        "entity_id": log.entity_id,
        "detail": log.detail,
        "created_at": to_iso(log.created_at),
    }


def request_phase(start_at, end_at, status=None, now=None):
    """Return upcoming | active | ended for an exam based on time and status."""
    now = now or utcnow()
    if status == "closed":
        return "ended"
    if now < start_at:
        return "upcoming"
    if now > end_at:
        return "ended"
    return "active"

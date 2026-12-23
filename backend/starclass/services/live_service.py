"""Live session scheduling, hosting and real-time chat business logic."""
import secrets
from datetime import timedelta

from ..errors import ApiError
from ..extensions import db
from ..models import LiveMessage, LiveParticipantState, LiveSession
from ..repositories import CourseRepository, LiveRepository
from ..serializers import serialize_live_message, serialize_live_session
from ..utils import (
    LIVE_MESSAGE_TYPES,
    LIVE_STATUSES,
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

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _get_session_or_404(session_id):
    session = LiveRepository.get(session_id)
    if session is None:
        raise ApiError("Live session not found.", 404, 40413)
    return session


def ensure_live_access(user, session):
    """Only the host teacher, an administrator, or an enrolled student may access a session."""
    if user.role == "admin" or session.teacher_id == user.id:
        return True
    if user.role == "student" and CourseRepository.get_enrollment(session.course_id, user.id):
        return True
    raise ApiError("You do not have permission to access this live session.", 403, 40301)


def _ensure_host(user, session):
    if user.role == "admin" or session.teacher_id == user.id:
        return
    raise ApiError("Only the host teacher can manage this live session.", 403, 40301)


def _generate_meeting_code():
    for _ in range(50):
        code = "SC-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        if LiveRepository.get_by_meeting_code(code) is None:
            return code
    raise ApiError("Unable to generate a unique meeting code. Please try again.", 500)


def _course_for_session(user, data, existing=None):
    course_id = data.get("course_id", existing.course_id if existing else None)
    course_id = parse_int(course_id, "course_id", 1)
    course = CourseRepository.get(course_id)
    if course is None:
        raise ApiError("Course not found.", 404, 40402)
    if user.role != "admin" and course.teacher_id != user.id:
        raise ApiError("You can only schedule live sessions for your own courses.", 403, 40301)
    return course


def _parse_payload(data, user, existing=None):
    course = _course_for_session(user, data, existing) if (existing is None or "course_id" in data) else existing.course
    title = required_text(data, "title", "Session title", 3, 160) if (existing is None or "title" in data) else existing.title
    description = optional_text(data, "description", "Description", 3000) if (existing is None or "description" in data) else existing.description
    if existing is None:
        start_at = parse_datetime(data.get("start_at"), "start_at")
        end_at = parse_datetime(data.get("end_at"), "end_at")
    else:
        start_at = parse_datetime(data.get("start_at"), "start_at") if "start_at" in data else existing.start_at
        end_at = parse_datetime(data.get("end_at"), "end_at") if "end_at" in data else existing.end_at
    if end_at <= start_at:
        raise ApiError("Session end time must be after the start time.", 400)
    return {"course": course, "title": title, "description": description, "start_at": start_at, "end_at": end_at}


class LiveService:
    @staticmethod
    def list_sessions(user, args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=12)
        search = (args.get("search") or "").strip()
        status = (args.get("status") or "").strip()
        if status and status not in LIVE_STATUSES:
            raise ApiError("Invalid live session status filter.", 400)
        course_id = parse_int(args.get("course_id"), "course_id", 1) if args.get("course_id") else None

        teacher_id = user.id if user.role == "teacher" else None
        student_id = user.id if user.role == "student" else None
        rows, total = LiveRepository.paginate(
            search=search, course_id=course_id, status=status,
            teacher_id=teacher_id, student_id=student_id, page=page, per_page=per_page,
        )
        items = []
        for session in rows:
            item = serialize_live_session(session)
            item["can_manage"] = user.role == "admin" or session.teacher_id == user.id
            items.append(item)
        return {"items": items, "total": total, "page": page, "per_page": per_page,
                "pages": (total + per_page - 1) // per_page if per_page else 0}

    @staticmethod
    def get_session(user, session_id):
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        data = serialize_live_session(session)
        data["can_manage"] = user.role == "admin" or session.teacher_id == user.id
        return data

    @staticmethod
    def create_session(user, data):
        parsed = _parse_payload(data, user)
        session = LiveSession(
            course_id=parsed["course"].id, teacher_id=parsed["course"].teacher_id,
            title=parsed["title"], description=parsed["description"],
            start_at=parsed["start_at"], end_at=parsed["end_at"],
            meeting_code=_generate_meeting_code(), status="scheduled",
        )
        LiveRepository.add(session)
        db.session.flush()
        record_audit(user, "live.created", "live_session", session.id, f"Scheduled live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def update_session(user, session_id, data):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        parsed = _parse_payload(data, user, existing=session)
        session.course_id = parsed["course"].id
        session.teacher_id = parsed["course"].teacher_id
        session.title = parsed["title"]
        session.description = parsed["description"]
        session.start_at = parsed["start_at"]
        session.end_at = parsed["end_at"]
        record_audit(user, "live.updated", "live_session", session.id, f"Updated live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def delete_session(user, session_id):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status == "live":
            raise ApiError("End the live session before deleting it.", 409, 40912)
        title = session.title
        LiveRepository.delete(session)
        record_audit(user, "live.deleted", "live_session", session_id, f"Deleted live session '{title}'")
        db.session.commit()

    @staticmethod
    def start_session(user, session_id):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status == "ended":
            raise ApiError("An ended live session cannot be restarted. Schedule a new session instead.", 409, 40913)
        if session.status == "live":
            data = LiveService.get_session(user, session.id)
            return data
        now = utcnow()
        if session.start_at > now:
            session.start_at = now
        if session.end_at <= now:
            session.end_at = now + timedelta(minutes=60)
        session.status = "live"
        LiveRepository.add_message(LiveMessage(
            session_id=session.id, user_id=session.teacher_id,
            content="The live session has started. Welcome everyone!", message_type="chat",
        ))
        record_audit(user, "live.started", "live_session", session.id, f"Started live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def end_session(user, session_id):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status == "ended":
            return LiveService.get_session(user, session.id)
        if session.status == "scheduled":
            raise ApiError("This session has not started yet.", 409, 40914)
        now = utcnow()
        session.status = "ended"
        if session.end_at > now:
            session.end_at = now
        LiveRepository.add_message(LiveMessage(
            session_id=session.id, user_id=session.teacher_id,
            content="The live session has ended. Thank you for joining!", message_type="chat",
        ))
        record_audit(user, "live.ended", "live_session", session.id, f"Ended live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def list_messages(user, session_id, after_id=0):
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        after = parse_int(after_id or 0, "after_id", 0)
        messages = LiveRepository.messages_after(session.id, after)
        return [serialize_live_message(message) for message in messages]

    @staticmethod
    def post_message(user, session_id, data):
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        if session.status != "live":
            raise ApiError("Chat is only available while the live session is in progress.", 409, 40915)
        content = required_text(data, "content", "Message", 1, 500)
        message_type = choice(data.get("message_type", "chat"), LIVE_MESSAGE_TYPES, "message_type", "Message type")
        is_host = user.role == "admin" or session.teacher_id == user.id
        if message_type == "answer" and not is_host:
            raise ApiError("Only the host teacher can post answers.", 403, 40301)
        message = LiveMessage(
            session_id=session.id, user_id=user.id, content=content, message_type=message_type,
        )
        LiveRepository.add_message(message)
        db.session.commit()
        return serialize_live_message(message)

    # ---- Microphone / camera / hand-raise state ----------------------
    @staticmethod
    def _state_dict(state):
        return {
            "session_id": state.session_id,
            "user_id": state.user_id,
            "is_muted": bool(state.is_muted),
            "is_video_on": bool(state.is_video_on),
            "hand_raised": bool(state.hand_raised),
            "updated_at": to_iso(state.updated_at),
        }

    @staticmethod
    def _get_or_create_state(session_id, user_id):
        state = LiveRepository.get_participant_state(session_id, user_id)
        if state is None:
            state = LiveParticipantState(session_id=session_id, user_id=user_id)
            LiveRepository.add_participant_state(state)
        return state

    @staticmethod
    def _parse_state_patch(data):
        patch = {}
        for field in ("is_muted", "is_video_on", "hand_raised"):
            if field in data:
                if not isinstance(data[field], bool):
                    raise ApiError(f"{field} must be true or false.", 400)
                patch[field] = data[field]
        if not patch:
            raise ApiError("Provide at least one of is_muted, is_video_on or hand_raised.", 400)
        return patch

    @staticmethod
    def update_my_state(user, session_id, data):
        """A participant toggles their own microphone, camera or hand-raise state."""
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        if not (user.role == "student" or session.teacher_id == user.id):
            raise ApiError("Only session participants can update their own audio/video state.", 403, 40301)
        if session.status != "live":
            raise ApiError("Audio and video controls are only available while the session is live.", 409, 40915)
        patch = LiveService._parse_state_patch(data)
        state = LiveService._get_or_create_state(session.id, user.id)
        for field, value in patch.items():
            setattr(state, field, value)
        db.session.commit()
        return LiveService._state_dict(state)

    @staticmethod
    def update_participant_state(user, session_id, target_user_id, data):
        """The host (or an admin) can mute or disable the camera of a participant."""
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status != "live":
            raise ApiError("Audio and video controls are only available while the session is live.", 409, 40915)
        is_participant = target_user_id == session.teacher_id or CourseRepository.get_enrollment(session.course_id, target_user_id)
        if not is_participant:
            raise ApiError("Participant not found in this live session.", 404, 40415)
        patch = LiveService._parse_state_patch(data)
        state = LiveService._get_or_create_state(session.id, target_user_id)
        for field, value in patch.items():
            setattr(state, field, value)
        action = "muted" if patch.get("is_muted") is True else ("camera disabled" if patch.get("is_video_on") is False else "state updated")
        record_audit(user, "live.participant_updated", "live_session", session.id, f"Host {action} for participant {target_user_id}")
        db.session.commit()
        return LiveService._state_dict(state)

    @staticmethod
    def mute_all_participants(user, session_id):
        """Host control: mute every enrolled student in the live session."""
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status != "live":
            raise ApiError("Audio and video controls are only available while the session is live.", 409, 40915)
        students = [enrollment.student_id for enrollment in session.course.enrollments]
        for student_id in students:
            state = LiveService._get_or_create_state(session.id, student_id)
            state.is_muted = True
        record_audit(user, "live.muted_all", "live_session", session.id, f"Muted all {len(students)} students")
        db.session.commit()
        return {"muted_count": len(students)}

"""Generate the OpenAPI 3.0 contract served by Swagger UI at /api/docs/.

Run from the project root:
    python scripts/generate_openapi.py
"""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "backend" / "starclass" / "openapi.yaml"


def path_param(name, description="Resource identifier"):
    return {"name": name, "in": "path", "required": True, "description": description, "schema": {"type": "integer"}}


def query(name, description, schema=None, required=False):
    return {"name": name, "in": "query", "required": required, "description": description,
            "schema": schema or {"type": "string"}}


def body(schema_ref, description="JSON request body"):
    return {"required": True, "description": description, "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{schema_ref}"}}}}


def ok(description="Success", array=False, ref="ApiResponse", status="200"):
    schema = {"type": "array", "items": {"$ref": f"#/components/schemas/{ref}"}} if array else {"$ref": f"#/components/schemas/{ref}"}
    return {status: {"description": description, "content": {"application/json": {"schema": schema}}}}


ERRORS = {
    "400": {"description": "Bad Request — validation error", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}},
    "401": {"description": "Unauthorized — missing, invalid or expired JWT", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}},
    "403": {"description": "Forbidden — role or ownership check failed", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}},
    "404": {"description": "Not Found", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}},
    "409": {"description": "Conflict — duplicate or state violation", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorResponse"}}}},
}


def op(summary, tag, auth=True, description="", params=None, request_body=None, responses=None, roles=None):
    operation = {"tags": [tag], "summary": summary, "description": description or summary, "security": ([{"bearerAuth": []}] if auth else [])}
    if roles:
        operation["description"] += f" Allowed roles: {', '.join(roles)}."
    if params:
        operation["parameters"] = params
    if request_body:
        operation["requestBody"] = request_body
    merged = {"200": {"description": "OK", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ApiResponse"}}}}}
    if responses:
        merged.update(responses)
    if auth:
        merged.setdefault("401", ERRORS["401"])
        merged.setdefault("403", ERRORS["403"])
    operation["responses"] = merged
    return operation


def qp(*pairs):
    return [query(name, desc, schema) for name, desc, schema in pairs]


PAGINATION = qp(("page", "Page number (1-based)", {"type": "integer", "default": 1}),
                ("per_page", "Items per page (max 100)", {"type": "integer", "default": 12}))

paths = {}

# ---- Public / shared --------------------------------------------------
paths["/api/health"] = {"get": op("Health check", "Public", auth=False)}
paths["/api/public/overview"] = {"get": op("Landing page overview (stats + featured published courses)", "Public", auth=False)}
paths["/api/meta"] = {"get": op("Form metadata and (for admins) the teacher directory", "Public")}
paths["/api/dashboard"] = {"get": op("Role-aware dashboard data (student / teacher / admin)", "Dashboard")}
paths["/api/notifications"] = {"get": op("Role-aware notification feed", "Dashboard")}
paths["/api/search"] = {"get": op("Global role-aware search (courses, exams, live sessions; question bank for staff; users for admin)", "Public", params=qp(("q", "Search query (at least 2 characters; shorter queries return empty groups)", {"type": "string"})))}

# ---- Auth -------------------------------------------------------------
paths["/api/auth/register"] = {"post": op("Register a student or teacher account", "Auth", auth=False, request_body=body("RegisterRequest"), responses=ok("Account created + JWT", status="201"))}
paths["/api/auth/login"] = {"post": op("Log in and receive a JWT", "Auth", auth=False, request_body=body("LoginRequest"))}
paths["/api/auth/logout"] = {"post": op("Log out (stateless JWT — client discards token)", "Auth")}
paths["/api/auth/me"] = {"get": op("Current authenticated user", "Auth")}
paths["/api/auth/profile"] = {"put": op("Update own profile", "Auth", request_body=body("ProfileUpdateRequest"))}
paths["/api/auth/password"] = {"put": op("Change own password", "Auth", request_body=body("PasswordChangeRequest"))}

# ---- Courses ----------------------------------------------------------
course_filters = PAGINATION + qp(("search", "Search title / code / description", {"type": "string"}),
                                 ("category", "Filter by category", {"type": "string"}),
                                 ("status", "Filter by status", {"type": "string", "enum": ["draft", "published", "archived"]}),
                                 ("enrolled", "Student only: list my enrolled courses (1/true)", {"type": "boolean"}),
                                 ("mine", "Teacher only: list only my courses", {"type": "boolean"}),
                                 ("all", "Teacher only: include other published courses", {"type": "boolean"}))
paths["/api/courses"] = {
    "get": op("List courses (role-aware, searchable, paginated)", "Courses", params=course_filters),
    "post": op("Create a course", "Courses", roles=["teacher", "admin"], request_body=body("CourseRequest"), responses=ok("Course created", status="201")),
}
cid = [path_param("course_id", "Course identifier")]
paths["/api/courses/{course_id}"] = {
    "get": op("Get course detail with chapters, announcements, exams, live sessions and discussions", "Courses", params=cid),
    "put": op("Update a course (owner teacher or admin)", "Courses", roles=["teacher", "admin"], params=cid, request_body=body("CourseUpdateRequest")),
    "delete": op("Delete a course and its related content", "Courses", roles=["teacher", "admin"], params=cid),
}
paths["/api/courses/{course_id}/enroll"] = {
    "post": op("Enroll in a published course", "Courses", roles=["student"], params=cid, responses=ok("Enrolled", status="201")),
    "delete": op("Leave an enrolled course", "Courses", roles=["student"], params=cid),
}
paths["/api/courses/{course_id}/students"] = {
    "get": op("List enrolled students with progress and averages", "Courses", roles=["teacher", "admin"], params=cid),
}
paths["/api/courses/{course_id}/students/{student_id}"] = {
    "delete": op("Remove a student from the course", "Courses", roles=["teacher", "admin"], params=cid + [path_param("student_id", "Student user identifier")]),
}
paths["/api/courses/{course_id}/chapters"] = {
    "get": op("List course chapters", "Courses", params=cid),
    "post": op("Create a chapter", "Courses", roles=["teacher", "admin"], params=cid, request_body=body("ChapterRequest"), responses=ok("Chapter created", status="201")),
}
paths["/api/chapters/{chapter_id}"] = {
    "put": op("Update a chapter", "Courses", roles=["teacher", "admin"], params=[path_param("chapter_id")], request_body=body("ChapterRequest")),
    "delete": op("Delete a chapter", "Courses", roles=["teacher", "admin"], params=[path_param("chapter_id")]),
}
paths["/api/courses/{course_id}/announcements"] = {
    "get": op("List course announcements", "Courses", params=cid),
    "post": op("Post an announcement", "Courses", roles=["teacher", "admin"], params=cid, request_body=body("AnnouncementRequest"), responses=ok("Announcement created", status="201")),
}
paths["/api/announcements/{announcement_id}"] = {
    "put": op("Update an announcement", "Courses", roles=["teacher", "admin"], params=[path_param("announcement_id")], request_body=body("AnnouncementRequest")),
    "delete": op("Delete an announcement", "Courses", roles=["teacher", "admin"], params=[path_param("announcement_id")]),
}
paths["/api/courses/{course_id}/discussions"] = {
    "get": op("List course discussions with replies (course participants)", "Courses", params=cid),
    "post": op("Start a discussion (course participants)", "Courses", params=cid, request_body=body("DiscussionRequest"), responses=ok("Discussion created", status="201")),
}
paths["/api/discussions/{discussion_id}"] = {
    "delete": op("Delete a discussion (author, course teacher or admin)", "Courses", params=[path_param("discussion_id")]),
}
paths["/api/discussions/{discussion_id}/replies"] = {
    "post": op("Reply to a discussion (course participants)", "Courses", params=[path_param("discussion_id")], request_body=body("ReplyRequest"), responses=ok("Reply created", status="201")),
}
paths["/api/discussion-replies/{reply_id}"] = {
    "delete": op("Delete a reply (author, course teacher or admin)", "Courses", params=[path_param("reply_id")]),
}

# ---- Questions --------------------------------------------------------
question_filters = PAGINATION + qp(("search", "Search stem / explanation", {"type": "string"}),
                                   ("course_id", "Filter by course", {"type": "integer"}),
                                   ("type", "Question type", {"type": "string", "enum": ["single_choice", "multiple_choice", "true_false", "short_answer"]}),
                                   ("difficulty", "Difficulty", {"type": "string", "enum": ["easy", "medium", "hard"]}))
paths["/api/questions"] = {
    "get": op("List question bank (teachers see their own, admins see all)", "Questions", roles=["teacher", "admin"], params=question_filters),
    "post": op("Create a question", "Questions", roles=["teacher", "admin"], request_body=body("QuestionRequest"), responses=ok("Question created", status="201")),
}
qid = [path_param("question_id", "Question identifier")]
paths["/api/questions/{question_id}"] = {
    "get": op("Get a question with answer key", "Questions", roles=["teacher", "admin"], params=qid),
    "put": op("Update a question", "Questions", roles=["teacher", "admin"], params=qid, request_body=body("QuestionRequest")),
    "delete": op("Delete an unused question", "Questions", roles=["teacher", "admin"], params=qid),
}

# ---- Exams ------------------------------------------------------------
exam_filters = PAGINATION + qp(("search", "Search exam title / description", {"type": "string"}),
                               ("course_id", "Filter by course", {"type": "integer"}),
                               ("status", "Filter by status", {"type": "string", "enum": ["draft", "published", "closed"]}),
                               ("phase", "Student only: comma-separated phases (upcoming,active,ended)", {"type": "string"}))
paths["/api/exams"] = {
    "get": op("List exams (role-aware: students see enrolled published/closed exams)", "Exams", params=exam_filters),
    "post": op("Create a draft exam", "Exams", roles=["teacher", "admin"], request_body=body("ExamRequest"), responses=ok("Exam created", status="201")),
}
eid = [path_param("exam_id", "Exam identifier")]
paths["/api/exams/{exam_id}"] = {
    "get": op("Get exam detail (staff: answer key + analytics; students: summary + own attempt)", "Exams", params=eid),
    "put": op("Update an exam without attempts", "Exams", roles=["teacher", "admin"], params=eid, request_body=body("ExamUpdateRequest")),
    "delete": op("Delete an exam without attempts", "Exams", roles=["teacher", "admin"], params=eid),
}
paths["/api/exams/{exam_id}/questions"] = {
    "post": op("Add a question from the bank to the exam", "Exams", roles=["teacher", "admin"], params=eid, request_body=body("ExamQuestionRequest"), responses=ok("Question added", status="201")),
}
paths["/api/exams/{exam_id}/questions/{exam_question_id}"] = {
    "put": op("Update points or order of an exam question", "Exams", roles=["teacher", "admin"], params=eid + [path_param("exam_question_id", "ExamQuestion row identifier")], request_body=body("ExamQuestionUpdateRequest")),
}
paths["/api/exams/{exam_id}/questions/{question_id}"] = {
    "delete": op("Remove a question from the exam", "Exams", roles=["teacher", "admin"], params=eid + [path_param("question_id", "Question identifier")]),
}
paths["/api/exams/{exam_id}/publish"] = {"post": op("Publish (or reopen) an exam", "Exams", roles=["teacher", "admin"], params=eid)}
paths["/api/exams/{exam_id}/close"] = {"post": op("Close an exam", "Exams", roles=["teacher", "admin"], params=eid)}
paths["/api/exams/{exam_id}/start"] = {"post": op("Start or resume an exam attempt (idempotent while in progress)", "Exams", roles=["student"], params=eid)}
paths["/api/exams/{exam_id}/submit"] = {"post": op("Submit answers; objective questions auto-grade, short answers await manual grading", "Exams", roles=["student"], params=eid, request_body=body("ExamSubmitRequest"))}
paths["/api/exams/{exam_id}/attempts"] = {"get": op("List exam attempts with analytics and grading queue", "Exams", roles=["teacher", "admin"], params=eid)}
paths["/api/exams/{exam_id}/autosave"] = {"put": op("Autosave in-progress answers so teachers can monitor progress and force-submit", "Exams", roles=["student"], params=eid, request_body=body("ExamAutosaveRequest"))}
paths["/api/exams/{exam_id}/attempt-state"] = {"get": op("Poll own attempt state (status, deadline extensions, saved count)", "Exams", roles=["student"], params=eid)}
paths["/api/exams/{exam_id}/release-results"] = {"post": op("Release or withhold exam results for students", "Exams", roles=["teacher", "admin"], params=eid, request_body=body("ReleaseResultsRequest"))}
paths["/api/attempts/my"] = {"get": op("List the current student's attempts (results withheld until released)", "Exams", roles=["student"])}
aid = [path_param("attempt_id", "Exam attempt identifier")]
paths["/api/attempts/{attempt_id}"] = {"get": op("Get attempt detail with answers, feedback and (when allowed) answer key; students see a locked state while results are withheld", "Exams", params=aid)}
paths["/api/attempts/{attempt_id}/grade"] = {"put": op("Grade short-answer responses and finalize the attempt", "Exams", roles=["teacher", "admin"], params=aid, request_body=body("GradeAttemptRequest"))}
paths["/api/attempts/{attempt_id}/extend"] = {"post": op("Extend an in-progress attempt deadline", "Exams", roles=["teacher", "admin"], params=aid, request_body=body("ExtendAttemptRequest"))}
paths["/api/attempts/{attempt_id}/force-submit"] = {"post": op("Force-submit an in-progress attempt from its autosaved answers", "Exams", roles=["teacher", "admin"], params=aid)}

# ---- Live sessions ----------------------------------------------------
live_filters = PAGINATION + qp(("search", "Search title / description", {"type": "string"}),
                               ("course_id", "Filter by course", {"type": "integer"}),
                               ("status", "Filter by status", {"type": "string", "enum": ["scheduled", "live", "ended"]}))
paths["/api/live-sessions"] = {
    "get": op("List live sessions (role-aware, accessible courses only)", "Live Sessions", params=live_filters),
    "post": op("Schedule a live session", "Live Sessions", roles=["teacher", "admin"], request_body=body("LiveSessionRequest"), responses=ok("Session scheduled", status="201")),
}
lid = [path_param("session_id", "Live session identifier")]
paths["/api/live-sessions/{session_id}"] = {
    "get": op("Get live session detail with participants", "Live Sessions", params=lid),
    "put": op("Update a live session", "Live Sessions", roles=["teacher", "admin"], params=lid, request_body=body("LiveSessionUpdateRequest")),
    "delete": op("Delete a live session (must not be live)", "Live Sessions", roles=["teacher", "admin"], params=lid),
}
paths["/api/live-sessions/{session_id}/start"] = {"post": op("Start the live session (host or admin)", "Live Sessions", roles=["teacher", "admin"], params=lid)}
paths["/api/live-sessions/{session_id}/end"] = {"post": op("End the live session (host or admin)", "Live Sessions", roles=["teacher", "admin"], params=lid)}
paths["/api/live-sessions/{session_id}/messages"] = {
    "get": op("Poll live chat / Q&A messages (after_id)", "Live Sessions", params=lid + [query("after_id", "Return messages with id greater than this value", {"type": "integer", "default": 0})]),
    "post": op("Send a chat message, student question or host answer", "Live Sessions", params=lid, request_body=body("LiveMessageRequest"), responses=ok("Message created", status="201")),
}
paths["/api/live-sessions/{session_id}/me/state"] = {"put": op("Toggle own microphone, camera or raised-hand state while the session is live", "Live Sessions", params=lid, request_body=body("ParticipantStateRequest"))}
paths["/api/live-sessions/{session_id}/participants/{user_id}/state"] = {"put": op("Host moderation: mute/unmute or enable/disable the camera of a participant", "Live Sessions", roles=["teacher", "admin"], params=lid + [path_param("user_id", "Participant user identifier")], request_body=body("ParticipantStateRequest"))}
paths["/api/live-sessions/{session_id}/mute-all"] = {"post": op("Host control: mute every enrolled student in the live session", "Live Sessions", roles=["teacher", "admin"], params=lid)}

# ---- Admin ------------------------------------------------------------
user_filters = PAGINATION + qp(("search", "Search name / email / student number", {"type": "string"}),
                               ("role", "Filter by role", {"type": "string", "enum": ["student", "teacher", "admin"]}),
                               ("status", "Filter by status", {"type": "string", "enum": ["active", "blocked"]}))
paths["/api/admin/users"] = {
    "get": op("List users", "Admin", roles=["admin"], params=user_filters),
    "post": op("Create a user (any role)", "Admin", roles=["admin"], request_body=body("AdminCreateUserRequest"), responses=ok("User created", status="201")),
}
uid = [path_param("user_id", "User identifier")]
paths["/api/admin/users/{user_id}"] = {
    "get": op("Get a user", "Admin", roles=["admin"], params=uid),
    "put": op("Update a user, block/unblock or reset password", "Admin", roles=["admin"], params=uid, request_body=body("AdminUpdateUserRequest")),
    "delete": op("Delete a user (not self; teachers with courses and the last admin are protected)", "Admin", roles=["admin"], params=uid),
}
paths["/api/admin/audit-logs"] = {"get": op("Paginated audit log", "Admin", roles=["admin"], params=PAGINATION)}
paths["/api/admin/reports"] = {"get": op("Platform report: summary, course performance, top students and recent audit logs", "Admin", roles=["admin"])}

components = {
    "securitySchemes": {"bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}},
    "schemas": {
        "ApiResponse": {
            "type": "object",
            "properties": {
                "code": {"type": "integer", "example": 0},
                "message": {"type": "string", "example": "OK"},
                "data": {"nullable": True, "description": "Payload (object, array or null depending on the endpoint)"},
            },
            "required": ["code", "message", "data"],
        },
        "ErrorResponse": {
            "type": "object",
            "properties": {
                "code": {"type": "integer", "example": 40301},
                "message": {"type": "string", "example": "You do not have permission to perform this action."},
                "data": {"nullable": True, "example": None},
            },
            "required": ["code", "message", "data"],
        },
        "User": {
            "type": "object",
            "properties": {
                "id": {"type": "integer"}, "email": {"type": "string", "format": "email"},
                "full_name": {"type": "string"}, "role": {"type": "string", "enum": ["student", "teacher", "admin"]},
                "status": {"type": "string", "enum": ["active", "blocked"]}, "student_no": {"type": "string", "nullable": True},
                "avatar_color": {"type": "string"}, "bio": {"type": "string"}, "created_at": {"type": "string", "format": "date-time"},
            },
        },
        "RegisterRequest": {
            "type": "object", "required": ["full_name", "email", "password", "role"],
            "properties": {"full_name": {"type": "string", "example": "Elena Petrova"}, "email": {"type": "string", "format": "email", "example": "elena@student.starclass.edu"},
                           "password": {"type": "string", "format": "password", "minLength": 8, "example": "Student@123"},
                           "role": {"type": "string", "enum": ["student", "teacher"]}, "student_no": {"type": "string", "example": "SC2026001"}},
        },
        "LoginRequest": {
            "type": "object", "required": ["email", "password"],
            "properties": {"email": {"type": "string", "format": "email", "example": "student@starclass.edu"}, "password": {"type": "string", "format": "password", "example": "Student@123"}},
        },
        "ProfileUpdateRequest": {
            "type": "object",
            "properties": {"full_name": {"type": "string"}, "student_no": {"type": "string"}, "bio": {"type": "string"}, "avatar_color": {"type": "string"}},
        },
        "PasswordChangeRequest": {
            "type": "object", "required": ["current_password", "new_password"],
            "properties": {"current_password": {"type": "string", "format": "password"}, "new_password": {"type": "string", "format": "password", "minLength": 8}},
        },
        "CourseRequest": {
            "type": "object", "required": ["title", "code", "description", "category", "cover_color", "status"],
            "properties": {"title": {"type": "string", "example": "Cloud Security Essentials"}, "code": {"type": "string", "example": "CS410"},
                           "description": {"type": "string", "minLength": 10}, "category": {"type": "string", "example": "Computer Science"},
                           "cover_color": {"type": "string", "enum": ["indigo", "violet", "teal", "amber", "rose", "blue", "emerald", "slate"]},
                           "status": {"type": "string", "enum": ["draft", "published", "archived"]}, "teacher_id": {"type": "integer", "description": "Admin only"}},
        },
        "CourseUpdateRequest": {
            "type": "object",
            "properties": {"title": {"type": "string"}, "code": {"type": "string"}, "description": {"type": "string"}, "category": {"type": "string"},
                           "cover_color": {"type": "string"}, "status": {"type": "string", "enum": ["draft", "published", "archived"]}, "teacher_id": {"type": "integer"}},
        },
        "ChapterRequest": {
            "type": "object", "required": ["title"],
            "properties": {"title": {"type": "string"}, "content": {"type": "string"}, "resource_url": {"type": "string", "format": "uri"},
                           "material_file": {"type": "string", "description": "Optional PPTX/PDF filename from frontend/public/course_materials"},
                           "material_title": {"type": "string"}, "order_index": {"type": "integer"}},
        },
        "AnnouncementRequest": {"type": "object", "required": ["title", "content"], "properties": {"title": {"type": "string"}, "content": {"type": "string"}}},
        "DiscussionRequest": {"type": "object", "required": ["title", "content"], "properties": {"title": {"type": "string"}, "content": {"type": "string"}}},
        "ReplyRequest": {"type": "object", "required": ["content"], "properties": {"content": {"type": "string"}}},
        "QuestionOption": {"type": "object", "required": ["text"], "properties": {"key": {"type": "string", "example": "A"}, "text": {"type": "string"}, "is_correct": {"type": "boolean"}}},
        "QuestionRequest": {
            "type": "object", "required": ["course_id", "type", "difficulty", "stem"],
            "properties": {"course_id": {"type": "integer", "example": 1}, "type": {"type": "string", "enum": ["single_choice", "multiple_choice", "true_false", "short_answer"]},
                           "difficulty": {"type": "string", "enum": ["easy", "medium", "hard"]}, "stem": {"type": "string"},
                           "options": {"type": "array", "items": {"$ref": "#/components/schemas/QuestionOption"}},
                           "correct_answer": {"type": "string", "description": "Required for true_false; reference answer for short_answer; derived from options for choice questions"},
                           "explanation": {"type": "string"}},
        },
        "ExamRequest": {
            "type": "object", "required": ["course_id", "title", "start_at", "end_at", "duration_minutes"],
            "properties": {"course_id": {"type": "integer"}, "title": {"type": "string"}, "description": {"type": "string"},
                           "start_at": {"type": "string", "format": "date-time"}, "end_at": {"type": "string", "format": "date-time"},
                           "duration_minutes": {"type": "integer", "minimum": 1, "maximum": 600}, "pass_score": {"type": "integer", "minimum": 0, "maximum": 100},
                           "shuffle_questions": {"type": "boolean"}, "show_answers": {"type": "boolean"}},
        },
        "ExamUpdateRequest": {
            "type": "object",
            "properties": {"course_id": {"type": "integer"}, "title": {"type": "string"}, "description": {"type": "string"}, "start_at": {"type": "string", "format": "date-time"},
                           "end_at": {"type": "string", "format": "date-time"}, "duration_minutes": {"type": "integer"}, "pass_score": {"type": "integer"},
                           "shuffle_questions": {"type": "boolean"}, "show_answers": {"type": "boolean"}},
        },
        "ExamQuestionRequest": {"type": "object", "required": ["question_id"], "properties": {"question_id": {"type": "integer"}, "points": {"type": "integer", "minimum": 1, "maximum": 100, "default": 5}, "order_index": {"type": "integer"}}},
        "ExamQuestionUpdateRequest": {"type": "object", "properties": {"points": {"type": "integer", "minimum": 1, "maximum": 100}, "order_index": {"type": "integer"}}},
        "ExamAnswer": {"type": "object", "required": ["question_id"], "properties": {"question_id": {"type": "integer"}, "answer": {"description": "Option key ('A'), comma-separated keys ('A,B,C'), 'true'/'false', or free text for short answers", "nullable": True}}},
        "ExamSubmitRequest": {"type": "object", "required": ["answers"], "properties": {"answers": {"type": "array", "items": {"$ref": "#/components/schemas/ExamAnswer"}}, "tab_switch_count": {"type": "integer", "minimum": 0, "default": 0}}},
        "GradeItem": {"type": "object", "required": ["answer_id", "points_awarded"], "properties": {"answer_id": {"type": "integer"}, "points_awarded": {"type": "number", "minimum": 0}, "teacher_feedback": {"type": "string"}}},
        "GradeAttemptRequest": {"type": "object", "required": ["grades"], "properties": {"grades": {"type": "array", "items": {"$ref": "#/components/schemas/GradeItem"}}}},
        "ExamAutosaveRequest": {
            "type": "object", "required": ["answers"],
            "properties": {"answers": {"type": "array", "items": {"$ref": "#/components/schemas/ExamAnswer"}}, "tab_switch_count": {"type": "integer", "minimum": 0, "default": 0}},
        },
        "ReleaseResultsRequest": {"type": "object", "required": ["released"], "properties": {"released": {"type": "boolean", "description": "true releases scores/answers to students; false withholds them"}}},
        "ExtendAttemptRequest": {"type": "object", "properties": {"minutes": {"type": "integer", "minimum": 1, "maximum": 120, "default": 5, "description": "Extra minutes added to the current attempt deadline"}}},
        "ParticipantStateRequest": {
            "type": "object", "minProperties": 1,
            "properties": {"is_muted": {"type": "boolean"}, "is_video_on": {"type": "boolean"}, "hand_raised": {"type": "boolean"}},
            "description": "Provide at least one of is_muted, is_video_on or hand_raised.",
        },
        "LiveSessionRequest": {
            "type": "object", "required": ["course_id", "title", "start_at", "end_at"],
            "properties": {"course_id": {"type": "integer"}, "title": {"type": "string"}, "description": {"type": "string"},
                           "start_at": {"type": "string", "format": "date-time"}, "end_at": {"type": "string", "format": "date-time"}},
        },
        "LiveSessionUpdateRequest": {
            "type": "object",
            "properties": {"course_id": {"type": "integer"}, "title": {"type": "string"}, "description": {"type": "string"},
                           "start_at": {"type": "string", "format": "date-time"}, "end_at": {"type": "string", "format": "date-time"}},
        },
        "LiveMessageRequest": {
            "type": "object", "required": ["content"],
            "properties": {"content": {"type": "string", "maxLength": 500}, "message_type": {"type": "string", "enum": ["chat", "question", "answer"], "default": "chat"}},
        },
        "AdminCreateUserRequest": {
            "type": "object", "required": ["full_name", "email", "password", "role"],
            "properties": {"full_name": {"type": "string"}, "email": {"type": "string", "format": "email"}, "password": {"type": "string", "minLength": 8},
                           "role": {"type": "string", "enum": ["student", "teacher", "admin"]}, "status": {"type": "string", "enum": ["active", "blocked"]}, "student_no": {"type": "string"}},
        },
        "AdminUpdateUserRequest": {
            "type": "object",
            "properties": {"full_name": {"type": "string"}, "email": {"type": "string", "format": "email"}, "role": {"type": "string", "enum": ["student", "teacher", "admin"]},
                           "status": {"type": "string", "enum": ["active", "blocked"]}, "student_no": {"type": "string"}, "bio": {"type": "string"}, "password": {"type": "string", "minLength": 8}},
        },
    },
}

spec = {
    "openapi": "3.0.3",
    "info": {
        "title": "StarClass Learning Platform API",
        "version": "1.2.0",
        "description": "RESTful JSON API for StarClass — a Chaoxing-inspired learning platform with 13 courses (12 published, 5 complete new courses with downloadable PPT slide decks), question bank, timed exams with server autosave and teacher-controlled monitoring / extend / force-submit / result release, live sessions with synchronised mic, camera and hand-raise state + host moderation, global role-aware search and admin controls. All protected endpoints require `Authorization: Bearer <JWT>`. Every response uses the unified envelope `{code, message, data}` where `code = 0` means success.",
    },
    "servers": [{"url": "http://127.0.0.1:5050", "description": "Local development server"}],
    "tags": [
        {"name": "Public", "description": "Health, landing overview, metadata, global search and dashboard feeds"},
        {"name": "Auth", "description": "Registration, login, profile and password"},
        {"name": "Courses", "description": "Courses, enrollment, chapters, announcements and discussions"},
        {"name": "Questions", "description": "Reusable question bank"},
        {"name": "Exams", "description": "Exam authoring, delivery, submission, results and grading"},
        {"name": "Live Sessions", "description": "Scheduling, hosting and real-time chat / Q&A"},
        {"name": "Admin", "description": "User management, audit logs and reports"},
        {"name": "Dashboard", "description": "Role-aware dashboard and notifications"},
    ],
    "paths": paths,
    "components": components,
}

OUT.write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
print(f"Wrote {OUT} with {len(paths)} paths and {sum(len(v) for v in paths.values())} operations")

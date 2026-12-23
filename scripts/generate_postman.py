"""Generate the Postman collection + environment for API evidence."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "api"
OUT.mkdir(parents=True, exist_ok=True)


def request(name, method, path, auth="student", body=None, query=None, tests=None, description=None):
    headers = []
    if auth:
        token_var = {"student": "studentToken", "teacher": "teacherToken", "otherTeacher": "otherTeacherToken",
                     "admin": "adminToken", "otherStudent": "otherStudentToken"}[auth]
        headers.append({"key": "Authorization", "value": "Bearer {{%s}}" % token_var, "type": "text"})
    url = {"raw": "{{baseUrl}}" + path + (("?" + "&".join(f"{k}={v}" for k, v in (query or {}).items())) if query else ""),
           "host": ["{{baseUrl}}"], "path": [seg for seg in path.strip("/").split("/") if seg != ""]}
    if query:
        url["query"] = [{"key": k, "value": str(v)} for k, v in query.items()]
    item = {"name": name, "request": {"method": method, "header": headers, "url": url, "description": description or name}}
    if body is not None:
        item["request"]["header"].append({"key": "Content-Type", "value": "application/json", "type": "text"})
        item["request"]["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2)}
    if tests:
        item["event"] = [{"listen": "test", "script": {"type": "text/javascript", "exec": tests}}]
    return item


def login_request(name, email, password, token_var, role):
    return request(name, "POST", "/api/auth/login", auth=None, body={"email": email, "password": password}, tests=[
        f"pm.test('200 OK for {role} login', function () {{ pm.response.to.have.status(200); }});",
        "pm.test('Unified success envelope', function () { const j = pm.response.json(); pm.expect(j.code).to.eql(0); pm.expect(j.data.token).to.be.a('string'); });",
        f"pm.collectionVariables.set('{token_var}', pm.response.json().data.token);",
        f"if (!pm.collectionVariables.get('{role}Id')) pm.collectionVariables.set('{role}Id', pm.response.json().data.user.id);",
    ])


common = [
    "pm.test('Status is 2xx', function () { pm.expect(pm.response.code).to.be.within(200, 299); });",
    "pm.test('Unified envelope has code/message/data', function () { const j = pm.response.json(); pm.expect(j).to.have.property('code'); pm.expect(j).to.have.property('message'); pm.expect(j).to.have.property('data'); });",
    "pm.test('Response time under 2000ms', function () { pm.expect(pm.response.responseTime).to.be.below(2000); });",
]

collection = {
    "info": {
        "name": "StarClass Learning Platform API v1.1",
        "description": "Postman collection covering Auth, Global Search, Courses, Questions, Exams (autosave, teacher monitor, release/withhold results, extend, force-submit), Live Sessions (chat + mic/camera/hand state) and Admin endpoints. Run the three Login requests first to populate tokens, then run folders in order. Base URL default: http://127.0.0.1:5050.",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "variable": [
        {"key": "baseUrl", "value": "http://127.0.0.1:5050"},
        {"key": "studentToken", "value": ""}, {"key": "teacherToken", "value": ""},
        {"key": "adminToken", "value": ""}, {"key": "otherStudentToken", "value": ""}, {"key": "otherTeacherToken", "value": ""},
        {"key": "courseId", "value": "1"}, {"key": "questionId", "value": "1"}, {"key": "examId", "value": "2"},
        {"key": "attemptId", "value": "1"}, {"key": "otherAttemptId", "value": ""}, {"key": "sessionId", "value": "1"}, {"key": "userId", "value": "6"},
        {"key": "createdCourseId", "value": ""}, {"key": "createdQuestionId", "value": ""}, {"key": "createdExamId", "value": ""},
        {"key": "createdSessionId", "value": ""}, {"key": "createdUserId", "value": ""},
    ],
    "item": [
        {
            "name": "00 · Auth & Session (run first)",
            "item": [
                login_request("Login — Student", "student@starclass.edu", "Student@123", "studentToken", "student"),
                login_request("Login — Teacher", "teacher@starclass.edu", "Teacher@123", "teacherToken", "teacher"),
                login_request("Login — Admin", "admin@starclass.edu", "Admin@12345", "adminToken", "admin"),
                login_request("Login — Other Student (Liam)", "liam.zhang@student.starclass.edu", "Student@123", "otherStudentToken", "otherStudent"),
                login_request("Login — Other Teacher (Mei Lin)", "mei.lin@starclass.edu", "Teacher@123", "otherTeacherToken", "otherTeacher"),
                request("Get current user", "GET", "/api/auth/me", auth="student", tests=common + ["pm.test('Role is student', function () { pm.expect(pm.response.json().data.role).to.eql('student'); });"]),
                request("Update profile", "PUT", "/api/auth/profile", auth="student", body={"bio": "Aspiring full-stack developer (updated from Postman).", "avatar_color": "violet"}, tests=common),
                request("Logout (stateless)", "POST", "/api/auth/logout", auth="student", tests=common),
                request("Register — sample teacher (optional)", "POST", "/api/auth/register", auth=None, body={"full_name": "Postman Teacher", "email": "postman.teacher@starclass.edu", "password": "Postman@123", "role": "teacher"}, tests=common),
                request("Change password (optional, run last)", "PUT", "/api/auth/password", auth="student", body={"current_password": "Student@123", "new_password": "Student@456"}, tests=common, description="Optional: changes the demo student password. Run only if you know how to change it back."),
            ],
        },
        {
            "name": "01 · Public, Dashboard & Notifications",
            "item": [
                request("Health check", "GET", "/api/health", auth=None, tests=common),
                request("Landing overview", "GET", "/api/public/overview", auth=None, tests=common + ["pm.test('Featured courses returned', function () { pm.expect(pm.response.json().data.featured_courses.length).to.be.above(0); });"]),
                request("Metadata", "GET", "/api/meta", auth="student", tests=common),
                request("Student dashboard", "GET", "/api/dashboard", auth="student", tests=common + ["pm.test('Has stats and enrolled courses', function () { const d = pm.response.json().data; pm.expect(d.stats.enrolled_courses).to.be.above(0); pm.expect(d.enrolled_courses).to.be.an('array'); });"]),
                request("Teacher dashboard", "GET", "/api/dashboard", auth="teacher", tests=common),
                request("Admin dashboard", "GET", "/api/dashboard", auth="admin", tests=common),
                request("Notifications", "GET", "/api/notifications", auth="student", tests=common),
                request("Global search — student (courses, exams, live only)", "GET", "/api/search", auth="student", query={"q": "Software"}, tests=common + ["pm.test('No staff-only groups for students', function () { const types = pm.response.json().data.groups.map(g => g.type); pm.expect(types).to.not.include('questions'); pm.expect(types).to.not.include('users'); pm.expect(types).to.include('courses'); });"]),
                request("Global search — teacher (adds own question bank)", "GET", "/api/search", auth="teacher", query={"q": "agile"}, tests=common + ["pm.test('Teacher sees question bank matches', function () { const types = pm.response.json().data.groups.map(g => g.type); pm.expect(types).to.include('questions'); pm.expect(types).to.not.include('users'); });"]),
                request("Global search — admin (adds users)", "GET", "/api/search", auth="admin", query={"q": "Rachel"}, tests=common + ["pm.test('Admin finds the new teacher account', function () { const users = pm.response.json().data.groups.find(g => g.type === 'users').items; pm.expect(users.some(u => u.title === 'Rachel Green')).to.be.true; });"]),
            ],
        },
        {
            "name": "02 · Courses & Enrollment",
            "item": [
                request("List courses (student, paginated)", "GET", "/api/courses", auth="student", query={"page": 1, "per_page": 5}, tests=common),
                request("Search courses by keyword", "GET", "/api/courses", auth="student", query={"search": "Python"}, tests=common + ["pm.test('DS210 found', function () { pm.expect(pm.response.json().data.items.some(c => c.code === 'DS210')).to.be.true; });"]),
                request("Filter courses by category", "GET", "/api/courses", auth="student", query={"category": "Mathematics"}, tests=common),
                request("Get course detail", "GET", "/api/courses/{{courseId}}", auth="student", tests=common + ["pm.test('Chapters returned', function () { pm.expect(pm.response.json().data.chapters.length).to.be.above(0); });"]),
                request("Create course (teacher)", "POST", "/api/courses", auth="teacher", body={"title": "Postman API Course", "code": "PM101", "description": "A course created from the Postman collection to verify the API contract.", "category": "Computer Science", "cover_color": "teal", "status": "draft"}, tests=common + ["pm.test('201 Created', function () { pm.response.to.have.status(201); });", "pm.collectionVariables.set('createdCourseId', pm.response.json().data.id);"]),
                request("Update course (teacher)", "PUT", "/api/courses/{{createdCourseId}}", auth="teacher", body={"title": "Postman API Course (Updated)", "status": "published"}, tests=common),
                request("Create chapter", "POST", "/api/courses/{{createdCourseId}}/chapters", auth="teacher", body={"title": "Week 1 · HTTP Basics", "content": "Methods, status codes, headers and JSON bodies.", "resource_url": "https://developer.mozilla.org/en-US/docs/Web/HTTP", "order_index": 0}, tests=common + ["pm.test('201 Created', function () { pm.response.to.have.status(201); });"]),
                request("Post announcement", "POST", "/api/courses/{{createdCourseId}}/announcements", auth="teacher", body={"title": "Welcome to the Postman course", "content": "This announcement verifies the announcements endpoint."}, tests=common),
                request("Enroll as student (course 7 = AI220)", "POST", "/api/courses/7/enroll", auth="student", tests=common + ["pm.test('Enrolled or already enrolled', function () { pm.expect([200, 201, 409]).to.include(pm.response.code); });"], description="Elena is not enrolled in AI220 (id 7) in seed data. Re-running returns 409, which is expected."),
                request("Leave course", "DELETE", "/api/courses/7/enroll", auth="student", tests=common),
                request("List enrolled students (teacher)", "GET", "/api/courses/{{createdCourseId}}/students", auth="teacher", tests=common),
                request("Delete created course (teacher)", "DELETE", "/api/courses/{{createdCourseId}}", auth="teacher", tests=common),
            ],
        },
        {
            "name": "03 · Question Bank",
            "item": [
                request("List questions (teacher)", "GET", "/api/questions", auth="teacher", query={"page": 1, "per_page": 10}, tests=common),
                request("Filter questions", "GET", "/api/questions", auth="teacher", query={"course_id": 1, "difficulty": "hard"}, tests=common),
                request("Create single-choice question", "POST", "/api/questions", auth="teacher", body={"course_id": 1, "type": "single_choice", "difficulty": "medium", "stem": "Which data structure is used by a breadth-first search?", "options": [{"key": "A", "text": "Stack", "is_correct": False}, {"key": "B", "text": "Queue", "is_correct": True}, {"key": "C", "text": "Binary heap", "is_correct": False}, {"key": "D", "text": "Hash table", "is_correct": False}], "explanation": "BFS explores vertices level by level using a FIFO queue."}, tests=common + ["pm.test('201 Created + answer key B', function () { pm.response.to.have.status(201); pm.expect(pm.response.json().data.correct_answer).to.eql('B'); });", "pm.collectionVariables.set('createdQuestionId', pm.response.json().data.id);"]),
                request("Get created question", "GET", "/api/questions/{{createdQuestionId}}", auth="teacher", tests=common),
                request("Update created question", "PUT", "/api/questions/{{createdQuestionId}}", auth="teacher", body={"course_id": 1, "type": "short_answer", "difficulty": "easy", "stem": "Explain why BFS uses a queue.", "correct_answer": "A queue removes vertices in FIFO order, so vertices are visited level by level.", "explanation": "FIFO order guarantees shortest-path discovery in unweighted graphs."}, tests=common),
                request("Validation example: single choice with two correct answers", "POST", "/api/questions", auth="teacher", body={"course_id": 1, "type": "single_choice", "difficulty": "easy", "stem": "Invalid question", "options": [{"key": "A", "text": "One", "is_correct": True}, {"key": "B", "text": "Two", "is_correct": True}]}, tests=["pm.test('400 Bad Request', function () { pm.response.to.have.status(400); });", "pm.test('Error envelope', function () { const j = pm.response.json(); pm.expect(j.code).to.not.eql(0); pm.expect(j.data).to.eql(null); });"]),
                request("Delete unused created question", "DELETE", "/api/questions/{{createdQuestionId}}", auth="teacher", tests=common),
            ],
        },
        {
            "name": "04 · Exams, Delivery & Grading",
            "item": [
                request("List exams (teacher)", "GET", "/api/exams", auth="teacher", query={"page": 1, "per_page": 20}, tests=common),
                request("List exams (student)", "GET", "/api/exams", auth="student", query={"page": 1, "per_page": 50}, tests=common),
                request("Create draft exam", "POST", "/api/exams", auth="teacher", body={"course_id": 1, "title": "Postman Practice Exam", "description": "Created by the Postman collection.", "start_at": "2026-12-24T10:00:00Z", "end_at": "2026-12-30T10:00:00Z", "duration_minutes": 30, "pass_score": 60, "show_answers": True, "shuffle_questions": False}, tests=common + ["pm.test('201 Created and draft', function () { pm.response.to.have.status(201); pm.expect(pm.response.json().data.status).to.eql('draft'); });", "pm.collectionVariables.set('createdExamId', pm.response.json().data.id);"], description="Dates are fixed examples; update them to future dates if you run the collection later."),
                request("Add question to created exam", "POST", "/api/exams/{{createdExamId}}/questions", auth="teacher", body={"question_id": 1, "points": 10}, tests=common),
                request("Publish created exam", "POST", "/api/exams/{{createdExamId}}/publish", auth="teacher", tests=common),
                request("Close created exam", "POST", "/api/exams/{{createdExamId}}/close", auth="teacher", tests=common),
                request("Delete created exam", "DELETE", "/api/exams/{{createdExamId}}", auth="teacher", tests=common),
                request("Exam detail (teacher sees answer key + analytics)", "GET", "/api/exams/{{examId}}", auth="teacher", tests=common + ["pm.test('Questions include correct answers for teacher', function () { pm.expect(pm.response.json().data.questions[0].question).to.have.property('correct_answer'); });"]),
                request("Start CS201 Midterm exam (student)", "POST", "/api/exams/{{examId}}/start", auth="student", tests=common + ["pm.test('Questions hide answer keys', function () { const qs = pm.response.json().data.questions; pm.expect(qs[0]).to.not.have.property('correct_answer'); pm.expect(qs[0].options[0]).to.not.have.property('is_correct'); });", "pm.collectionVariables.set('attemptId', pm.response.json().data.attempt.id);"]),
                request("Autosave draft answers (student)", "PUT", "/api/exams/{{examId}}/autosave", auth="student", body={"answers": [{"question_id": 1, "answer": "A"}, {"question_id": 8, "answer": "Draft: a circular queue reuses freed front slots by wrapping the rear pointer, keeping enqueue and dequeue O(1)."}], "tab_switch_count": 1}, tests=common + ["pm.test('Two answers saved server-side', function () { const d = pm.response.json().data; pm.expect(d.saved_count).to.eql(2); pm.expect(d.tab_switch_count).to.eql(1); pm.expect(d.saved_at).to.be.a('string'); });"]),
                request("Attempt state poll (student)", "GET", "/api/exams/{{examId}}/attempt-state", auth="student", tests=common + ["pm.test('Attempt is in progress with saved answers', function () { const d = pm.response.json().data; pm.expect(d.attempt.status).to.eql('in_progress'); pm.expect(d.saved_count).to.eql(2); pm.expect(d.attempt.expires_at).to.be.a('string'); });"]),
                request("Extend attempt by 5 minutes (teacher)", "POST", "/api/attempts/{{attemptId}}/extend", auth="teacher", body={"minutes": 5}, tests=common + ["pm.test('Deadline moved forward', function () { const d = pm.response.json().data; pm.expect(d.added_minutes).to.eql(5); pm.expect(d.expires_at).to.be.a('string'); });"]),
                request("Submit all-correct answers (student)", "POST", "/api/exams/{{examId}}/submit", auth="student", body={"answers": [{"question_id": 1, "answer": "A"}, {"question_id": 4, "answer": "A"}, {"question_id": 6, "answer": "A"}, {"question_id": 7, "answer": "A,B,C"}, {"question_id": 8, "answer": "A circular queue wraps pointers around to reuse freed slots at the front, keeping enqueue and dequeue O(1) and avoiding false overflow."}, {"question_id": 9, "answer": "A"}, {"question_id": 10, "answer": "false"}], "tab_switch_count": 1}, tests=common + ["pm.test('Submitted; results withheld until released', function () { const d = pm.response.json().data; pm.expect(d.status).to.eql('submitted'); pm.expect(d.results_released).to.eql(false); pm.expect(d.score).to.eql(null); pm.expect(d.answers).to.eql([]); });", "pm.collectionVariables.set('attemptId', pm.response.json().data.id);"], description="Only run once on a fresh seed database; a second submission returns 409 as designed. CS201 Midterm starts with results withheld, so the student response hides scores until the teacher releases them."),
                request("My attempts (student, withheld scores hidden)", "GET", "/api/attempts/my", auth="student", tests=common),
                request("Get attempt detail (teacher sees scores)", "GET", "/api/attempts/{{attemptId}}", auth="teacher", tests=common + ["pm.test('Teacher sees objective score 35', function () { const d = pm.response.json().data; pm.expect(d.objective_score).to.eql(35); pm.expect(d.answers.length).to.eql(7); });"]),
                request("Exam attempts + analytics (teacher)", "GET", "/api/exams/{{examId}}/attempts", auth="teacher", tests=common + ["pm.test('Analytics present', function () { const a = pm.response.json().data.analytics; pm.expect(a).to.have.property('pending_grading_count'); pm.expect(a).to.have.property('pass_rate'); });"]),
                request("Release results to students (teacher)", "POST", "/api/exams/{{examId}}/release-results", auth="teacher", body={"released": True}, tests=common + ["pm.test('Results released', function () { pm.expect(pm.response.json().data.results_released).to.eql(true); });"]),
                request("Get own result after release (student)", "GET", "/api/attempts/{{attemptId}}", auth="student", tests=common + ["pm.test('Student now sees 35/45 = 77.8%', function () { const d = pm.response.json().data; pm.expect(d.objective_score).to.eql(35); pm.expect(d.score).to.eql(35); pm.expect(d.percentage).to.eql(77.8); pm.expect(d.answers.length).to.eql(7); pm.expect(d.reveal_answers).to.eql(true); });"]),
                request("Withhold results again (teacher)", "POST", "/api/exams/{{examId}}/release-results", auth="teacher", body={"released": False}, tests=common + ["pm.test('Results withheld', function () { pm.expect(pm.response.json().data.results_released).to.eql(false); });"]),
                request("Release results again (teacher)", "POST", "/api/exams/{{examId}}/release-results", auth="teacher", body={"released": True}, tests=common),
                request("Start exam as second student (Liam)", "POST", "/api/exams/{{examId}}/start", auth="otherStudent", tests=common + ["pm.test('Second student attempt started', function () { pm.expect(pm.response.json().data.attempt.status).to.eql('in_progress'); });", "pm.collectionVariables.set('otherAttemptId', pm.response.json().data.attempt.id);"]),
                request("Liam autosaves one answer", "PUT", "/api/exams/{{examId}}/autosave", auth="otherStudent", body={"answers": [{"question_id": 1, "answer": "A"}, {"question_id": 4, "answer": "B"}]}, tests=common + ["pm.test('Two answers saved for Liam', function () { pm.expect(pm.response.json().data.saved_count).to.eql(2); });"]),
                request("Force-submit Liam's in-progress attempt (teacher)", "POST", "/api/attempts/{{otherAttemptId}}/force-submit", auth="teacher", tests=common + ["pm.test('Force-submitted from autosaved answers', function () { const d = pm.response.json().data; pm.expect(d.status).to.eql('submitted'); pm.expect(d.objective_score).to.be.above(0); pm.expect(d.submitted_at).to.be.a('string'); });"]),
                request("Grade short answer (teacher)", "PUT", "/api/attempts/{{attemptId}}/grade", auth="teacher", body={"grades": [{"answer_id": 1, "points_awarded": 9, "teacher_feedback": "Replace answer_id with the short-answer answer_id returned by Get attempt detail."}]}, tests=["pm.test('200 or 404/400 for placeholder answer id', function () { pm.expect([200, 400, 404]).to.include(pm.response.code); });"], description="Open Get attempt detail, copy the answer_id of the short_answer row, paste it here, then run."),
                request("RBAC check: student cannot grade (403)", "PUT", "/api/attempts/{{attemptId}}/grade", auth="student", body={"grades": [{"answer_id": 1, "points_awarded": 10}]}, tests=["pm.test('403 Forbidden', function () { pm.response.to.have.status(403); });", "pm.test('Error code 40301', function () { pm.expect(pm.response.json().code).to.eql(40301); });"]),
            ],
        },
        {
            "name": "05 · Live Sessions & Realtime Chat",
            "item": [
                request("List live sessions (student)", "GET", "/api/live-sessions", auth="student", query={"per_page": 20}, tests=common),
                request("Schedule live session (teacher)", "POST", "/api/live-sessions", auth="teacher", body={"course_id": 1, "title": "Postman Live Session", "description": "A live session created from Postman.", "start_at": "2026-12-25T09:00:00Z", "end_at": "2026-12-25T10:00:00Z"}, tests=common + ["pm.test('Meeting code generated', function () { const code = pm.response.json().data.meeting_code; pm.expect(code).to.match(/^SC-[A-Z2-9]{6}$/); });", "pm.collectionVariables.set('createdSessionId', pm.response.json().data.id);"]),
                request("Start live session", "POST", "/api/live-sessions/{{createdSessionId}}/start", auth="teacher", tests=common + ["pm.test('Status is live', function () { pm.expect(pm.response.json().data.status).to.eql('live'); });"]),
                request("Student mutes mic, turns camera off and raises hand", "PUT", "/api/live-sessions/{{createdSessionId}}/me/state", auth="student", body={"is_muted": True, "is_video_on": False, "hand_raised": True}, tests=common + ["pm.test('State returned', function () { const d = pm.response.json().data; pm.expect(d.is_muted).to.eql(true); pm.expect(d.is_video_on).to.eql(false); pm.expect(d.hand_raised).to.eql(true); });"]),
                request("Room state reflects raised hand", "GET", "/api/live-sessions/{{createdSessionId}}", auth="teacher", tests=common + ["pm.test('Counts updated', function () { const d = pm.response.json().data; pm.expect(d.muted_count).to.be.at.least(1); pm.expect(d.hand_raised_count).to.eql(1); pm.expect(d.camera_off_count).to.be.at.least(1); });"]),
                request("Host moderates student camera and mic", "PUT", "/api/live-sessions/{{createdSessionId}}/participants/{{studentId}}/state", auth="teacher", body={"is_muted": True, "is_video_on": False}, tests=common + ["pm.test('Host action applied', function () { const d = pm.response.json().data; pm.expect(d.is_muted).to.eql(true); pm.expect(d.is_video_on).to.eql(false); });"]),
                request("Host mutes all students", "POST", "/api/live-sessions/{{createdSessionId}}/mute-all", auth="teacher", tests=common + ["pm.test('Muted count returned', function () { pm.expect(pm.response.json().data.muted_count).to.be.above(0); });"]),
                request("Student unmutes self and lowers hand", "PUT", "/api/live-sessions/{{createdSessionId}}/me/state", auth="student", body={"is_muted": False, "hand_raised": False}, tests=common + ["pm.test('Student can unmute self', function () { const d = pm.response.json().data; pm.expect(d.is_muted).to.eql(false); pm.expect(d.hand_raised).to.eql(false); });"]),
                request("Post chat message (student)", "POST", "/api/live-sessions/{{createdSessionId}}/messages", auth="student", body={"content": "Hello from Postman!", "message_type": "chat"}, tests=common + ["pm.test('201 Created', function () { pm.response.to.have.status(201); });"]),
                request("Post question (student)", "POST", "/api/live-sessions/{{createdSessionId}}/messages", auth="student", body={"content": "Can you explain the difference between BFS and DFS?", "message_type": "question"}, tests=common),
                request("Answer question (host teacher)", "POST", "/api/live-sessions/{{createdSessionId}}/messages", auth="teacher", body={"content": "BFS uses a queue and finds shortest paths; DFS uses a stack/recursion and explores deeply.", "message_type": "answer"}, tests=common),
                request("Messages since id=0", "GET", "/api/live-sessions/{{createdSessionId}}/messages", auth="student", query={"after_id": 0}, tests=common),
                request("End live session", "POST", "/api/live-sessions/{{createdSessionId}}/end", auth="teacher", tests=common + ["pm.test('Status is ended', function () { pm.expect(pm.response.json().data.status).to.eql('ended'); });"]),
                request("State change rejected after session ended (409)", "PUT", "/api/live-sessions/{{createdSessionId}}/me/state", auth="student", body={"is_muted": True}, tests=["pm.test('409 Conflict once ended', function () { pm.response.to.have.status(409); });"]),
                request("Delete created session", "DELETE", "/api/live-sessions/{{createdSessionId}}", auth="teacher", tests=common),
            ],
        },
        {
            "name": "06 · Administration, Reports & Audit",
            "item": [
                request("List users (admin, paginated)", "GET", "/api/admin/users", auth="admin", query={"page": 1, "per_page": 10}, tests=common),
                request("Search users", "GET", "/api/admin/users", auth="admin", query={"search": "Elena"}, tests=common),
                request("Create user (admin)", "POST", "/api/admin/users", auth="admin", body={"full_name": "Postman Created User", "email": "postman.user@student.starclass.edu", "password": "Postman@123", "role": "student", "student_no": "SC2026998", "status": "active"}, tests=common + ["pm.test('201 Created', function () { pm.response.to.have.status(201); });", "pm.collectionVariables.set('createdUserId', pm.response.json().data.id);"]),
                request("Block user", "PUT", "/api/admin/users/{{createdUserId}}", auth="admin", body={"status": "blocked"}, tests=common + ["pm.test('Status blocked', function () { pm.expect(pm.response.json().data.status).to.eql('blocked'); });"]),
                request("Unblock user", "PUT", "/api/admin/users/{{createdUserId}}", auth="admin", body={"status": "active"}, tests=common),
                request("Delete created user", "DELETE", "/api/admin/users/{{createdUserId}}", auth="admin", tests=common),
                request("RBAC check: teacher cannot list users (403)", "GET", "/api/admin/users", auth="teacher", tests=["pm.test('403 Forbidden', function () { pm.response.to.have.status(403); });"]),
                request("Reports", "GET", "/api/admin/reports", auth="admin", tests=common + ["pm.test('Summary and courses present', function () { const d = pm.response.json().data; pm.expect(d.summary.total_users).to.be.above(0); pm.expect(d.courses.length).to.be.above(0); pm.expect(d.top_students.length).to.be.above(0); });"]),
                request("Audit logs", "GET", "/api/admin/audit-logs", auth="admin", query={"page": 1, "per_page": 10}, tests=common),
            ],
        },
    ],
}

env = {
    "id": "starclass-local-env",
    "name": "StarClass Local (5050)",
    "values": [
        {"key": "baseUrl", "value": "http://127.0.0.1:5050", "enabled": True},
        {"key": "studentToken", "value": "", "enabled": True},
        {"key": "teacherToken", "value": "", "enabled": True},
        {"key": "adminToken", "value": "", "enabled": True},
    ],
    "_postman_variable_scope": "environment",
}

(OUT / "StarClass.postman_collection.json").write_text(json.dumps(collection, indent=2, ensure_ascii=False), encoding="utf-8")
(OUT / "StarClass.postman_environment.json").write_text(json.dumps(env, indent=2, ensure_ascii=False), encoding="utf-8")
total = sum(len(folder["item"]) for folder in collection["item"])
print("Postman collection written with", total, "requests in", len(collection["item"]), "folders")

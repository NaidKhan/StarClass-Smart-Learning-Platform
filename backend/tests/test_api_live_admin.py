"""API tests: live sessions & chat, admin user management, reports and audit logs."""
from datetime import datetime, timedelta


def iso(hours):
    return (datetime.utcnow() + timedelta(hours=hours)).isoformat() + "Z"


def find_course(client, headers, code):
    items = client.get(f"/api/courses?search={code}&per_page=50", headers=headers).get_json()["data"]["items"]
    return next(item for item in items if item["code"] == code)


def test_live_session_lifecycle_and_realtime_chat(client, teacher_headers, other_teacher_headers, student_headers, other_student_headers, admin_headers):
    cs201 = find_course(client, teacher_headers, "CS201")
    created = client.post("/api/live-sessions", headers=teacher_headers, json={
        "course_id": cs201["id"], "title": "Live Problem Solving: Graphs",
        "description": "Bring your BFS and DFS questions.",
        "start_at": iso(24), "end_at": iso(26),
    })
    assert created.status_code == 201
    session = created.get_json()["data"]
    session_id = session["id"]
    assert session["meeting_code"].startswith("SC-") and len(session["meeting_code"]) == 9
    assert session["status"] == "scheduled" and session["can_manage"] is True
    assert session["participant_count"] == 41  # host + 40 enrolled students

    assert client.put(f"/api/live-sessions/{session_id}", headers=other_teacher_headers, json={"title": "Hijack"}).status_code == 403
    updated = client.put(f"/api/live-sessions/{session_id}", headers=teacher_headers,
                         json={"title": "Live Problem Solving: Graphs & Shortest Paths"})
    assert updated.status_code == 200 and updated.get_json()["data"]["title"].endswith("Shortest Paths")

    listed = client.get("/api/live-sessions?per_page=50", headers=student_headers).get_json()["data"]["items"]
    assert any(item["id"] == session_id for item in listed)
    assert client.get(f"/api/live-sessions/{session_id}", headers=student_headers).status_code == 200
    assert client.get(f"/api/live-sessions/{session_id}", headers=other_teacher_headers).status_code == 403
    assert client.get(f"/api/live-sessions/{session_id}", headers=admin_headers).status_code == 200
    assert client.get(f"/api/live-sessions/{session_id}/messages", headers=student_headers).get_json()["data"] == []
    # Chat is closed while the session is still scheduled.
    assert client.post(f"/api/live-sessions/{session_id}/messages", headers=student_headers,
                       json={"content": "Too early"}).status_code == 409

    started = client.post(f"/api/live-sessions/{session_id}/start", headers=teacher_headers)
    assert started.status_code == 200 and started.get_json()["data"]["status"] == "live"
    # A live session cannot be deleted before it ends.
    assert client.delete(f"/api/live-sessions/{session_id}", headers=teacher_headers).status_code == 409

    first = client.post(f"/api/live-sessions/{session_id}/messages", headers=student_headers,
                        json={"content": "Hello from Elena!", "message_type": "chat"})
    assert first.status_code == 201 and first.get_json()["data"]["content"] == "Hello from Elena!"
    first_id = first.get_json()["data"]["id"]

    question = client.post(f"/api/live-sessions/{session_id}/messages", headers=other_student_headers,
                           json={"content": "When should we use Dijkstra instead of BFS?", "message_type": "question"})
    assert question.status_code == 201
    answer = client.post(f"/api/live-sessions/{session_id}/messages", headers=teacher_headers,
                         json={"content": "Use Dijkstra when edges have different non-negative weights.", "message_type": "answer"})
    assert answer.status_code == 201
    assert client.post(f"/api/live-sessions/{session_id}/messages", headers=student_headers,
                       json={"content": "Fake answer", "message_type": "answer"}).status_code == 403
    assert client.post(f"/api/live-sessions/{session_id}/messages", headers=student_headers,
                       json={"content": "   "}).status_code == 400

    all_messages = client.get(f"/api/live-sessions/{session_id}/messages", headers=student_headers).get_json()["data"]
    # The start system message + student chat + question + host answer = 4 messages.
    assert len(all_messages) == 4
    # Polling with after_id returns only newer messages.
    newer = client.get(f"/api/live-sessions/{session_id}/messages?after_id={first_id}", headers=student_headers).get_json()["data"]
    assert all(item["id"] > first_id for item in newer)
    assert any(item["message_type"] == "answer" for item in newer)

    ended = client.post(f"/api/live-sessions/{session_id}/end", headers=teacher_headers)
    assert ended.status_code == 200 and ended.get_json()["data"]["status"] == "ended"
    assert client.post(f"/api/live-sessions/{session_id}/messages", headers=student_headers,
                       json={"content": "After the end"}).status_code == 409
    # Re-starting an ended session is blocked.
    assert client.post(f"/api/live-sessions/{session_id}/start", headers=teacher_headers).status_code == 409
    assert client.delete(f"/api/live-sessions/{session_id}", headers=teacher_headers).status_code == 200
    assert client.get(f"/api/live-sessions/{session_id}", headers=teacher_headers).status_code == 404


def test_live_session_access_for_unenrolled_student(client, teacher_headers, other_teacher_headers):
    created = client.post("/api/auth/register", json={
        "full_name": "Outside Student", "email": "outside@student.starclass.edu",
        "password": "Outside@123", "role": "student",
    })
    headers = {"Authorization": f"Bearer {created.get_json()['data']['token']}"}
    assert client.get("/api/live-sessions?per_page=50", headers=headers).get_json()["data"]["total"] == 0
    assert client.get("/api/live-sessions/1", headers=headers).status_code == 403
    assert client.get("/api/live-sessions/1/messages", headers=headers).status_code == 403

    # Mei Lin cannot schedule a live session for Daniel's CS201 course.
    cs201 = find_course(client, teacher_headers, "CS201")
    response = client.post("/api/live-sessions", headers=other_teacher_headers, json={
        "course_id": cs201["id"], "title": "Wrong course", "start_at": iso(2), "end_at": iso(3),
    })
    assert response.status_code == 403


def test_admin_user_management_full_lifecycle(client, admin_headers):
    listing = client.get("/api/admin/users?role=teacher&per_page=20", headers=admin_headers).get_json()["data"]
    assert listing["total"] == 4 and all(item["role"] == "teacher" for item in listing["items"])
    search = client.get("/api/admin/users?search=Elena&per_page=20", headers=admin_headers).get_json()["data"]
    assert search["total"] == 1 and search["items"][0]["full_name"] == "Elena Petrova"
    assert client.get("/api/admin/users?role=wizard", headers=admin_headers).status_code == 400

    created = client.post("/api/admin/users", headers=admin_headers, json={
        "full_name": "Managed Student", "email": "managed.student@student.starclass.edu",
        "password": "Managed@123", "role": "student", "student_no": "SC2026999", "status": "active",
    })
    assert created.status_code == 201
    managed = created.get_json()["data"]
    managed_id = managed["id"]
    assert managed["student_no"] == "SC2026999"
    assert "password" not in managed

    # Duplicate email, invalid role, missing password.
    base = {"full_name": "Another", "email": "managed.student@student.starclass.edu", "password": "Managed@123", "role": "student"}
    assert client.post("/api/admin/users", headers=admin_headers, json=base).status_code == 409
    assert client.post("/api/admin/users", headers=admin_headers, json={**base, "email": "x1@starclass.edu", "role": "superuser"}).status_code == 400
    assert client.post("/api/admin/users", headers=admin_headers, json={"full_name": "No Pass", "email": "x2@starclass.edu", "role": "student"}).status_code == 400

    login = client.post("/api/auth/login", json={"email": "managed.student@student.starclass.edu", "password": "Managed@123"})
    assert login.status_code == 200
    old_token = {"Authorization": f"Bearer {login.get_json()['data']['token']}"}

    # Block -> login and existing token are rejected. Unblock -> works again.
    blocked = client.put(f"/api/admin/users/{managed_id}", headers=admin_headers, json={"status": "blocked"})
    assert blocked.status_code == 200 and blocked.get_json()["data"]["status"] == "blocked"
    assert client.post("/api/auth/login", json={"email": "managed.student@student.starclass.edu", "password": "Managed@123"}).status_code == 403
    assert client.get("/api/auth/me", headers=old_token).status_code == 403
    unblocked = client.put(f"/api/admin/users/{managed_id}", headers=admin_headers, json={"status": "active"})
    assert unblocked.status_code == 200 and unblocked.get_json()["data"]["status"] == "active"

    # Admin password reset and profile edit.
    reset = client.put(f"/api/admin/users/{managed_id}", headers=admin_headers, json={
        "full_name": "Managed Student Renamed", "password": "ResetPass@123", "role": "teacher",
    })
    assert reset.status_code == 200
    assert reset.get_json()["data"]["role"] == "teacher"
    assert reset.get_json()["data"]["student_no"] is None
    assert client.post("/api/auth/login", json={"email": "managed.student@student.starclass.edu", "password": "Managed@123"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "managed.student@student.starclass.edu", "password": "ResetPass@123"}).status_code == 200

    deleted = client.delete(f"/api/admin/users/{managed_id}", headers=admin_headers)
    assert deleted.status_code == 200
    assert client.post("/api/auth/login", json={"email": "managed.student@student.starclass.edu", "password": "ResetPass@123"}).status_code == 401


def test_admin_protects_self_last_admin_and_teachers_with_courses(client, admin_headers):
    me = client.get("/api/auth/me", headers=admin_headers).get_json()["data"]
    admin_id = me["id"]
    assert client.put(f"/api/admin/users/{admin_id}", headers=admin_headers, json={"status": "blocked"}).status_code == 400
    assert client.put(f"/api/admin/users/{admin_id}", headers=admin_headers, json={"role": "student"}).status_code == 400
    assert client.delete(f"/api/admin/users/{admin_id}", headers=admin_headers).status_code == 400

    teachers = client.get("/api/admin/users?role=teacher&search=Daniel&per_page=10", headers=admin_headers).get_json()["data"]["items"]
    daniel_id = teachers[0]["id"]
    response = client.delete(f"/api/admin/users/{daniel_id}", headers=admin_headers)
    assert response.status_code == 409


def test_admin_reports_and_audit_logs(client, admin_headers):
    reports = client.get("/api/admin/reports", headers=admin_headers)
    assert reports.status_code == 200
    data = reports.get_json()["data"]
    assert data["summary"]["total_users"] == 45
    assert data["summary"]["students"] == 40
    assert data["summary"]["teachers"] == 4
    assert data["summary"]["admins"] == 1
    assert data["summary"]["total_courses"] == 8
    assert len(data["courses"]) == 8
    assert len(data["top_students"]) >= 5
    scores = [item["average_score"] for item in data["top_students"]]
    assert scores == sorted(scores, reverse=True)
    assert all(0 <= score <= 100 for score in scores)
    assert len(data["recent_audit_logs"]) > 0

    logs = client.get("/api/admin/audit-logs?per_page=10", headers=admin_headers).get_json()["data"]
    assert logs["total"] > 0 and len(logs["items"]) <= 10

    # Creating a user writes an audit entry.
    client.post("/api/admin/users", headers=admin_headers, json={
        "full_name": "Audit Target", "email": "audit.target@student.starclass.edu",
        "password": "AuditPass@123", "role": "student",
    })
    latest = client.get("/api/admin/audit-logs?per_page=5", headers=admin_headers).get_json()["data"]["items"]
    assert any(item["action"] == "admin.user_created" for item in latest)


def test_student_cannot_modify_live_session(client, student_headers):
    assert client.post("/api/live-sessions/1/start", headers=student_headers).status_code == 403
    assert client.post("/api/live-sessions/1/end", headers=student_headers).status_code == 403
    assert client.delete("/api/live-sessions/1", headers=student_headers).status_code == 403

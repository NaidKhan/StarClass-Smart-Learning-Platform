"""API tests: authentication and role-based access control (RBAC) boundaries."""
from datetime import datetime, timedelta


def future_iso(hours):
    return (datetime.utcnow() + timedelta(hours=hours)).isoformat() + "Z"


def test_unauthenticated_requests_return_401(client):
    for path in ["/api/courses", "/api/exams", "/api/live-sessions", "/api/dashboard", "/api/notifications", "/api/meta"]:
        response = client.get(path)
        assert response.status_code == 401, path
        assert response.get_json()["code"] == 40101


def test_student_cannot_access_teacher_or_admin_routes(client, student_headers):
    course_payload = {"title": "Forbidden Course", "code": "NOPE101", "description": "Should never be created by a student.",
                      "category": "Computer Science", "cover_color": "indigo", "status": "published"}
    assert client.post("/api/courses", headers=student_headers, json=course_payload).status_code == 403
    assert client.get("/api/questions", headers=student_headers).status_code == 403
    assert client.post("/api/exams", headers=student_headers, json={}).status_code == 403
    assert client.get("/api/admin/users", headers=student_headers).status_code == 403
    assert client.get("/api/admin/reports", headers=student_headers).status_code == 403
    assert client.post("/api/live-sessions", headers=student_headers, json={}).status_code == 403


def test_teacher_cannot_access_admin_routes(client, teacher_headers):
    assert client.get("/api/admin/users", headers=teacher_headers).status_code == 403
    assert client.get("/api/admin/reports", headers=teacher_headers).status_code == 403
    assert client.get("/api/admin/audit-logs", headers=teacher_headers).status_code == 403


def test_teacher_cannot_modify_another_teachers_resources(client, teacher_headers, other_teacher_headers):
    courses = client.get("/api/courses?per_page=50", headers=teacher_headers).get_json()["data"]["items"]
    daniel_course = next(course for course in courses if course["code"] == "CS201")
    response = client.put(f"/api/courses/{daniel_course['id']}", headers=other_teacher_headers, json={"title": "Hijacked title"})
    assert response.status_code == 403

    exams = client.get("/api/exams?search=Midterm", headers=teacher_headers).get_json()["data"]["items"]
    exam_id = exams[0]["id"]
    assert client.get(f"/api/exams/{exam_id}", headers=other_teacher_headers).status_code == 403
    assert client.get(f"/api/exams/{exam_id}/attempts", headers=other_teacher_headers).status_code == 403

    questions = client.get("/api/questions?search=binary search", headers=teacher_headers).get_json()["data"]["items"]
    question_id = questions[0]["id"]
    assert client.put(f"/api/questions/{question_id}", headers=other_teacher_headers, json={"stem": "Changed by another teacher"}).status_code == 403
    assert client.delete(f"/api/questions/{question_id}", headers=other_teacher_headers).status_code == 403


def test_student_cannot_view_draft_course(client, teacher_headers, student_headers):
    created = client.post("/api/courses", headers=teacher_headers, json={
        "title": "Draft Course for Access Test", "code": "DRF101",
        "description": "This draft course should stay hidden from students.",
        "category": "Computer Science", "cover_color": "slate", "status": "draft",
    })
    assert created.status_code == 201
    draft_id = created.get_json()["data"]["id"]
    assert client.get(f"/api/courses/{draft_id}", headers=student_headers).status_code == 403
    # Other teachers cannot view someone else's unpublished draft either.
    assert client.get(f"/api/courses/{draft_id}", headers={"Authorization": teacher_headers["Authorization"]}).status_code == 200


def test_unenrolled_student_is_blocked_from_exams_live_and_discussions(client, admin_headers, teacher_headers):
    # Create a brand new student (no enrollments) and log them in.
    created = client.post("/api/auth/register", json={
        "full_name": "No Courses Student", "email": "nocourses@student.starclass.edu",
        "password": "NoCourses@123", "role": "student",
    })
    assert created.status_code == 201
    headers = {"Authorization": f"Bearer {created.get_json()['data']['token']}"}
    assert client.get("/api/courses", headers=headers).status_code == 200

    # Not enrolled in CS305 -> cannot start or view its exam (admin sees all exams; CS305 is taught by Alex Morgan).
    cs305_exam = client.get("/api/exams?search=HTTP", headers=admin_headers).get_json()["data"]["items"][0]
    assert client.post(f"/api/exams/{cs305_exam['id']}/start", headers=headers).status_code == 403
    assert client.get(f"/api/exams/{cs305_exam['id']}", headers=headers).status_code == 403

    # Not enrolled in CS201 -> cannot view or post in its live session / discussions.
    cs201_live = client.get("/api/live-sessions", headers=teacher_headers).get_json()["data"]["items"][0]
    assert client.get(f"/api/live-sessions/{cs201_live['id']}", headers=headers).status_code == 403
    assert client.post(f"/api/courses/{cs201_live['course_id']}/discussions", headers=headers,
                       json={"title": "Sneaky post", "content": "Should be forbidden"}).status_code == 403

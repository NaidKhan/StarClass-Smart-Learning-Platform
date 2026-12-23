"""API tests: public overview, dashboards, notifications and metadata."""


def test_health_and_public_overview_without_auth(client):
    health = client.get("/api/health")
    assert health.status_code == 200 and health.get_json()["data"]["status"] == "ok"

    overview = client.get("/api/public/overview")
    assert overview.status_code == 200
    data = overview.get_json()["data"]
    assert data["stats"]["students"] == 40
    assert data["stats"]["teachers"] == 6
    assert data["stats"]["courses"] == 12
    assert data["stats"]["exams"] == 28
    assert data["stats"]["live_now"] == 3
    assert len(data["featured_courses"]) == 6
    assert all(course["status"] == "published" for course in data["featured_courses"])
    assert len(data["categories"]) >= 5


def test_student_dashboard(client, student_headers):
    data = client.get("/api/dashboard", headers=student_headers).get_json()["data"]
    stats = data["stats"]
    assert stats["enrolled_courses"] == 7  # CS201, DS210, MA110, LANG101, SWE301, DL310, CS101
    assert stats["pending_exams"] == 14
    assert stats["completed_exams"] == 3
    assert stats["live_now"] == 3
    assert len(data["enrolled_courses"]) == 7
    assert all("progress" in course for course in data["enrolled_courses"])
    assert len(data["upcoming_exams"]) == 5
    assert len(data["live_sessions"]) >= 3
    assert len(data["recent_results"]) == 3
    assert len(data["recent_announcements"]) >= 1
    assert data["recent_results"][0]["status"] in ("submitted", "graded")


def test_teacher_dashboard(client, teacher_headers):
    data = client.get("/api/dashboard", headers=teacher_headers).get_json()["data"]
    stats = data["stats"]
    assert stats["courses"] == 3
    assert stats["students"] == 40
    assert stats["questions"] == 17  # CS201 (10) + SWE301 (7) questions belong to Daniel
    assert stats["pending_grading"] == 2
    assert len(data["course_performance"]) == 3
    assert len(data["enrollments_chart"]) == 3
    assert len(data["pending_attempts"]) == 2
    assert all(item["status"] == "submitted" for item in data["pending_attempts"])
    assert len(data["recent_attempts"]) >= 4
    assert any(session["status"] == "live" for session in data["live_sessions"])


def test_admin_dashboard(client, admin_headers):
    data = client.get("/api/dashboard", headers=admin_headers).get_json()["data"]
    stats = data["stats"]
    assert stats["total_users"] == 47
    assert (stats["students"], stats["teachers"], stats["admins"]) == (40, 6, 1)
    assert stats["courses"] == 13 and stats["published_courses"] == 12
    assert stats["exams"] == 29 and stats["questions"] == 85
    assert stats["enrollments"] == 219
    assert stats["pending_grading"] == 5
    assert stats["live_now"] == 3
    assert sum(item["value"] for item in data["users_by_role"]) == 47
    assert len(data["enrollments_by_course"]) == 6
    assert len(data["recent_users"]) == 6
    assert len(data["recent_logs"]) >= 5
    assert data["enrollments_by_course"][0]["code"] == "CS201"


def test_notifications_for_every_role(client, student_headers, teacher_headers, admin_headers):
    for headers, expected_type in [(student_headers, "live"), (teacher_headers, "grading"), (admin_headers, "system")]:
        response = client.get("/api/notifications", headers=headers)
        assert response.status_code == 200
        data = response.get_json()["data"]
        assert data["unread_count"] == len(data["items"])
        assert 0 < len(data["items"]) <= 30
        assert any(item["type"] == expected_type for item in data["items"])
        assert all(item["title"] and item["link"] for item in data["items"])


def test_meta_endpoint(client, student_headers, admin_headers):
    assert client.get("/api/meta").status_code == 401
    student_meta = client.get("/api/meta", headers=student_headers).get_json()["data"]
    assert len(student_meta["question_types"]) == 4
    assert student_meta["teachers"] == []
    admin_meta = client.get("/api/meta", headers=admin_headers).get_json()["data"]
    assert len(admin_meta["teachers"]) == 7  # 6 teachers + 1 admin can be assigned as course instructor
    assert "cover_colors" in admin_meta and "categories" in admin_meta

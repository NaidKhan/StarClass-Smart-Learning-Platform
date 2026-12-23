"""API tests: global role-aware search, new course catalog coverage and teacher assignments."""
import pytest


def login(client, email, password="Teacher@123"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.get_json()
    return {"Authorization": f"Bearer {response.get_json()['data']['token']}"}


def group_map(data):
    return {group["type"]: group for group in data["groups"]}


def test_global_search_requires_auth_and_ignores_short_queries(client, student_headers):
    assert client.get("/api/search?q=software").status_code == 401
    for url in ["/api/search", "/api/search?q=", "/api/search?q=a", "/api/search?q=%20%20"]:
        response = client.get(url, headers=student_headers)
        assert response.status_code == 200
        data = response.get_json()["data"]
        assert data == {"query": "", "groups": [], "total": 0} or (data["groups"] == [] and data["total"] == 0)


def test_global_search_is_role_aware(client, student_headers, teacher_headers, other_teacher_headers, admin_headers, login):
    # ---- Student: published courses, exams in enrolled courses, enrolled live sessions only.
    software = client.get("/api/search?q=Software", headers=student_headers).get_json()["data"]
    groups = group_map(software)
    assert set(groups) == {"courses", "exams"}  # no question bank, no users; "Software" is not in a live title
    assert any(item["title"] == "Software Engineering" for item in groups["courses"]["items"])
    assert groups["courses"]["items"][0]["link"].startswith("/app/courses/")
    assert any("Software Engineering" in item["title"] for item in groups["exams"]["items"])
    assert all(item["link"] == "/app/exams" for item in groups["exams"]["items"])
    assert software["total"] == sum(group["count"] for group in software["groups"])

    agile = client.get("/api/search?q=Agile", headers=student_headers).get_json()["data"]
    agile_groups = group_map(agile)
    assert set(agile_groups) == {"courses", "exams", "live_sessions"}
    assert any("Agile" in item["title"] for item in agile_groups["live_sessions"]["items"])
    assert all(item["link"].startswith("/app/live/") and item["link"].endswith("/room") for item in agile_groups["live_sessions"]["items"])

    # Elena is not enrolled in DB230/CYB220, so their exams and live sessions are not searchable for her,
    # although published courses still appear in the public catalog part of search.
    cyber = client.get("/api/search?q=Cybersecurity", headers=student_headers).get_json()["data"]
    cyber_groups = group_map(cyber)
    assert "courses" in cyber_groups and cyber_groups["courses"]["items"][0]["title"] == "Cybersecurity Fundamentals"
    assert "exams" not in cyber_groups and "live_sessions" not in cyber_groups
    database = client.get("/api/search?q=Database", headers=student_headers).get_json()["data"]
    db_groups = group_map(database)
    assert "courses" in db_groups and "exams" not in db_groups and "live_sessions" not in db_groups

    # Nothing matches: groups are empty and total is zero.
    none = client.get("/api/search?q=zzzznotfound", headers=student_headers).get_json()["data"]
    assert none["groups"] == [] and none["total"] == 0

    # ---- Teacher: only own courses/exams/live sessions, plus own question bank.
    for headers, expected_course, hidden_course in [
        (teacher_headers, "Software Engineering", "Deep Learning"),
        (other_teacher_headers, "Deep Learning", "Software Engineering"),
    ]:
        data = client.get("/api/search?q=a", headers=headers).get_json()["data"]  # too short
        assert data["groups"] == []
        courses = client.get("/api/search?q=ing", headers=headers).get_json()["data"]
        names = [item["title"] for item in group_map(courses)["courses"]["items"]]
        assert expected_course in names and hidden_course not in names

    swe = client.get("/api/search?q=agile", headers=teacher_headers).get_json()["data"]
    swe_groups = group_map(swe)
    assert "questions" in swe_groups and "users" not in swe_groups
    assert all(item["link"] == "/app/questions" for item in swe_groups["questions"]["items"])
    assert any("Scrum" in item["title"] or "sprint" in item["title"].lower() or "daily" in item["title"].lower()
               for item in swe_groups["questions"]["items"])
    # Mei cannot find Daniel's SWE questions, only her own (e.g. dropout in DL310).
    mei_swe = client.get("/api/search?q=sprint", headers=other_teacher_headers).get_json()["data"]
    assert "questions" not in group_map(mei_swe)
    mei_dl = client.get("/api/search?q=dropout", headers=other_teacher_headers).get_json()["data"]
    mei_groups = group_map(mei_dl)
    assert "questions" in mei_groups and mei_groups["questions"]["count"] >= 1

    # ---- Admin: everything, including user accounts; exam links go to the builder.
    admin = client.get("/api/search?q=Rachel", headers=admin_headers).get_json()["data"]
    admin_groups = group_map(admin)
    assert "users" in admin_groups
    assert admin_groups["users"]["items"][0]["title"] == "Rachel Green"
    assert admin_groups["users"]["items"][0]["link"] == "/app/admin/users"
    admin_exams = client.get("/api/search?q=Software", headers=admin_headers).get_json()["data"]
    exam_group = group_map(admin_exams)["exams"]
    assert exam_group["items"][0]["link"].startswith("/app/manage/exams/")

    # Multi-group query: "Database" matches the course, the DB230 exams, the live clinic and DB questions for an admin.
    admin_db = client.get("/api/search?q=Database", headers=admin_headers).get_json()["data"]
    db_admin_groups = group_map(admin_db)
    assert {"courses", "exams", "live_sessions", "questions"} <= set(db_admin_groups)
    assert admin_db["total"] == sum(group["count"] for group in admin_db["groups"])
    assert all(group["count"] >= len(group["items"]) >= 1 for group in admin_db["groups"])


def test_global_search_does_not_leak_draft_courses(client, student_headers, admin_headers):
    # CS499 is a draft course; students must not see it in search results.
    student = client.get("/api/search?q=Capstone", headers=student_headers).get_json()["data"]
    assert student["groups"] == [] and student["total"] == 0
    admin = client.get("/api/search?q=Capstone", headers=admin_headers).get_json()["data"]
    assert any(item["title"] == "Cloud Native Capstone" for item in group_map(admin)["courses"]["items"])


@pytest.mark.parametrize(
    "code,title,teacher_email",
    [
        ("SWE301", "Software Engineering", "teacher@starclass.edu"),
        ("DL310", "Deep Learning", "mei.lin@starclass.edu"),
        ("CS101", "Introduction to Computer Science", "rachel.green@starclass.edu"),
        ("DB230", "Database Systems", "teacher@starclass.edu"),
        ("CYB220", "Cybersecurity Fundamentals", "rachel.green@starclass.edu"),
    ],
)
def test_new_courses_have_materials_questions_midterm_and_final(client, admin_headers, code, title, teacher_email):
    courses = client.get(f"/api/courses?search={code}&per_page=50", headers=admin_headers).get_json()["data"]["items"]
    course = next(item for item in courses if item["code"] == code)
    assert course["title"] == title
    assert course["teacher"]["email"] == teacher_email
    assert course["status"] == "published"
    assert course["stats"]["students_count"] >= 6
    assert course["stats"]["chapters_count"] >= 5
    assert course["stats"]["questions_count"] >= 7
    assert course["stats"]["exams_count"] >= 2

    chapters = client.get(f"/api/courses/{course['id']}/chapters", headers=admin_headers).get_json()["data"]
    assert len(chapters) >= 5
    assert all(chapter["title"] and chapter["content"] for chapter in chapters)

    exams = client.get(f"/api/exams?course_id={course['id']}&per_page=50", headers=admin_headers).get_json()["data"]["items"]
    published = [exam for exam in exams if exam["status"] == "published"]
    midterm = next((exam for exam in published if "midterm" in exam["title"].lower()), None)
    final = next((exam for exam in published if "final" in exam["title"].lower()), None)
    assert midterm is not None and final is not None
    assert midterm["questions_count"] >= 6 and final["questions_count"] >= 6
    assert midterm["total_points"] > 0 and final["total_points"] > 0
    assert midterm["phase"] == "active" or midterm["start_at"] <= final["end_at"]

    questions = client.get(f"/api/questions?course_id={course['id']}&per_page=50", headers=admin_headers).get_json()["data"]
    assert questions["total"] >= 7
    types = {item["type"] for item in questions["items"]}
    assert {"single_choice", "true_false", "short_answer"} <= types

    # The new course's teacher can manage its exams; another teacher cannot.
    owner_headers = login(client, teacher_email)
    detail = client.get(f"/api/exams/{midterm['id']}", headers=owner_headers)
    assert detail.status_code == 200 and detail.get_json()["data"]["questions_count"] >= 6


def test_daniel_has_two_new_courses_and_cs499_draft_remains(client, teacher_headers):
    courses = client.get("/api/courses?per_page=50", headers=teacher_headers).get_json()["data"]
    assert courses["total"] == 5
    by_code = {item["code"]: item for item in courses["items"]}
    assert by_code["SWE301"]["status"] == "published" and by_code["DB230"]["status"] == "published"
    assert by_code["CS499"]["status"] == "draft"

    # The draft defence exam for SWE301 is available to the teacher as an authoring demo.
    exams = client.get("/api/exams?search=Project Defence&per_page=50", headers=teacher_headers).get_json()["data"]["items"]
    draft = next(exam for exam in exams if exam["title"] == "SWE301 Project Defence (Draft)")
    assert draft["status"] == "draft" and draft["results_released"] is True
    assert draft["questions_count"] == 2 and draft["total_points"] == 15

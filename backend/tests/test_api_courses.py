"""API tests: course CRUD, search/filter, enrollment, chapters, announcements, discussions."""
import uuid


def find_course(client, headers, code):
    response = client.get(f"/api/courses?search={code}&per_page=50", headers=headers)
    assert response.status_code == 200
    return next(item for item in response.get_json()["data"]["items"] if item["code"] == code)


def test_course_list_is_role_aware_and_filterable(client, student_headers, admin_headers, teacher_headers):
    student_list = client.get("/api/courses?per_page=50", headers=student_headers).get_json()["data"]
    assert student_list["total"] == 12
    assert all(item["status"] == "published" for item in student_list["items"])
    assert all(item["code"] != "CS499" for item in student_list["items"])  # draft hidden from students
    assert {"SWE301", "DL310", "CS101", "DB230", "CYB220"} <= {item["code"] for item in student_list["items"]}

    admin_list = client.get("/api/courses?per_page=50", headers=admin_headers).get_json()["data"]
    assert admin_list["total"] == 13
    assert any(item["code"] == "CS499" for item in admin_list["items"])

    teacher_list = client.get("/api/courses?per_page=50", headers=teacher_headers).get_json()["data"]
    assert teacher_list["total"] == 3  # Daniel owns CS201, CS499 and SWE301 (CS305 & DB230 moved to new teacher Alex Morgan)
    assert {item["code"] for item in teacher_list["items"]} == {"CS201", "CS499", "SWE301"}

    search = client.get("/api/courses?search=Python", headers=student_headers).get_json()["data"]
    assert any(item["code"] == "DS210" for item in search["items"])
    math = client.get("/api/courses?category=Mathematics", headers=student_headers).get_json()["data"]
    assert math["total"] == 1 and math["items"][0]["code"] == "MA110"
    assert client.get("/api/courses?category=Unknown", headers=student_headers).status_code == 400


def test_course_detail_and_enrollment_flow(client, student_headers):
    cs201 = find_course(client, student_headers, "CS201")
    assert cs201["is_enrolled"] is True
    detail = client.get(f"/api/courses/{cs201['id']}", headers=student_headers).get_json()["data"]
    assert detail["can_participate"] is True
    assert len(detail["chapters"]) == 6
    assert len(detail["announcements"]) == 3
    assert len(detail["exams"]) >= 2
    assert all("correct_answer" not in str(exam.get("questions", [])) for exam in detail["exams"])

    ai220 = find_course(client, student_headers, "AI220")
    assert ai220["is_enrolled"] is False
    before = ai220["stats"]["students_count"]
    enroll = client.post(f"/api/courses/{ai220['id']}/enroll", headers=student_headers)
    assert enroll.status_code == 201
    assert enroll.get_json()["data"]["is_enrolled"] is True
    assert enroll.get_json()["data"]["stats"]["students_count"] == before + 1
    assert client.post(f"/api/courses/{ai220['id']}/enroll", headers=student_headers).status_code == 409

    enrolled = client.get("/api/courses?enrolled=1&per_page=50", headers=student_headers).get_json()["data"]
    assert any(item["code"] == "AI220" for item in enrolled["items"])
    assert all("progress" in item for item in enrolled["items"])

    leave = client.delete(f"/api/courses/{ai220['id']}/enroll", headers=student_headers)
    assert leave.status_code == 200
    assert client.delete(f"/api/courses/{ai220['id']}/enroll", headers=student_headers).status_code == 404


def test_teacher_course_crud_and_validation(client, teacher_headers, admin_headers):
    payload = {
        "title": "API Testing Fundamentals", "code": "TST101",
        "description": "A hands-on course about designing, testing and documenting reliable REST APIs.",
        "category": "Computer Science", "cover_color": "teal", "status": "draft",
    }
    created = client.post("/api/courses", headers=teacher_headers, json=payload)
    assert created.status_code == 201
    course = created.get_json()["data"]
    course_id = course["id"]
    assert course["teacher"]["email"] == "teacher@starclass.edu"
    assert course["status"] == "draft"

    duplicate = client.post("/api/courses", headers=teacher_headers, json={**payload, "title": "Another title"})
    assert duplicate.status_code == 409
    assert client.post("/api/courses", headers=teacher_headers, json={**payload, "code": "bad code!", "title": "New"}).status_code == 400
    assert client.post("/api/courses", headers=teacher_headers, json={**payload, "code": "TST102", "category": "Cooking"}).status_code == 400
    assert client.post("/api/courses", headers=teacher_headers, json={**payload, "code": "TST103", "description": "short"}).status_code == 400

    updated = client.put(f"/api/courses/{course_id}", headers=teacher_headers,
                         json={"title": "API Testing & Quality", "status": "published", "cover_color": "rose"})
    assert updated.status_code == 200
    assert updated.get_json()["data"]["title"] == "API Testing & Quality"
    assert updated.get_json()["data"]["status"] == "published"

    admin_created = client.post("/api/courses", headers=admin_headers, json={
        **payload, "code": "ADM101", "title": "Admin Created Course", "teacher_id": 3, "status": "published",
    })
    assert admin_created.status_code == 201
    assert admin_created.get_json()["data"]["teacher"]["email"] == "mei.lin@starclass.edu"
    assert client.post("/api/courses", headers=admin_headers, json={**payload, "code": "ADM102", "title": "No Teacher"}).status_code == 400

    assert client.delete(f"/api/courses/{course_id}", headers=teacher_headers).status_code == 200
    assert client.get(f"/api/courses/{course_id}", headers=admin_headers).status_code == 404


def test_chapters_and_announcements_crud(client, teacher_headers, student_headers):
    cs201 = find_course(client, student_headers, "CS201")
    course_id = cs201["id"]

    bad = client.post(f"/api/courses/{course_id}/chapters", headers=teacher_headers,
                      json={"title": "Bad resource", "resource_url": "javascript:alert(1)"})
    assert bad.status_code == 400
    chapter = client.post(f"/api/courses/{course_id}/chapters", headers=teacher_headers, json={
        "title": "Week 7 · Dynamic Programming", "content": "Memoisation, tabulation and classic DP patterns.",
        "resource_url": "https://visualgo.net/en/recursion", "order_index": 10,
    })
    assert chapter.status_code == 201
    chapter_id = chapter.get_json()["data"]["id"]
    assert client.put(f"/api/chapters/{chapter_id}", headers=student_headers, json={"title": "Nope"}).status_code == 403
    updated = client.put(f"/api/chapters/{chapter_id}", headers=teacher_headers, json={"title": "Week 7 · DP Patterns"})
    assert updated.status_code == 200 and updated.get_json()["data"]["title"] == "Week 7 · DP Patterns"
    chapters = client.get(f"/api/courses/{course_id}/chapters", headers=student_headers).get_json()["data"]
    assert any(item["id"] == chapter_id for item in chapters)
    assert client.delete(f"/api/chapters/{chapter_id}", headers=student_headers).status_code == 403
    assert client.delete(f"/api/chapters/{chapter_id}", headers=teacher_headers).status_code == 200

    ann = client.post(f"/api/courses/{course_id}/announcements", headers=teacher_headers,
                      json={"title": "Room change for Friday", "content": "Friday's lecture moves to Room 302."})
    assert ann.status_code == 201
    ann_id = ann.get_json()["data"]["id"]
    assert client.post(f"/api/courses/{course_id}/announcements", headers=student_headers,
                       json={"title": "Student announcement", "content": "Not allowed"}).status_code == 403
    updated_ann = client.put(f"/api/announcements/{ann_id}", headers=teacher_headers,
                             json={"title": "Room change for Friday (updated)", "content": "Now in Room 305."})
    assert updated_ann.status_code == 200
    anns = client.get(f"/api/courses/{course_id}/announcements", headers=student_headers).get_json()["data"]
    assert any(item["id"] == ann_id and item["title"].endswith("(updated)") for item in anns)
    assert client.delete(f"/api/announcements/{ann_id}", headers=teacher_headers).status_code == 200


def test_discussions_and_replies_permissions(client, student_headers, other_student_headers, teacher_headers):
    cs201 = find_course(client, student_headers, "CS201")
    course_id = cs201["id"]
    created = client.post(f"/api/courses/{course_id}/discussions", headers=student_headers, json={
        "title": "Study tips for graph traversal?", "content": "How do you decide between BFS and DFS in an interview?",
    })
    assert created.status_code == 201
    disc_id = created.get_json()["data"]["id"]

    reply = client.post(f"/api/discussions/{disc_id}/replies", headers=other_student_headers,
                        json={"content": "BFS for shortest paths in unweighted graphs, DFS for connectivity and cycles."})
    assert reply.status_code == 201
    replies = reply.get_json()["data"]["replies"]
    assert len(replies) == 1
    reply_id = replies[0]["id"]

    # Another student cannot delete someone else's discussion or reply.
    assert client.delete(f"/api/discussions/{disc_id}", headers=other_student_headers).status_code == 403
    assert client.delete(f"/api/discussion-replies/{reply_id}", headers=student_headers).status_code == 403
    # Author can delete their own reply.
    assert client.delete(f"/api/discussion-replies/{reply_id}", headers=other_student_headers).status_code == 200
    # Course teacher (moderator) can delete the discussion.
    assert client.delete(f"/api/discussions/{disc_id}", headers=teacher_headers).status_code == 200


def test_student_cannot_enroll_in_unpublished_course(client, teacher_headers, student_headers):
    code = "DRF" + uuid.uuid4().hex[:3].upper()
    created = client.post("/api/courses", headers=teacher_headers, json={
        "title": "Unpublished Draft", "code": code,
        "description": "Draft courses cannot be joined by students yet.",
        "category": "General", "cover_color": "slate", "status": "draft",
    }).get_json()["data"]
    assert client.post(f"/api/courses/{created['id']}/enroll", headers=student_headers).status_code == 400

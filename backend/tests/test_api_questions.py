"""API tests: question bank CRUD, validation, filters and usage safeguards."""
import pytest


def find_course(client, headers, code):
    items = client.get(f"/api/courses?search={code}&per_page=50", headers=headers).get_json()["data"]["items"]
    return next(item for item in items if item["code"] == code)


def single_payload(course_id, **overrides):
    payload = {
        "course_id": course_id, "type": "single_choice", "difficulty": "medium",
        "stem": "Which HTTP status code means the resource was not found?",
        "options": [
            {"key": "A", "text": "200", "is_correct": False},
            {"key": "B", "text": "404", "is_correct": True},
            {"key": "C", "text": "500", "is_correct": False},
            {"key": "D", "text": "301", "is_correct": False},
        ],
        "explanation": "404 Not Found indicates that the server cannot find the requested resource.",
    }
    payload.update(overrides)
    return payload


def test_question_list_search_and_filters(client, teacher_headers, other_teacher_headers, login):
    listing = client.get("/api/questions?per_page=50", headers=teacher_headers).get_json()["data"]
    assert listing["total"] == 17  # 10 CS201 + 7 SWE301 questions belong to Daniel
    assert all("correct_answer" in item for item in listing["items"])

    # CS305 and DB230 are taught by new teacher Alex Morgan, who sees all 14 questions.
    alex_headers = login("alex.morgan@starclass.edu", "Teacher@123")
    alex_questions = client.get("/api/questions?per_page=50", headers=alex_headers).get_json()["data"]
    assert alex_questions["total"] == 14
    filtered = client.get("/api/questions?course_id=2&type=multiple_choice&per_page=50", headers=alex_headers).get_json()["data"]
    assert filtered["total"] >= 1
    assert all(item["type"] == "multiple_choice" and item["course"]["code"] == "CS305" for item in filtered["items"])

    hard = client.get("/api/questions?difficulty=hard&per_page=50", headers=teacher_headers).get_json()["data"]
    assert hard["total"] >= 2 and all(item["difficulty"] == "hard" for item in hard["items"])

    search = client.get("/api/questions?search=binary search", headers=teacher_headers).get_json()["data"]
    assert search["total"] >= 1 and "binary search" in search["items"][0]["stem"].lower()

    other = client.get("/api/questions?per_page=50", headers=other_teacher_headers).get_json()["data"]
    assert other["total"] == 21  # Mei Lin owns DS210 (7) + AI220 (7) + DL310 (7)
    assert client.get("/api/questions?type=essay", headers=teacher_headers).status_code == 400
    assert client.get("/api/questions?course_id=abc", headers=teacher_headers).status_code == 400


def test_question_create_update_and_delete(client, teacher_headers, admin_headers):
    course = find_course(client, teacher_headers, "CS201")
    created = client.post("/api/questions", headers=teacher_headers, json=single_payload(course["id"]))
    assert created.status_code == 201
    question = created.get_json()["data"]
    question_id = question["id"]
    assert question["correct_answer"] == "B"
    assert question["usage_count"] == 0
    assert any(option["key"] == "B" and option["is_correct"] for option in question["options"])

    # Update to a multiple-choice question (allowed while unused in exams).
    update = single_payload(course["id"], type="multiple_choice", stem="Which status codes indicate a client error?",
                            options=[
                                {"key": "A", "text": "400 Bad Request", "is_correct": True},
                                {"key": "B", "text": "401 Unauthorized", "is_correct": True},
                                {"key": "C", "text": "404 Not Found", "is_correct": True},
                                {"key": "D", "text": "200 OK", "is_correct": False},
                            ])
    updated = client.put(f"/api/questions/{question_id}", headers=teacher_headers, json=update)
    assert updated.status_code == 200
    data = updated.get_json()["data"]
    assert data["type"] == "multiple_choice"
    assert data["correct_answer"] == "A,B,C"
    assert len(data["options"]) == 4

    # Admin can manage any question.
    admin_view = client.get(f"/api/questions/{question_id}", headers=admin_headers)
    assert admin_view.status_code == 200

    deleted = client.delete(f"/api/questions/{question_id}", headers=teacher_headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/questions/{question_id}", headers=teacher_headers).status_code == 404


def test_question_validation_errors(client, teacher_headers, other_teacher_headers):
    course = find_course(client, teacher_headers, "CS201")
    two_correct = single_payload(course["id"], options=[
        {"key": "A", "text": "One", "is_correct": True},
        {"key": "B", "text": "Two", "is_correct": True},
    ])
    assert client.post("/api/questions", headers=teacher_headers, json=two_correct).status_code == 400

    no_correct = single_payload(course["id"], type="multiple_choice", options=[
        {"key": "A", "text": "One", "is_correct": False},
        {"key": "B", "text": "Two", "is_correct": False},
    ])
    assert client.post("/api/questions", headers=teacher_headers, json=no_correct).status_code == 400

    one_option = single_payload(course["id"], options=[{"key": "A", "text": "Only", "is_correct": True}])
    assert client.post("/api/questions", headers=teacher_headers, json=one_option).status_code == 400

    duplicate_keys = single_payload(course["id"], options=[
        {"key": "A", "text": "One", "is_correct": True},
        {"key": "A", "text": "Two", "is_correct": False},
    ])
    assert client.post("/api/questions", headers=teacher_headers, json=duplicate_keys).status_code == 400

    bad_true_false = single_payload(course["id"], type="true_false", correct_answer="maybe")
    assert client.post("/api/questions", headers=teacher_headers, json=bad_true_false).status_code == 400

    blank_stem = single_payload(course["id"], stem="   ")
    assert client.post("/api/questions", headers=teacher_headers, json=blank_stem).status_code == 400

    # Daniel cannot add a question to Mei Lin's DS210 course.
    other_course = find_course(client, other_teacher_headers, "DS210")
    assert client.post("/api/questions", headers=teacher_headers, json=single_payload(other_course["id"])).status_code == 403


def test_true_false_and_short_answer_creation(client, teacher_headers):
    course = find_course(client, teacher_headers, "CS201")
    tf = single_payload(course["id"], type="true_false", stem="A stack is a FIFO data structure.", correct_answer="false")
    created_tf = client.post("/api/questions", headers=teacher_headers, json=tf)
    assert created_tf.status_code == 201
    assert created_tf.get_json()["data"]["correct_answer"] == "false"
    assert created_tf.get_json()["data"]["options"] == []

    short = single_payload(course["id"], type="short_answer", stem="Define amortized time complexity.",
                           correct_answer="Amortized analysis averages the cost of operations over a worst-case sequence.")
    created_short = client.post("/api/questions", headers=teacher_headers, json=short)
    assert created_short.status_code == 201
    assert created_short.get_json()["data"]["correct_answer"].startswith("Amortized analysis")


def test_used_question_is_protected_but_editable(client, teacher_headers):
    course = find_course(client, teacher_headers, "CS201")
    used = client.get("/api/questions?search=binary search&per_page=10", headers=teacher_headers).get_json()["data"]["items"]
    question = next(item for item in used if item["course"]["code"] == "CS201")
    assert question["usage_count"] >= 1

    assert client.delete(f"/api/questions/{question['id']}", headers=teacher_headers).status_code == 409

    # Changing the type of a used question is blocked, but fixing a typo in the stem is allowed.
    type_change = single_payload(course["id"], type="short_answer", stem="Rewritten as a short answer",
                                 correct_answer="Reference")
    assert client.put(f"/api/questions/{question['id']}", headers=teacher_headers, json=type_change).status_code == 409

    fixed = single_payload(course["id"], type=question["type"], stem=question["stem"] + " (updated)", options=[
        {"key": opt["key"], "text": opt["text"], "is_correct": opt["is_correct"]} for opt in question["options"]
    ])
    response = client.put(f"/api/questions/{question['id']}", headers=teacher_headers, json=fixed)
    assert response.status_code == 200
    assert response.get_json()["data"]["stem"].endswith("(updated)")

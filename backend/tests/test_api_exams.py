"""API tests: exam authoring, delivery, submission, auto-grading, manual grading and access."""
from datetime import datetime, timedelta


def iso(hours):
    return (datetime.utcnow() + timedelta(hours=hours)).isoformat() + "Z"


def find_course(client, headers, code):
    items = client.get(f"/api/courses?search={code}&per_page=50", headers=headers).get_json()["data"]["items"]
    return next(item for item in items if item["code"] == code)


def find_exam(client, headers, search, title_part):
    items = client.get(f"/api/exams?per_page=50&search={search}", headers=headers).get_json()["data"]["items"]
    return next(item for item in items if title_part.lower() in item["title"].lower())


def exam_payload(course_id, title="New Exam", start_hours=24, end_hours=48, **extra):
    payload = {
        "course_id": course_id, "title": title, "description": "Test exam description.",
        "start_at": iso(start_hours), "end_at": iso(end_hours),
        "duration_minutes": 40, "pass_score": 60, "show_answers": True, "shuffle_questions": False,
    }
    payload.update(extra)
    return payload


def test_exam_authoring_lifecycle(client, teacher_headers, admin_headers):
    cs201 = find_course(client, teacher_headers, "CS201")
    cs305 = find_course(client, teacher_headers, "CS305")

    created = client.post("/api/exams", headers=teacher_headers, json=exam_payload(cs201["id"], "Temporary Algorithms Exam"))
    assert created.status_code == 201
    exam = created.get_json()["data"]
    exam_id = exam["id"]
    assert exam["status"] == "draft" and exam["total_points"] == 0 and exam["questions"] == []

    no_questions = client.post(f"/api/exams/{exam_id}/publish", headers=teacher_headers)
    assert no_questions.status_code == 400

    cs201_question = client.get(f"/api/questions?course_id={cs201['id']}&search=binary search", headers=teacher_headers).get_json()["data"]["items"][0]
    cs305_question = client.get(f"/api/questions?course_id={cs305['id']}&per_page=5", headers=teacher_headers).get_json()["data"]["items"][0]

    wrong_course = client.post(f"/api/exams/{exam_id}/questions", headers=teacher_headers,
                               json={"question_id": cs305_question["id"], "points": 5})
    assert wrong_course.status_code == 400

    added = client.post(f"/api/exams/{exam_id}/questions", headers=teacher_headers,
                        json={"question_id": cs201_question["id"], "points": 5})
    assert added.status_code == 201
    data = added.get_json()["data"]
    assert data["total_points"] == 5 and len(data["questions"]) == 1
    eq_id = data["questions"][0]["id"]
    assert client.post(f"/api/exams/{exam_id}/questions", headers=teacher_headers,
                       json={"question_id": cs201_question["id"], "points": 5}).status_code == 409

    updated_points = client.put(f"/api/exams/{exam_id}/questions/{eq_id}", headers=teacher_headers, json={"points": 8})
    assert updated_points.status_code == 200 and updated_points.get_json()["data"]["total_points"] == 8

    # Update the exam schedule/title while it is still a draft with no attempts.
    edited = client.put(f"/api/exams/{exam_id}", headers=teacher_headers,
                        json={"title": "Temporary Algorithms Exam (Revised)", "duration_minutes": 50, "pass_score": 65})
    assert edited.status_code == 200
    assert edited.get_json()["data"]["duration_minutes"] == 50

    published = client.post(f"/api/exams/{exam_id}/publish", headers=teacher_headers)
    assert published.status_code == 200 and published.get_json()["data"]["status"] == "published"
    closed = client.post(f"/api/exams/{exam_id}/close", headers=teacher_headers)
    assert closed.status_code == 200 and closed.get_json()["data"]["status"] == "closed"
    reopened = client.post(f"/api/exams/{exam_id}/publish", headers=teacher_headers)
    assert reopened.status_code == 200 and reopened.get_json()["data"]["status"] == "published"

    removed = client.delete(f"/api/exams/{exam_id}/questions/{cs201_question['id']}", headers=teacher_headers)
    assert removed.status_code == 200 and removed.get_json()["data"]["questions"] == []

    deleted = client.delete(f"/api/exams/{exam_id}", headers=teacher_headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/exams/{exam_id}", headers=teacher_headers).status_code == 404


def test_cannot_publish_exam_with_past_window(client, teacher_headers):
    cs201 = find_course(client, teacher_headers, "CS201")
    question = client.get(f"/api/questions?course_id={cs201['id']}&per_page=1", headers=teacher_headers).get_json()["data"]["items"][0]
    created = client.post("/api/exams", headers=teacher_headers,
                          json=exam_payload(cs201["id"], "Past Window Exam", start_hours=-48, end_hours=-24))
    exam_id = created.get_json()["data"]["id"]
    client.post(f"/api/exams/{exam_id}/questions", headers=teacher_headers, json={"question_id": question["id"], "points": 5})
    response = client.post(f"/api/exams/{exam_id}/publish", headers=teacher_headers)
    assert response.status_code == 400
    # Invalid schedule is rejected before creation.
    bad = client.post("/api/exams", headers=teacher_headers, json=exam_payload(cs201["id"], start_hours=10, end_hours=5))
    assert bad.status_code == 400


def test_exam_delivery_submission_and_manual_grading(client, teacher_headers, student_headers, other_student_headers, admin_headers):
    exam = find_exam(client, teacher_headers, "Midterm Exam", "Midterm Exam: Data Structures")
    exam_id = exam["id"]
    teacher_detail = client.get(f"/api/exams/{exam_id}", headers=teacher_headers).get_json()["data"]
    assert len(teacher_detail["questions"]) == 7 and teacher_detail["total_points"] == 45
    correct_answers = {item["question_id"]: item["question"]["correct_answer"] for item in teacher_detail["questions"]}

    # Student sees the active exam with no attempt yet.
    student_exam = client.get(f"/api/exams/{exam_id}", headers=student_headers).get_json()["data"]
    assert student_exam["phase"] == "active" and student_exam["my_attempt"] is None

    started = client.post(f"/api/exams/{exam_id}/start", headers=student_headers)
    assert started.status_code == 200
    payload = started.get_json()["data"]
    attempt_id = payload["attempt"]["id"]
    assert len(payload["questions"]) == 7
    assert "correct_answer" not in str(payload["questions"])
    assert "is_correct" not in str(payload["questions"])
    # Restarting while in progress resumes the same attempt.
    resumed = client.post(f"/api/exams/{exam_id}/start", headers=student_headers).get_json()["data"]
    assert resumed["attempt"]["id"] == attempt_id

    answers = [{"question_id": qid, "answer": answer} for qid, answer in correct_answers.items()]
    submitted = client.post(f"/api/exams/{exam_id}/submit", headers=student_headers,
                            json={"answers": answers, "tab_switch_count": 2})
    assert submitted.status_code == 200
    result = submitted.get_json()["data"]
    assert result["status"] == "submitted"
    assert result["objective_score"] == 35 and result["subjective_score"] == 0
    assert result["score"] == 35 and result["percentage"] == 77.8
    assert result["tab_switch_count"] == 2 and len(result["answers"]) == 7
    assert result["reveal_answers"] is True

    # A second submission is blocked, and the attempt cannot be started again.
    assert client.post(f"/api/exams/{exam_id}/submit", headers=student_headers, json={"answers": []}).status_code == 409
    assert client.post(f"/api/exams/{exam_id}/start", headers=student_headers).status_code == 409

    my_attempts = client.get("/api/attempts/my", headers=student_headers).get_json()["data"]
    assert any(item["id"] == attempt_id for item in my_attempts)

    own_attempt = client.get(f"/api/attempts/{attempt_id}", headers=student_headers)
    assert own_attempt.status_code == 200
    assert client.get(f"/api/attempts/{attempt_id}", headers=other_student_headers).status_code == 403
    assert client.get(f"/api/attempts/{attempt_id}", headers=admin_headers).status_code == 200

    # Teacher analytics include the new pending attempt.
    attempts_payload = client.get(f"/api/exams/{exam_id}/attempts", headers=teacher_headers).get_json()["data"]
    assert attempts_payload["analytics"]["pending_grading_count"] >= 3
    assert any(item["id"] == attempt_id for item in attempts_payload["attempts"])

    detail = client.get(f"/api/attempts/{attempt_id}", headers=teacher_headers).get_json()["data"]
    short_answer = next(row for row in detail["answers"] if row["type"] == "short_answer")

    # Invalid points are rejected.
    bad_grade = client.put(f"/api/attempts/{attempt_id}/grade", headers=teacher_headers,
                           json={"grades": [{"answer_id": short_answer["answer_id"], "points_awarded": 99, "teacher_feedback": "Too many"}]})
    assert bad_grade.status_code == 400
    # Grading an objective answer manually is rejected.
    objective_row = next(row for row in detail["answers"] if row["type"] == "single_choice")
    bad_objective = client.put(f"/api/attempts/{attempt_id}/grade", headers=teacher_headers,
                               json={"grades": [{"answer_id": objective_row["answer_id"], "points_awarded": 5}]})
    assert bad_objective.status_code == 400
    # Missing short answer rows are rejected.
    assert client.put(f"/api/attempts/{attempt_id}/grade", headers=teacher_headers, json={"grades": []}).status_code == 400

    graded = client.put(f"/api/attempts/{attempt_id}/grade", headers=teacher_headers, json={
        "grades": [{"answer_id": short_answer["answer_id"], "points_awarded": 9, "teacher_feedback": "Excellent explanation of circular reuse."}],
    })
    assert graded.status_code == 200
    graded_data = graded.get_json()["data"]
    assert graded_data["status"] == "graded"
    assert graded_data["score"] == 44 and graded_data["subjective_score"] == 9
    assert graded_data["percentage"] == 97.8 and graded_data["passed"] is True
    graded_short = next(row for row in graded_data["answers"] if row["type"] == "short_answer")
    assert graded_short["teacher_feedback"].startswith("Excellent")
    # 9 out of 10 is strong partial credit, but not full marks.
    assert graded_short["points_awarded"] == 9
    assert graded_short["is_correct"] is False

    # Once attempts exist the exam settings and questions are locked.
    assert client.put(f"/api/exams/{exam_id}", headers=teacher_headers, json={"title": "Changed title"}).status_code == 409
    assert client.delete(f"/api/exams/{exam_id}", headers=teacher_headers).status_code == 409
    assert client.post(f"/api/exams/{exam_id}/questions", headers=teacher_headers,
                       json={"question_id": 1, "points": 5}).status_code == 409

    # Students cannot call the manual grading endpoint.
    assert client.put(f"/api/attempts/{attempt_id}/grade", headers=other_student_headers,
                      json={"grades": [{"answer_id": short_answer["answer_id"], "points_awarded": 9}]}).status_code == 403


def test_student_cannot_start_exam_outside_its_window_or_enrollment(client, teacher_headers, student_headers, login):
    arjun_headers = login("arjun.patel@student.starclass.edu", "Student@123")
    upcoming = find_exam(client, arjun_headers, "Limits", "Limits & Derivatives")
    response = client.post(f"/api/exams/{upcoming['id']}/start", headers=arjun_headers)
    assert response.status_code == 409 and "not started" in response.get_json()["message"].lower()

    # Arjun is enrolled in DS210 but did not attempt the closed Python Basics Quiz.
    ended = find_exam(client, arjun_headers, "Python Basics", "Python Basics Quiz")
    response = client.post(f"/api/exams/{ended['id']}/start", headers=arjun_headers)
    assert response.status_code == 409 and "ended" in response.get_json()["message"].lower()

    # Elena is not enrolled in CS305, so she cannot start its HTTP test.
    cs305_exam = find_exam(client, teacher_headers, "HTTP", "HTTP & REST")
    assert client.post(f"/api/exams/{cs305_exam['id']}/start", headers=student_headers).status_code == 403
    assert client.get(f"/api/exams/{cs305_exam['id']}", headers=student_headers).status_code == 403


def test_hidden_answer_key_and_non_owner_teacher_access(client, login):
    teacher_headers = login("sophia.bennett@starclass.edu", "Teacher@123")
    omar_headers = login("omar.hassan@student.starclass.edu", "Student@123")
    daniel_headers = login("teacher@starclass.edu", "Teacher@123")

    exam = find_exam(client, teacher_headers, "Marketing Foundations", "Marketing Foundations Quiz")
    exam_id = exam["id"]
    assert exam["show_answers"] is False

    lesson = client.get(f"/api/exams/{exam_id}", headers=teacher_headers).get_json()["data"]
    correct_answers = {item["question_id"]: item["question"]["correct_answer"] for item in lesson["questions"]}
    short_question_id = next(item["question_id"] for item in lesson["questions"] if item["question"]["type"] == "short_answer")

    started = client.post(f"/api/exams/{exam_id}/start", headers=omar_headers)
    assert started.status_code == 200
    attempt_id = started.get_json()["data"]["attempt"]["id"]
    submitted = client.post(f"/api/exams/{exam_id}/submit", headers=omar_headers, json={
        "answers": [{"question_id": qid, "answer": answer} for qid, answer in correct_answers.items()],
        "tab_switch_count": 0,
    })
    assert submitted.status_code == 200
    submitted_data = submitted.get_json()["data"]
    assert submitted_data["reveal_answers"] is False
    assert all(row["correct_answer"] is None for row in submitted_data["answers"])
    assert all(row["is_correct"] is None for row in submitted_data["answers"])
    assert submitted_data["status"] == "submitted"

    # Another teacher cannot view or grade this attempt.
    assert client.get(f"/api/attempts/{attempt_id}", headers=daniel_headers).status_code == 403
    assert client.put(f"/api/attempts/{attempt_id}/grade", headers=daniel_headers,
                      json={"grades": [{"answer_id": 1, "points_awarded": 1}]}).status_code == 403

    detail = client.get(f"/api/attempts/{attempt_id}", headers=teacher_headers).get_json()["data"]
    short_answer = next(row for row in detail["answers"] if row["type"] == "short_answer")
    assert short_answer["question_id"] == short_question_id
    graded = client.put(f"/api/attempts/{attempt_id}/grade", headers=teacher_headers, json={
        "grades": [{"answer_id": short_answer["answer_id"], "points_awarded": 8, "teacher_feedback": "Good answer."}],
    })
    assert graded.status_code == 200
    assert graded.get_json()["data"]["score"] == 38

    # The student still sees the final score and feedback, but never the hidden answer key.
    final = client.get(f"/api/attempts/{attempt_id}", headers=omar_headers).get_json()["data"]
    assert final["status"] == "graded" and final["score"] == 38 and final["passed"] is True
    assert final["reveal_answers"] is False
    assert all(row["correct_answer"] is None for row in final["answers"])
    assert all(row["is_correct"] is None for row in final["answers"])
    feedback_row = next(row for row in final["answers"] if row["type"] == "short_answer")
    assert feedback_row["teacher_feedback"] == "Good answer."

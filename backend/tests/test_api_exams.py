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


def test_exam_authoring_lifecycle(client, teacher_headers, admin_headers, login):
    cs201 = find_course(client, teacher_headers, "CS201")
    alex_headers = login("alex.morgan@starclass.edu", "Teacher@123")
    cs305 = find_course(client, alex_headers, "CS305")

    created = client.post("/api/exams", headers=teacher_headers, json=exam_payload(cs201["id"], "Temporary Algorithms Exam"))
    assert created.status_code == 201
    exam = created.get_json()["data"]
    exam_id = exam["id"]
    assert exam["status"] == "draft" and exam["total_points"] == 0 and exam["questions"] == []
    assert exam["results_released"] is False  # new exams withhold results until the teacher releases them

    no_questions = client.post(f"/api/exams/{exam_id}/publish", headers=teacher_headers)
    assert no_questions.status_code == 400

    cs201_question = client.get(f"/api/questions?course_id={cs201['id']}&search=binary search", headers=teacher_headers).get_json()["data"]["items"][0]
    cs305_question = client.get(f"/api/questions?course_id={cs305['id']}&per_page=5", headers=alex_headers).get_json()["data"]["items"][0]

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
    assert result["tab_switch_count"] == 2
    # CS201 Midterm withholds results until the teacher releases them: the student gets no scores or answers yet.
    assert result["results_released"] is False
    assert result["objective_score"] is None and result["subjective_score"] is None
    assert result["score"] is None and result["percentage"] is None
    assert result["answers"] == []
    withheld = client.get(f"/api/attempts/{attempt_id}", headers=student_headers).get_json()["data"]
    assert withheld["score"] is None and withheld["answers"] == [] and withheld["results_released"] is False
    teacher_preview = client.get(f"/api/attempts/{attempt_id}", headers=teacher_headers).get_json()["data"]
    assert teacher_preview["objective_score"] == 35 and len(teacher_preview["answers"]) == 7

    # A student cannot release results; the owning teacher can.
    assert client.post(f"/api/exams/{exam_id}/release-results", headers=student_headers, json={"released": True}).status_code == 403
    assert client.post(f"/api/exams/{exam_id}/release-results", headers=other_student_headers, json={"released": True}).status_code == 403
    assert client.post(f"/api/exams/{exam_id}/release-results", headers=teacher_headers, json={"released": "yes"}).status_code == 400
    released = client.post(f"/api/exams/{exam_id}/release-results", headers=teacher_headers, json={"released": True})
    assert released.status_code == 200 and released.get_json()["data"]["results_released"] is True
    released_detail = client.get(f"/api/attempts/{attempt_id}", headers=student_headers).get_json()["data"]
    assert released_detail["status"] == "submitted"
    assert released_detail["objective_score"] == 35 and released_detail["subjective_score"] == 0
    assert released_detail["score"] == 35 and released_detail["percentage"] == 77.8
    assert released_detail["reveal_answers"] is True and len(released_detail["answers"]) == 7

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

    # Elena is not enrolled in CS305, so she cannot start its HTTP test (taught by new teacher Alex Morgan).
    alex_headers = login("alex.morgan@starclass.edu", "Teacher@123")
    cs305_exam = find_exam(client, alex_headers, "HTTP", "HTTP & REST")
    assert client.post(f"/api/exams/{cs305_exam['id']}/start", headers=student_headers).status_code == 403
    assert client.get(f"/api/exams/{cs305_exam['id']}", headers=student_headers).status_code == 403


def test_hidden_answer_key_and_non_owner_teacher_access(client, login):
    teacher_headers = login("sophia.bennett@starclass.edu", "Teacher@123")
    omar_headers = login("omar.hassan@student.starclass.edu", "Student@123")
    daniel_headers = login("teacher@starclass.edu", "Teacher@123")

    exam = find_exam(client, teacher_headers, "Marketing Foundations", "Marketing Foundations")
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

def test_autosave_resume_extend_and_force_submit(client, teacher_headers, other_teacher_headers, student_headers):
    exam = find_exam(client, teacher_headers, "Midterm Exam", "Midterm Exam: Data Structures")
    exam_id = exam["id"]
    teacher_detail = client.get(f"/api/exams/{exam_id}", headers=teacher_headers).get_json()["data"]
    questions = teacher_detail["questions"]
    objective = [item for item in questions if item["question"]["type"] != "short_answer"]
    short = next(item for item in questions if item["question"]["type"] == "short_answer")
    first, second = objective[0], objective[1]

    started = client.post(f"/api/exams/{exam_id}/start", headers=student_headers).get_json()["data"]
    attempt_id = started["attempt"]["id"]
    original_expiry = started["attempt"]["expires_at"]
    assert started["saved_answers"] == {}

    # Only students can autosave, and only after starting an exam.
    assert client.put(f"/api/exams/{exam_id}/autosave", headers=teacher_headers, json={"answers": []}).status_code == 403
    assert client.put(f"/api/exams/{exam_id}/autosave", headers=student_headers, json={"answers": "not-a-list"}).status_code == 400
    cs201_final = find_exam(client, teacher_headers, "Algorithms in Practice", "Final Exam: Algorithms in Practice")
    assert client.put(f"/api/exams/{cs201_final['id']}/autosave", headers=student_headers, json={"answers": []}).status_code == 400
    assert client.get(f"/api/exams/{exam_id}/attempt-state", headers=teacher_headers).status_code == 403

    draft_text = "Arrays give O(1) random access, while linked lists must be traversed from the head."
    payload = {"answers": [
        {"question_id": first["question_id"], "answer": first["question"]["correct_answer"]},
        {"question_id": second["question_id"], "answer": second["question"]["correct_answer"]},
        {"question_id": short["question_id"], "answer": draft_text},
    ], "tab_switch_count": 1}
    saved = client.put(f"/api/exams/{exam_id}/autosave", headers=student_headers, json=payload)
    assert saved.status_code == 200
    saved_data = saved.get_json()["data"]
    assert saved_data["saved_count"] == 3 and saved_data["tab_switch_count"] == 1 and saved_data["saved_at"]

    state = client.get(f"/api/exams/{exam_id}/attempt-state", headers=student_headers).get_json()["data"]
    assert state["attempt"]["id"] == attempt_id and state["attempt"]["status"] == "in_progress"
    assert state["saved_count"] == 3 and state["server_now"] and state["attempt"]["expires_at"] == original_expiry

    # Resuming the exam returns server-side saved answers (survives clearing local storage / switching device).
    resumed = client.post(f"/api/exams/{exam_id}/start", headers=student_headers).get_json()["data"]
    assert resumed["attempt"]["id"] == attempt_id
    assert len(resumed["saved_answers"]) == 3
    assert resumed["saved_answers"][str(short["question_id"])] == draft_text
    assert resumed["saved_answers"][str(first["question_id"])] == first["question"]["correct_answer"]

    # Teacher live monitor shows how many answers are saved and when the student was last active.
    monitor = client.get(f"/api/exams/{exam_id}/attempts", headers=teacher_headers).get_json()["data"]
    row = next(item for item in monitor["attempts"] if item["id"] == attempt_id)
    assert row["status"] == "in_progress" and row["answered_count"] == 3 and row["questions_count"] == 7
    assert row["last_activity_at"] is not None and row["expires_at"] == original_expiry

    # Extending time: owner teacher only, valid minutes, only while in progress.
    assert client.post(f"/api/attempts/{attempt_id}/extend", headers=student_headers, json={"minutes": 5}).status_code == 403
    assert client.post(f"/api/attempts/{attempt_id}/extend", headers=other_teacher_headers, json={"minutes": 5}).status_code == 403
    assert client.post(f"/api/attempts/{attempt_id}/extend", headers=teacher_headers, json={"minutes": 0}).status_code == 400
    assert client.post("/api/attempts/99999/extend", headers=teacher_headers, json={"minutes": 5}).status_code == 404
    extended = client.post(f"/api/attempts/{attempt_id}/extend", headers=teacher_headers, json={"minutes": 10})
    assert extended.status_code == 200
    extended_data = extended.get_json()["data"]
    assert extended_data["added_minutes"] == 10 and extended_data["expires_at"] > original_expiry
    state2 = client.get(f"/api/exams/{exam_id}/attempt-state", headers=student_headers).get_json()["data"]
    assert state2["attempt"]["expires_at"] == extended_data["expires_at"]

    # Force submit grades whatever is autosaved and closes the attempt for the student.
    assert client.post(f"/api/attempts/{attempt_id}/force-submit", headers=student_headers).status_code == 403
    assert client.post(f"/api/attempts/{attempt_id}/force-submit", headers=other_teacher_headers).status_code == 403
    assert client.post("/api/attempts/99999/force-submit", headers=teacher_headers).status_code == 404
    forced = client.post(f"/api/attempts/{attempt_id}/force-submit", headers=teacher_headers)
    assert forced.status_code == 200
    forced_data = forced.get_json()["data"]
    expected_objective = first["points"] + second["points"]
    assert forced_data["status"] == "submitted"
    assert forced_data["objective_score"] == expected_objective and forced_data["subjective_score"] == 0
    assert forced_data["submitted_at"] is not None
    short_row = next(item for item in forced_data["answers"] if item["type"] == "short_answer")
    assert short_row["student_answer"] == draft_text and short_row["graded"] is False
    assert len(forced_data["answers"]) == 7

    # Closed attempts reject every student/teacher mutation.
    assert client.post(f"/api/attempts/{attempt_id}/force-submit", headers=teacher_headers).status_code == 409
    assert client.post(f"/api/attempts/{attempt_id}/extend", headers=teacher_headers, json={"minutes": 5}).status_code == 409
    assert client.put(f"/api/exams/{exam_id}/autosave", headers=student_headers, json={"answers": []}).status_code == 409
    assert client.post(f"/api/exams/{exam_id}/submit", headers=student_headers, json={"answers": []}).status_code == 409
    final_state = client.get(f"/api/exams/{exam_id}/attempt-state", headers=student_headers).get_json()["data"]
    assert final_state["attempt"]["status"] == "submitted" and final_state["saved_count"] == 3

    # Still withheld until the teacher releases results.
    withheld = client.get(f"/api/attempts/{attempt_id}", headers=student_headers).get_json()["data"]
    assert withheld["score"] is None and withheld["answers"] == []
    assert client.post(f"/api/exams/{exam_id}/release-results", headers=teacher_headers, json={"released": True}).status_code == 200
    visible = client.get(f"/api/attempts/{attempt_id}", headers=student_headers).get_json()["data"]
    assert visible["score"] == expected_objective and len(visible["answers"]) == 7


def test_withheld_results_hide_scores_and_release_reveals_them(client, login, teacher_headers):
    daniel_headers = teacher_headers
    sofia_headers = login("sofia.garcia@student.starclass.edu", "Student@123")
    exam = find_exam(client, daniel_headers, "Midterm Exam", "Midterm Exam: Data Structures")
    exam_id = exam["id"]
    assert exam["results_released"] is False

    # Sofia already has a seeded attempt on this exam, submitted before results are released.
    my_attempts = client.get("/api/attempts/my", headers=sofia_headers).get_json()["data"]
    attempt = next(item for item in my_attempts if item["exam_id"] == exam_id)
    assert attempt["results_released"] is False
    assert attempt["score"] is None and attempt["percentage"] is None and attempt["objective_score"] is None
    detail = client.get(f"/api/attempts/{attempt['id']}", headers=sofia_headers).get_json()["data"]
    assert detail["score"] is None and detail["answers"] == [] and detail["reveal_answers"] is False
    card = client.get(f"/api/exams/{exam_id}", headers=sofia_headers).get_json()["data"]
    assert card["my_attempt"]["id"] == attempt["id"] and card["my_attempt"]["score"] is None

    # The owning teacher still sees the real score on the monitoring screen.
    teacher_attempt = client.get(f"/api/attempts/{attempt['id']}", headers=daniel_headers).get_json()["data"]
    assert teacher_attempt["score"] is not None and len(teacher_attempt["answers"]) == 7
    teacher_monitor = client.get(f"/api/exams/{exam_id}/attempts", headers=daniel_headers).get_json()["data"]
    teacher_row = next(item for item in teacher_monitor["attempts"] if item["id"] == attempt["id"])
    assert teacher_row["results_released"] is False and teacher_row["score"] is not None

    # Releasing results reveals scores and answers to the student.
    released = client.post(f"/api/exams/{exam_id}/release-results", headers=daniel_headers, json={"released": True})
    assert released.status_code == 200 and released.get_json()["data"]["results_released"] is True
    visible = client.get(f"/api/attempts/{attempt['id']}", headers=sofia_headers).get_json()["data"]
    assert visible["score"] is not None and len(visible["answers"]) == 7 and visible["reveal_answers"] is True
    visible_summary = next(item for item in client.get("/api/attempts/my", headers=sofia_headers).get_json()["data"] if item["id"] == attempt["id"])
    assert visible_summary["score"] is not None and visible_summary["results_released"] is True
    dashboard = client.get("/api/dashboard", headers=sofia_headers).get_json()["data"]
    for row in dashboard["recent_results"]:
        if row["exam_id"] == exam_id:
            assert row["score"] is not None and row["results_released"] is True

    # Withholding again hides everything for the student immediately.
    withheld = client.post(f"/api/exams/{exam_id}/release-results", headers=daniel_headers, json={"released": False})
    assert withheld.status_code == 200 and withheld.get_json()["data"]["results_released"] is False
    hidden = client.get(f"/api/attempts/{attempt['id']}", headers=sofia_headers).get_json()["data"]
    assert hidden["score"] is None and hidden["answers"] == []

    # Another teacher cannot toggle release for Daniel's exam.
    mei_headers = login("mei.lin@starclass.edu", "Teacher@123")
    assert client.post(f"/api/exams/{exam_id}/release-results", headers=mei_headers, json={"released": True}).status_code == 403
    assert client.post("/api/exams/99999/release-results", headers=daniel_headers, json={"released": True}).status_code == 404

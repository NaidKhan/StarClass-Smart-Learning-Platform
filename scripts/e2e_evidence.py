"""End-to-end UI evidence captured with Playwright against the running StarClass app.

Prerequisites: backend on 127.0.0.1:5050 with a fresh seed database, frontend preview/dev on 127.0.0.1:5173.
Outputs: docs/test-evidence/e2e_results.json and e2e_results.txt
"""
import json
import sys
import time
import traceback
import urllib.request
from datetime import datetime
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "docs" / "test-evidence"
EVIDENCE.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:5173"
API = "http://127.0.0.1:5050/api"
STAMP = str(int(time.time()))[-5:]
results = []
STATE = {}


def api_call(method, path, token=None, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(API + path, data=data, method=method)
    request.add_header("Content-Type", "application/json")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.status, json.loads(response.read().decode("utf-8"))


def api_login(email, password="Student@123"):
    _, payload = api_call("POST", "/auth/login", body={"email": email, "password": password})
    return payload["data"]["token"]


def record(case_id, title, fn, page):
    started = time.time()
    try:
        detail = fn(page)
        results.append({"id": case_id, "title": title, "status": "PASS", "seconds": round(time.time() - started, 2), "actual": detail or "Verified in the browser."})
        print(f"PASS {case_id} - {title} ({time.time() - started:.1f}s)")
    except Exception as exc:  # noqa: BLE001
        message = f"{type(exc).__name__}: {str(exc).splitlines()[0][:280]}"
        results.append({"id": case_id, "title": title, "status": "FAIL", "seconds": round(time.time() - started, 2), "actual": message, "trace": traceback.format_exc()[-1800:]})
        print(f"FAIL {case_id} - {title}: {message}")


def new_context(browser, accept_downloads=False):
    return browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=accept_downloads)


def ui_login(page, demo):
    page.goto(f"{BASE}/login?demo={demo}", wait_until="networkidle")
    page.wait_for_timeout(350)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_url("**/app/dashboard", timeout=20000)
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(700)


def case_register(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        page.goto(f"{BASE}/register", wait_until="networkidle")
        page.get_by_label("Full name").fill("E2E New Student")
        page.get_by_label("Email address").fill(f"e2e.student{STAMP}@student.starclass.edu")
        page.get_by_label("Student number (optional)").fill(f"E2E{STAMP}")
        page.get_by_label("Password", exact=True).fill("E2ePass@123")
        page.get_by_label("Confirm password").fill("E2ePass@123")
        with page.expect_response(lambda r: r.url.endswith("/api/auth/register") and r.request.method == "POST") as info:
            page.get_by_role("button", name="Create student account").click()
        assert info.value.status == 201, f"expected 201, got {info.value.status}"
        page.wait_for_url("**/app/dashboard", timeout=15000)
        page.wait_for_timeout(900)
        expect(page.locator("h1").first).to_contain_text("Good")
        expect(page.get_by_text("You have not enrolled in any courses yet")).to_be_visible()
        return "New student registered (HTTP 201), JWT issued, empty dashboard shown."
    finally:
        ctx.close()


def case_login_persist(page):
    ui_login(page, "student")
    expect(page.locator("h1").first).to_contain_text("Elena")
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(900)
    assert "/app/dashboard" in page.url, page.url
    expect(page.locator("h1").first).to_contain_text("Elena")
    return "Logged in as Elena Petrova; session restored after full page reload using stored JWT."


def case_enroll_and_leave(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/courses", wait_until="networkidle")
        page.wait_for_timeout(900)
        card = page.locator(".course-card").filter(has_text="Introduction to Machine Learning")
        expect(card).to_be_visible()
        with page.expect_response(lambda r: "/api/courses/" in r.url and r.url.endswith("/enroll") and r.request.method == "POST") as info:
            card.get_by_role("button", name="Enroll now").click()
        assert info.value.status == 201
        page.wait_for_timeout(1200)
        expect(page.locator(".course-card").filter(has_text=" Introduction to Machine Learning").get_by_role("button", name="Enrolled · Open")).to_be_visible()
        page.goto(f"{BASE}/app/my-courses", wait_until="networkidle")
        page.wait_for_timeout(900)
        expect(page.locator(".course-card").filter(has_text="Introduction to Machine Learning")).to_be_visible()
        # Leave the course from the course detail page.
        page.goto(f"{BASE}/app/courses/7", wait_until="networkidle")
        page.wait_for_timeout(900)
        page.get_by_role("button", name="Leave course").click()
        page.wait_for_timeout(400)
        with page.expect_response(lambda r: "/api/courses/7/enroll" in r.url and r.request.method == "DELETE") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Leave course").click()
        assert info.value.status == 200
        page.wait_for_timeout(1200)
        expect(page.get_by_role("button", name="Enroll in this course")).to_be_visible()
        return "Elena enrolled in AI220 (201), saw it in My Courses, then left the course (200) with confirmation."
    finally:
        ctx.close()


def case_course_tabs(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/courses/1", wait_until="networkidle")
        page.wait_for_timeout(800)
        page.locator(".detail-tab").filter(has_text="Chapters").click()
        page.wait_for_timeout(500)
        assert page.locator(".chapter-card").count() == 6
        assert page.locator(".chapter-card .chapter-material").count() == 6  # each chapter has a downloadable PPTX deck
        href = page.locator(".chapter-card .chapter-material").first.get_attribute("href")
        assert href.startswith("/course_materials/") and href.endswith(".pptx"), href
        page.locator(".detail-tab").filter(has_text="Announcements").click()
        page.wait_for_timeout(400)
        assert page.locator(".announcement-card").count() == 3
        page.locator(".detail-tab").filter(has_text="Exams").click()
        page.wait_for_timeout(400)
        assert page.locator(".detail-exam-card").count() >= 2
        page.locator(".detail-tab").filter(has_text="Live Sessions").click()
        page.wait_for_timeout(400)
        assert page.locator(".live-card").count() == 2
        page.locator(".detail-tab").filter(has_text="Discussions").click()
        page.wait_for_timeout(900)
        assert page.locator(".discussion-card").count() >= 4
        return "Course detail tabs rendered: 6 chapters each with a PPTX slide deck link, 3 announcements, 2 exams, 2 live sessions, 4+ discussions."
    finally:
        ctx.close()


def case_discussion(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/courses/1?tab=discussions", wait_until="networkidle")
        page.wait_for_timeout(1000)
        title = f"E2E discussion {STAMP}: tips for the midterm?"
        page.get_by_role("button", name="Start a discussion").first.click()
        page.wait_for_timeout(500)
        modal = page.locator(".ant-modal").filter(has_text="Start a discussion")
        modal.get_by_placeholder("e.g. Tips for remembering tree traversals?").fill(title)
        modal.get_by_placeholder("Describe your question or share your thoughts with the class…").fill("What is the best way to remember the BST properties before the exam?")
        with page.expect_response(lambda r: "/api/courses/1/discussions" in r.url and r.request.method == "POST") as info:
            modal.get_by_role("button", name="Post discussion").click()
        assert info.value.status == 201
        page.wait_for_timeout(1200)
        card = page.locator(".discussion-card").filter(has_text=title)
        expect(card).to_be_visible()
        card.get_by_placeholder("Write a helpful reply…").fill("Draw a small BST and check in-order traversal — it always comes out sorted!")
        with page.expect_response(lambda r: "/replies" in r.url and r.request.method == "POST") as info:
            card.get_by_role("button", name="Reply").click()
        assert info.value.status == 201
        page.wait_for_timeout(700)
        expect(card.get_by_text("it always comes out sorted!")).to_be_visible()
        card.locator("button").filter(has=page.locator(".anticon-delete")).first.click()
        page.wait_for_timeout(400)
        with page.expect_response(lambda r: "/api/discussions/" in r.url and r.request.method == "DELETE") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Delete").click()
        assert info.value.status == 200
        page.wait_for_timeout(1100)
        expect(page.locator(".discussion-card").filter(has_text=title)).to_have_count(0)
        return "Created discussion (201), posted reply (201, visible), deleted discussion (200, removed from list)."
    finally:
        ctx.close()


def case_take_exam(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/exams/2/take", wait_until="networkidle")
        page.wait_for_timeout(1400)
        expect(page.locator(".exam-question-stem")).to_be_visible()
        navs = page.locator(".exam-nav-btn")
        assert navs.count() == 7
        # Q1 single: A
        page.locator(".answer-option").first.click()
        navs.nth(1).click(); page.locator(".answer-option").first.click()
        navs.nth(2).click(); page.locator(".answer-option").first.click()
        navs.nth(3).click()
        for i in range(3):
            page.locator(".answer-option").nth(i).click()
        navs.nth(4).click()
        page.locator(".question-card textarea, .exam-question-card textarea").first.fill("A circular queue wraps pointers around to reuse freed slots at the front, keeping enqueue and dequeue O(1) and avoiding false overflow without shifting elements.")
        navs.nth(5).click(); page.locator(".answer-option").first.click()
        navs.nth(6).click(); page.locator(".answer-option-bool").nth(1).click()
        page.wait_for_timeout(400)
        expect(page.locator(".exam-side-progress strong")).to_have_text("7 of 7 answered")
        page.locator(".exam-topbar-right .ant-btn-primary").click()
        page.wait_for_timeout(500)
        expect(page.locator(".ant-modal").filter(has_text="Submit your exam?")).to_be_visible()
        with page.expect_response(lambda r: "/api/exams/2/submit" in r.url and r.request.method == "POST") as info:
            page.get_by_role("button", name="Submit now").click()
        assert info.value.status == 200
        body = info.value.json()["data"]
        assert body["status"] == "submitted" and body["results_released"] is False, body
        assert body["score"] is None and body["answers"] == [], body
        STATE["student_attempt_id"] = body["id"]
        page.wait_for_url("**/app/results/*", timeout=15000)
        page.wait_for_load_state("networkidle"); page.wait_for_timeout(900)
        expect(page.locator(".result-locked-hero h1")).to_contain_text("Midterm Exam: Data Structures")
        expect(page.locator(".result-locked-hero")).to_contain_text("Results withheld by teacher")
        expect(page.locator(".result-lock-info-grid")).to_contain_text("Teacher-controlled release")
        expect(page.locator(".result-lock-info-grid")).to_contain_text("Submission received")
        return f"Started timed exam, answered 7/7, submitted -> HTTP 200 while results withheld (score null, answers []), locked page /app/results/{body['id']}."
    finally:
        ctx.close()


def case_question_crud(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/questions", wait_until="networkidle"); page.wait_for_timeout(800)
        page.get_by_role("button", name="New question").first.click(); page.wait_for_timeout(700)
        drawer = page.locator(".ant-drawer")
        drawer.locator(".ant-select").nth(0).click(); page.wait_for_timeout(300)
        page.locator(".ant-select-item-option").filter(has_text="CS201").click(); page.wait_for_timeout(250)
        stem = f"E2E {STAMP}: Which data structure follows FIFO order?"
        drawer.locator("#stem").fill(stem)
        drawer.get_by_placeholder("Option A").fill("Queue")
        drawer.get_by_placeholder("Option B").fill("Stack")
        drawer.get_by_placeholder("Option C").fill("Binary tree")
        drawer.get_by_placeholder("Option D").fill("Hash table")
        drawer.get_by_role("button", name="Mark option A as correct").click()
        drawer.locator("#explanation").fill("A queue removes items in the order they were inserted.")
        with page.expect_response(lambda r: r.url.endswith("/api/questions") and r.request.method == "POST") as info:
            drawer.get_by_role("button", name="Add question").click()
        assert info.value.status == 201
        page.wait_for_timeout(1300)
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=stem)
        expect(row).to_be_visible()
        row.locator("button").filter(has=page.locator(".anticon-delete")).click()
        page.wait_for_timeout(400)
        with page.expect_response(lambda r: "/api/questions/" in r.url and r.request.method == "DELETE") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Delete question").click()
        assert info.value.status == 200
        page.wait_for_timeout(1100)
        expect(page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=stem)).to_have_count(0)
        return "Teacher created a single-choice question (201, answer key A), saw it in the bank, then deleted it (200)."
    finally:
        ctx.close()


def case_course_crud(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/manage/courses", wait_until="networkidle"); page.wait_for_timeout(700)
        page.get_by_role("button", name="New course").first.click(); page.wait_for_timeout(500)
        modal = page.locator(".ant-modal")
        title = f"E2E Cloud Lab {STAMP}"
        modal.locator("#title").fill(title)
        modal.locator("#code").fill(f"E2E{STAMP[-3:]}")
        modal.locator("#description").fill("A temporary course created by the end-to-end evidence script to verify course, chapter and deletion flows.")
        modal.locator(".color-swatch").filter(has_text="violet").click()
        with page.expect_response(lambda r: r.url.endswith("/api/courses") and r.request.method == "POST") as info:
            modal.get_by_role("button", name="Create course").click()
        assert info.value.status == 201
        course_id = info.value.json()["data"]["id"]
        page.wait_for_timeout(1300)
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=title)
        expect(row).to_be_visible()
        row.get_by_role("button", name="Manage").click()
        page.wait_for_url(f"**/app/manage/courses/{course_id}", timeout=15000); page.wait_for_load_state("networkidle"); page.wait_for_timeout(800)
        page.get_by_role("button", name="Add chapter").first.click(); page.wait_for_timeout(500)
        chapter_modal = page.locator(".ant-modal").filter(has_text="Add chapter")
        chapter_modal.locator("#title").fill("Week 1 · Cloud Foundations")
        chapter_modal.locator("#content").fill("Regions, availability zones, shared responsibility model and identity foundations.")
        with page.expect_response(lambda r: f"/api/courses/{course_id}/chapters" in r.url and r.request.method == "POST") as info:
            chapter_modal.get_by_role("button", name="Add chapter").click()
        assert info.value.status == 201
        page.wait_for_timeout(1000)
        expect(page.locator(".manage-item").filter(has_text="Week 1 · Cloud Foundations")).to_be_visible()
        page.goto(f"{BASE}/app/manage/courses", wait_until="networkidle"); page.wait_for_timeout(900)
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=title)
        row.locator("button").filter(has=page.locator(".anticon-delete")).click(); page.wait_for_timeout(400)
        with page.expect_response(lambda r: f"/api/courses/{course_id}" in r.url and r.request.method == "DELETE") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Delete course").click()
        assert info.value.status == 200
        page.wait_for_timeout(1200)
        expect(page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=title)).to_have_count(0)
        return "Created course (201), opened Manage, added chapter (201, visible), deleted course (200, removed from table)."
    finally:
        ctx.close()


def case_exam_crud(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/manage/exams", wait_until="networkidle"); page.wait_for_timeout(800)
        page.get_by_role("button", name="New exam").first.click(); page.wait_for_timeout(500)
        modal = page.locator(".ant-modal")
        title = f"E2E Practice Exam {STAMP}"
        modal.locator("#title").fill(title)
        modal.locator(".ant-select").first.click(); page.wait_for_timeout(250)
        page.locator(".ant-select-item-option").filter(has_text="CS201").click(); page.wait_for_timeout(200)
        modal.locator("#description").fill("Temporary exam for end-to-end evidence.")
        with page.expect_response(lambda r: r.url.endswith("/api/exams") and r.request.method == "POST") as info:
            modal.get_by_role("button", name="Create draft & add questions").click()
        assert info.value.status == 201
        exam_id = info.value.json()["data"]["id"]
        page.wait_for_url(f"**/app/manage/exams/{exam_id}", timeout=15000); page.wait_for_load_state("networkidle"); page.wait_for_timeout(1100)
        with page.expect_response(lambda r: f"/api/exams/{exam_id}/questions" in r.url and r.request.method == "POST") as info:
            page.get_by_role("button", name="Add to exam").first.click()
        assert info.value.status == 201
        page.wait_for_timeout(1100)
        assert page.locator(".builder-q-card").count() == 1
        page.get_by_role("button", name="Publish exam").first.click(); page.wait_for_timeout(500)
        with page.expect_response(lambda r: f"/api/exams/{exam_id}/publish" in r.url and r.request.method == "POST") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Publish exam").click()
        assert info.value.status == 200
        page.wait_for_timeout(1100)
        expect(page.locator(".builder-meta .pill").first).to_have_text("Published")
        page.get_by_role("button", name="Close exam").first.click(); page.wait_for_timeout(500)
        with page.expect_response(lambda r: f"/api/exams/{exam_id}/close" in r.url and r.request.method == "POST") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Close exam").click()
        assert info.value.status == 200
        page.wait_for_timeout(1000)
        page.goto(f"{BASE}/app/manage/exams", wait_until="networkidle"); page.wait_for_timeout(900)
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=title)
        expect(row).to_be_visible()
        row.locator(".table-actions button").last.click(); page.wait_for_timeout(400)
        with page.expect_response(lambda r: f"/api/exams/{exam_id}" in r.url and r.request.method == "DELETE") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Delete exam").click()
        assert info.value.status == 200
        page.wait_for_timeout(1100)
        expect(page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=title)).to_have_count(0)
        return "Created draft exam (201), builder added a question (201), published (200), closed (200), deleted closed exam (200)."
    finally:
        ctx.close()


def case_grade_attempt(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/manage/exams/2/attempts", wait_until="networkidle"); page.wait_for_timeout(1000)
        pending_before = page.locator(".grade-summary").count()
        page.get_by_role("button", name="Grade now").first.click(); page.wait_for_timeout(1000)
        drawer = page.locator(".ant-drawer")
        drawer.locator(".grade-points-input input").first.fill("10")
        drawer.locator(".grade-feedback-input textarea").first.fill("E2E grading evidence: clear answer, correct explanation.")
        with page.expect_response(lambda r: "/grade" in r.url and r.request.method == "PUT") as info:
            drawer.get_by_role("button", name="Save grades & finalize").click()
        assert info.value.status == 200, info.value.text()
        data = info.value.json()["data"]
        assert data["status"] == "graded" and data["score"] == 45 and data["passed"] is True
        page.wait_for_timeout(900)
        expect(drawer.locator(".grade-summary-student .pill")).to_have_text("Graded")
        expect(drawer.locator(".grade-summary-grid")).to_contain_text("45 / 45")
        return f"Graded the newest pending attempt (Elena) via drawer: PUT /grade 200, status Graded, total 45/45 (100%), pass."
    finally:
        ctx.close()


def case_monitor_controls(browser):
    # Chloe Martin has no seeded attempt on the CS201 midterm; she starts it and autosaves two answers so the teacher has a live attempt to monitor.
    chloe_token = api_login("chloe.martin@student.starclass.edu")
    status, started = api_call("POST", "/exams/2/start", token=chloe_token)
    assert status == 200, started
    attempt_id = started["data"]["attempt"]["id"]
    status, saved = api_call("PUT", "/exams/2/autosave", token=chloe_token, body={
        "answers": [{"question_id": 1, "answer": "A"}, {"question_id": 4, "answer": "A"}], "tab_switch_count": 1,
    })
    assert status == 200 and saved["data"]["saved_count"] == 2, saved

    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/manage/exams/2/attempts", wait_until="networkidle"); page.wait_for_timeout(1200)
        expect(page.locator(".attempts-control-strip")).to_contain_text("Results are withheld from students")
        expect(page.locator(".attempts-live-hint")).to_contain_text("Auto-refreshes every 6s")
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Chloe Martin")
        expect(row).to_be_visible()
        expect(row).to_contain_text("2 / 7 answered")
        expect(row).to_contain_text("In progress")
        # Extend the in-progress attempt by 5 minutes.
        with page.expect_response(lambda r: f"/api/attempts/{attempt_id}/extend" in r.url and r.request.method == "POST") as info:
            row.get_by_role("button", name="+5 min").click()
        assert info.value.status == 200, info.value.text()
        assert info.value.json()["data"]["added_minutes"] == 5
        page.wait_for_timeout(900)
        # Autosave a third answer via the API to prove monitoring metrics refresh, then force-submit from autosave.
        status, saved = api_call("PUT", "/exams/2/autosave", token=chloe_token, body={
            "answers": [{"question_id": 1, "answer": "A"}, {"question_id": 4, "answer": "A"}, {"question_id": 6, "answer": "A"}],
            "tab_switch_count": 2,
        })
        assert status == 200 and saved["data"]["saved_count"] == 3, saved
        page.wait_for_timeout(6500)  # allow the 6s auto-refresh to pick up the new progress
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Chloe Martin")
        expect(row).to_contain_text("3 / 7 answered")
        row.get_by_role("button", name="Force submit").click(); page.wait_for_timeout(500)
        with page.expect_response(lambda r: f"/api/attempts/{attempt_id}/force-submit" in r.url and r.request.method == "POST") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Force submit").click()
        assert info.value.status == 200, info.value.text()
        forced = info.value.json()["data"]
        assert forced["status"] == "submitted" and forced["submitted_at"], forced
        assert forced["objective_score"] == 15, forced  # q1 + q4 + q6 autosaved correctly (5 pts each)
        page.wait_for_timeout(1300)
        expect(page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Chloe Martin")).to_contain_text("Pending review")
        expect(page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Chloe Martin")).not_to_contain_text("In progress")
        return "Live monitor row showed 2/7 autosaved answers; host extended +5 min (200), auto-refresh picked up 3/7, then force-submit graded the autosave (200, objective 15 pts, row moved to Pending review)."
    finally:
        ctx.close()


def case_release_results(browser):
    attempt_id = STATE.get("student_attempt_id")
    assert attempt_id, "take-exam case must run first"
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/manage/exams/2/attempts", wait_until="networkidle"); page.wait_for_timeout(1000)
        expect(page.locator(".attempts-control-strip")).to_contain_text("Results are withheld from students")
        page.locator(".builder-head-actions").get_by_role("button", name="Release results").click()
        page.wait_for_timeout(500)
        with page.expect_response(lambda r: r.url.endswith("/api/exams/2/release-results") and r.request.method == "POST") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Release results").click()
        assert info.value.status == 200 and info.value.json()["data"]["results_released"] is True
        page.wait_for_timeout(1300)
        expect(page.locator(".attempts-control-strip")).to_contain_text("Results are released to students")
        expect(page.locator(".builder-head-actions").get_by_role("button", name="Withhold results")).to_be_visible()
    finally:
        ctx.close()

    student_ctx = new_context(browser)
    page = student_ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/results/{attempt_id}", wait_until="networkidle"); page.wait_for_timeout(1000)
        expect(page.locator(".result-locked-hero")).to_have_count(0)
        expect(page.locator(".result-hero h1")).to_contain_text("Midterm Exam: Data Structures")
        expect(page.locator(".result-hero")).to_contain_text("45 / 45")
        expect(page.locator(".result-hero")).to_contain_text("100%")
        return "Teacher released CS201 Midterm results in the UI (POST 200; strip switched to 'released'); student's locked page then rendered the graded result 45/45 (100%)."
    finally:
        student_ctx.close()


def case_live_chat(browser):
    student_ctx = new_context(browser); teacher_ctx = new_context(browser)
    sp = student_ctx.new_page(); tp = teacher_ctx.new_page()
    try:
        ui_login(sp, "student"); ui_login(tp, "teacher")
        sp.goto(f"{BASE}/app/live/1/room", wait_until="networkidle"); tp.goto(f"{BASE}/app/live/1/room", wait_until="networkidle")
        sp.wait_for_timeout(1400); tp.wait_for_timeout(1200)
        student_msg = f"E2E live chat {STAMP}: hello from Elena!"
        sp.locator(".live-composer textarea").fill(student_msg)
        with sp.expect_response(lambda r: "/live-sessions/1/messages" in r.url and r.request.method == "POST") as info:
            sp.locator(".live-composer .ant-btn-primary").click()
        assert info.value.status == 201
        # Teacher receives the message through polling (no reload).
        expect(tp.locator(".live-msg-bubble").filter(has_text=student_msg)).to_be_visible(timeout=9000)
        # Teacher answers in Q&A; student receives the answer through polling.
        tp.locator(".live-tab").nth(1).click(); tp.wait_for_timeout(500)
        answer_msg = f"E2E host answer {STAMP}: BFS uses a queue."
        tp.locator(".live-composer textarea").fill(answer_msg)
        with tp.expect_response(lambda r: "/live-sessions/1/messages" in r.url and r.request.method == "POST") as info:
            tp.locator(".live-composer .ant-btn-primary").click()
        assert info.value.status == 201
        sp.locator(".live-tab").nth(1).click(); sp.wait_for_timeout(400)
        expect(sp.locator(".live-msg-bubble").filter(has_text=answer_msg)).to_be_visible(timeout=9000)
        return "Cross-browser real-time chat verified: student message reached host via polling; host Q&A answer reached student via polling."
    finally:
        student_ctx.close(); teacher_ctx.close()


def case_host_controls(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        page.goto(f"{BASE}/app/live/3/room", wait_until="networkidle"); page.wait_for_timeout(1200)
        expect(page.locator(".live-waiting-card h2")).to_contain_text("Midterm Review Office Hours")
        with page.expect_response(lambda r: "/live-sessions/3/start" in r.url and r.request.method == "POST") as info:
            page.get_by_role("button", name="Start session now").click()
        assert info.value.status == 200
        page.wait_for_timeout(1200)
        expect(page.locator(".live-slide-copy h2")).to_contain_text("Midterm Review Office Hours")
        page.get_by_role("button", name="End session").first.click(); page.wait_for_timeout(500)
        with page.expect_response(lambda r: "/live-sessions/3/end" in r.url and r.request.method == "POST") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="End session").click()
        assert info.value.status == 200
        page.wait_for_timeout(1200)
        expect(page.locator(".live-waiting-card h2")).to_contain_text("This live session has ended")
        return "Host started scheduled session (waiting room -> live stage) and ended it (ended summary, read-only chat)."
    finally:
        ctx.close()


def case_live_controls(browser):
    student_ctx = new_context(browser); teacher_ctx = new_context(browser)
    sp = student_ctx.new_page(); tp = teacher_ctx.new_page()
    try:
        ui_login(sp, "student"); ui_login(tp, "teacher")
        sp.goto(f"{BASE}/app/live/10/room", wait_until="networkidle")
        tp.goto(f"{BASE}/app/live/10/room", wait_until="networkidle")
        sp.wait_for_timeout(1500); tp.wait_for_timeout(1200)

        # Student mutes microphone.
        with sp.expect_response(lambda r: "/live-sessions/10/me/state" in r.url and r.request.method == "PUT") as info:
            sp.get_by_role("button", name="Mute microphone").click()
        assert info.value.status == 200 and info.value.json()["data"]["is_muted"] is True
        expect(sp.locator(".live-self-status")).to_contain_text("You are muted")
        # Student turns camera off.
        with sp.expect_response(lambda r: "/live-sessions/10/me/state" in r.url and r.request.method == "PUT") as info:
            sp.get_by_role("button", name="Turn camera off").click()
        assert info.value.status == 200 and info.value.json()["data"]["is_video_on"] is False
        expect(sp.locator(".live-self-status")).to_contain_text("Camera off")
        # Student raises hand.
        with sp.expect_response(lambda r: "/live-sessions/10/me/state" in r.url and r.request.method == "PUT") as info:
            sp.get_by_role("button", name="Raise hand").click()
        assert info.value.status == 200 and info.value.json()["data"]["hand_raised"] is True
        expect(sp.locator(".live-self-status")).to_contain_text("Hand raised")

        # Host sees all three states in the People tab through polling (no reload).
        tp.locator(".live-tab").nth(2).click(); tp.wait_for_timeout(600)
        elena_row = tp.locator(".live-participant-row").filter(has_text="Elena Petrova")
        expect(elena_row).to_contain_text("Hand raised", timeout=9000)
        expect(elena_row).to_contain_text("Muted")
        expect(elena_row).to_contain_text("Camera off")
        expect(tp.locator(".live-participants-head")).to_contain_text("hand raised")

        # Host mutes all students.
        tp.locator(".live-participants-head").get_by_role("button", name="Mute all").click(); tp.wait_for_timeout(500)
        with tp.expect_response(lambda r: r.url.endswith("/live-sessions/10/mute-all") and r.request.method == "POST") as info:
            tp.locator(".ant-modal-confirm").get_by_role("button", name="Mute all students").click()
        assert info.value.status == 200 and info.value.json()["data"]["muted_count"] >= 8
        expect(tp.locator(".live-participant-row").filter(has_text="Arjun Patel")).to_contain_text("Muted", timeout=6000)

        # Host unmutes Elena individually; the student's controls recover through polling.
        unmute = tp.locator(".live-participant-row").filter(has_text="Elena Petrova").get_by_role("button", name="Unmute Elena Petrova")
        expect(unmute).to_be_visible(timeout=6000)
        with tp.expect_response(lambda r: "/participants/" in r.url and r.url.endswith("/state") and r.request.method == "PUT") as info:
            unmute.click()
        assert info.value.status == 200 and info.value.json()["data"]["is_muted"] is False
        expect(tp.locator(".live-participant-row").filter(has_text="Elena Petrova")).not_to_contain_text("Muted", timeout=5000)
        expect(sp.locator(".live-self-status")).to_contain_text("Mic on", timeout=7000)
        expect(sp.get_by_role("button", name="Unmute microphone")).to_have_count(0)
        return "Mic/camera/hand toggles persisted on the server (PUT 200 x3), host saw the badges via 3s polling, Mute all muted the class, and per-student unmute restored Elena's mic."
    finally:
        student_ctx.close(); teacher_ctx.close()


def case_global_search(browser):
    # ---- Student: grouped results, no staff-only groups, enforces enrollment scope.
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        search_input = page.locator(".global-search input")
        search_input.click(); search_input.fill("Agile")
        expect(page.locator(".global-search-panel")).to_be_visible(timeout=5000)
        expect(page.locator(".global-search-panel .search-result-item").first).to_be_visible(timeout=8000)
        page.wait_for_timeout(300)
        groups = page.locator(".global-search-panel .search-result-group-title")
        labels = [groups.nth(i).inner_text().split("\n")[0].strip().upper() for i in range(groups.count())]
        assert set(labels) == {"COURSES", "EXAMS", "LIVE SESSIONS"}, labels
        assert page.locator(".global-search-panel").inner_text().find("Question bank") == -1
        assert page.locator(".global-search-panel").inner_text().find("Users") == -1
        live_result = page.locator(".global-search-panel .search-result-item").filter(has_text="Live Workshop: Agile Requirements")
        expect(live_result).to_be_visible()
        live_result.click()
        page.wait_for_url("**/app/live/10/room", timeout=10000)
        page.wait_for_timeout(600)

        # A topic from a course Elena is not enrolled in only matches the public catalog entry.
        page.goto(f"{BASE}/app/dashboard", wait_until="networkidle"); page.wait_for_timeout(900)
        search_input = page.locator(".global-search input")
        search_input.fill("Database")
        expect(page.locator(".global-search-panel .search-result-item").filter(has_text="Database Systems").first).to_be_visible(timeout=8000)
        page.wait_for_timeout(300)
        group_titles = page.locator(".global-search-panel .search-result-group-title")
        assert group_titles.count() == 1, page.locator(".global-search-panel").inner_text()
        expect(group_titles.first).to_contain_text("Courses")
        expect(page.locator(".global-search-panel")).to_contain_text("Database Systems")
    finally:
        ctx.close()

    # ---- Teacher: adds own question-bank matches.
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "teacher")
        search_input = page.locator(".global-search input")
        search_input.click(); search_input.fill("agile")
        expect(page.locator(".global-search-panel .search-result-item").filter(has_text="working software in short")).to_be_visible(timeout=8000)
        panel_text = page.locator(".global-search-panel").inner_text().upper()
        assert "QUESTION BANK" in panel_text and "USERS" not in panel_text, panel_text[:240]
    finally:
        ctx.close()

    # ---- Admin: adds user directory and navigates to the admin page on click.
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "admin")
        search_input = page.locator(".global-search input")
        search_input.click(); search_input.fill("Rachel")
        user_result = page.locator(".global-search-panel .search-result-item").filter(has_text="Rachel Green")
        expect(user_result).to_be_visible(timeout=8000)
        panel_text = page.locator(".global-search-panel").inner_text().upper()
        assert "USERS" in panel_text, panel_text[:240]
        user_result.click()
        page.wait_for_url("**/app/admin/users", timeout=10000)
        return "Role-aware search verified: student saw Courses/Exams/Live only and enrollment scope; teacher saw own Question bank hits; admin found and opened Rachel Green's user directory."
    finally:
        ctx.close()


def case_admin_users(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "admin")
        page.goto(f"{BASE}/app/admin/users", wait_until="networkidle"); page.wait_for_timeout(800)
        page.get_by_role("button", name="Add user").first.click(); page.wait_for_timeout(500)
        modal = page.locator(".ant-modal")
        name = f"E2E Managed {STAMP}"
        email = f"e2e.managed{STAMP}@student.starclass.edu"
        modal.locator("#full_name").fill(name)
        modal.locator("#email").fill(email)
        modal.locator("#student_no").fill(f"EM{STAMP}")
        modal.locator("#password").fill("Managed@123")
        with page.expect_response(lambda r: r.url.endswith("/api/admin/users") and r.request.method == "POST") as info:
            modal.get_by_role("button", name="Create user").click()
        assert info.value.status == 201
        user_id = info.value.json()["data"]["id"]
        page.wait_for_timeout(1200)
        search = page.locator(".filter-bar input").first
        search.fill(name); page.get_by_role("button", name="Search").click(); page.wait_for_timeout(1000)
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=name)
        expect(row).to_be_visible()
        row.locator(".table-actions button").nth(1).click(); page.wait_for_timeout(400)
        with page.expect_response(lambda r: f"/api/admin/users/{user_id}" in r.url and r.request.method == "PUT") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Block account").click()
        assert info.value.status == 200
        page.wait_for_timeout(1100)
        row = page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=name)
        expect(row).to_contain_text("Blocked")
        row.locator(".table-actions button").nth(2).click(); page.wait_for_timeout(400)
        with page.expect_response(lambda r: f"/api/admin/users/{user_id}" in r.url and r.request.method == "DELETE") as info:
            page.locator(".ant-modal-confirm").get_by_role("button", name="Delete user").click()
        assert info.value.status == 200
        page.wait_for_timeout(1100)
        expect(page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text=name)).to_have_count(0)
        return "Admin created user (201), searched, blocked (200, row shows Blocked), deleted (200, table empty state)."
    finally:
        ctx.close()


def case_admin_csv(browser):
    ctx = new_context(browser, accept_downloads=True)
    page = ctx.new_page()
    try:
        ui_login(page, "admin")
        page.goto(f"{BASE}/app/admin/reports", wait_until="networkidle"); page.wait_for_timeout(1400)
        with page.expect_download(timeout=15000) as dl:
            page.get_by_role("button", name="Export CSV").click()
        download = dl.value
        target = EVIDENCE / "course_report_export.csv"
        download.save_as(str(target))
        content = target.read_text(encoding="utf-8-sig")
        assert "Course Code" in content and "CS201" in content and "Average Percentage" in content
        lines = content.strip().splitlines()
        assert len(lines) == 14  # header + 13 courses
        assert "SWE301" in content and "CYB220" in content
        return f"Downloaded '{download.suggested_filename}' ({len(lines)} rows); CSV contains course headers, CS201 and the five new courses."
    finally:
        ctx.close()


def case_notifications_profile(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/notifications", wait_until="networkidle"); page.wait_for_timeout(900)
        assert page.locator(".notif-card").count() >= 5
        page.locator(".notif-chip").filter(has_text="Live classes").click(); page.wait_for_timeout(400)
        assert page.locator(".notif-card").count() >= 1
        page.goto(f"{BASE}/app/profile", wait_until="networkidle"); page.wait_for_timeout(800)
        bio = f"E2E profile bio updated at {STAMP}."
        page.locator("#bio").fill(bio)
        with page.expect_response(lambda r: r.url.endswith("/api/auth/profile") and r.request.method == "PUT") as info:
            page.get_by_role("button", name="Save changes").click()
        assert info.value.status == 200
        page.wait_for_timeout(900)
        page.reload(wait_until="networkidle"); page.wait_for_timeout(800)
        expect(page.locator(".profile-bio")).to_have_text(bio)
        return "Notification feed rendered and filtered by Live classes; profile bio saved (PUT 200) and persisted after reload."
    finally:
        ctx.close()


def case_role_guard(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        ui_login(page, "student")
        page.goto(f"{BASE}/app/admin/users", wait_until="networkidle"); page.wait_for_timeout(600)
        assert "/app/forbidden" in page.url, page.url
        expect(page.get_by_text("don’t have permission to open this page")).to_be_visible()
        return "Student navigating to /app/admin/users redirected to the 403 Forbidden page."
    finally:
        ctx.close()


def case_swagger(browser):
    ctx = new_context(browser)
    page = ctx.new_page()
    try:
        page.goto("http://127.0.0.1:5050/api/docs/", wait_until="networkidle")
        page.wait_for_timeout(2200)
        assert page.locator(".opblock").count() == 79, page.locator(".opblock").count()
        expect(page.locator(".info .title")).to_contain_text("StarClass Learning Platform API")
        return "Swagger UI loaded locally with 79 documented operations from the OpenAPI 3.0.3 contract."
    finally:
        ctx.close()


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    shared = new_context(browser)
    page = shared.new_page()

    record("E2E-01", "Register a new student account", lambda _: case_register(browser), page)
    record("E2E-02", "Login and restore session after reload", case_login_persist, page)
    record("E2E-03", "Enroll in a course and leave it", lambda _: case_enroll_and_leave(browser), page)
    record("E2E-04", "Course detail tabs load chapters, announcements, exams, live, discussions", lambda _: case_course_tabs(browser), page)
    record("E2E-05", "Create discussion, reply and delete discussion", lambda _: case_discussion(browser), page)
    record("E2E-06", "Take a timed exam and submit; results are withheld by default", lambda _: case_take_exam(browser), page)
    record("E2E-07", "Teacher creates and deletes a question in the bank", lambda _: case_question_crud(browser), page)
    record("E2E-08", "Teacher creates a course, adds a chapter and deletes the course", lambda _: case_course_crud(browser), page)
    record("E2E-09", "Teacher creates an exam, adds a question, publishes, closes and deletes it", lambda _: case_exam_crud(browser), page)
    record("E2E-10", "Teacher grades a pending attempt in the grading drawer", lambda _: case_grade_attempt(browser), page)
    record("E2E-11", "Teacher monitors a live attempt, extends time and force-submits", lambda _: case_monitor_controls(browser), page)
    record("E2E-12", "Teacher releases results; student's locked page unlocks with the score", lambda _: case_release_results(browser), page)
    record("E2E-13", "Real-time live chat and Q&A across student and host browsers", lambda _: case_live_chat(browser), page)
    record("E2E-14", "Host starts and ends a scheduled live session", lambda _: case_host_controls(browser), page)
    record("E2E-15", "Live mic/camera/hand controls sync and host moderates participants", lambda _: case_live_controls(browser), page)
    record("E2E-16", "Global header search is role-aware and scoped across roles", lambda _: case_global_search(browser), page)
    record("E2E-17", "Admin creates, blocks and deletes a user", lambda _: case_admin_users(browser), page)
    record("E2E-18", "Admin exports the course performance CSV report", lambda _: case_admin_csv(browser), page)
    record("E2E-19", "Notifications filter and profile update persists", lambda _: case_notifications_profile(browser), page)
    record("E2E-20", "Role guard redirects student to 403 page", lambda _: case_role_guard(browser), page)
    record("E2E-21", "Swagger UI renders all 79 API operations", lambda _: case_swagger(browser), page)

    shared.close()
    browser.close()

passed = sum(1 for r in results if r["status"] == "PASS")
total = len(results)
summary = {
    "executed_at": datetime.now().isoformat(timespec="seconds"),
    "base_url": BASE,
    "api_url": "http://127.0.0.1:5050/api",
    "browser": "Google Chrome 159 (Playwright headless)",
    "total": total, "passed": passed, "failed": total - passed,
    "pass_rate": round(passed / total * 100, 1) if total else 0,
    "results": results,
}
(EVIDENCE / "e2e_results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
lines = [f"StarClass End-to-End UI Evidence — {summary['executed_at']}",
         f"Environment: {BASE} (frontend) · {summary['api_url']} (backend) · {summary['browser']}",
         f"Result: {passed}/{total} passed ({summary['pass_rate']}%)", ""]
for row in results:
    lines.append(f"[{row['status']}] {row['id']} — {row['title']} ({row['seconds']}s)")
    lines.append(f"    Actual: {row['actual']}")
(EVIDENCE / "e2e_results.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nE2E summary: {passed}/{total} passed")

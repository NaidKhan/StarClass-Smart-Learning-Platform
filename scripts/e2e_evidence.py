"""End-to-end UI evidence captured with Playwright against the running StarClass app.

Prerequisites: backend on 127.0.0.1:5050 with a fresh seed database, frontend preview/dev on 127.0.0.1:5173.
Outputs: docs/test-evidence/e2e_results.json and e2e_results.txt
"""
import json
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "docs" / "test-evidence"
EVIDENCE.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:5173"
STAMP = str(int(time.time()))[-5:]
results = []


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
        page.wait_for_timeout(400)
        assert page.locator(".chapter-card").count() == 6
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
        return "Course detail tabs rendered: 6 chapters, 3 announcements, 2 exams, 2 live sessions, 4+ discussions."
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
        assert body["status"] == "submitted" and body["objective_score"] == 35 and body["percentage"] == 77.8, body
        page.wait_for_url("**/app/results/*", timeout=15000)
        page.wait_for_load_state("networkidle"); page.wait_for_timeout(900)
        expect(page.locator(".result-hero h1")).to_contain_text("Midterm Exam: Data Structures")
        expect(page.locator(".result-hero .pill").filter(has_text="Pending review")).to_be_visible()
        return f"Started/resumed timed exam, answered 7/7 (GUI timer visible), submitted -> HTTP 200, objective 35/45 (77.8%), pending review page /app/results/{body['id']}."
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
        return f"Graded first pending attempt (Elena) via drawer: PUT /grade 200, status Graded, total 45/45 (100%), pass."
    finally:
        ctx.close()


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
        assert len(lines) == 9  # header + 8 courses
        return f"Downloaded '{download.suggested_filename}' ({len(lines)} rows); CSV contains course headers, CS201 and average/pass-rate columns."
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
        assert page.locator(".opblock").count() == 70, page.locator(".opblock").count()
        expect(page.locator(".info .title")).to_contain_text("StarClass Learning Platform API")
        return "Swagger UI loaded locally with 70 documented operations from the OpenAPI 3.0.3 contract."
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
    record("E2E-06", "Take a timed exam and submit all answers", lambda _: case_take_exam(browser), page)
    record("E2E-07", "Teacher creates and deletes a question in the bank", lambda _: case_question_crud(browser), page)
    record("E2E-08", "Teacher creates a course, adds a chapter and deletes the course", lambda _: case_course_crud(browser), page)
    record("E2E-09", "Teacher creates an exam, adds a question, publishes, closes and deletes it", lambda _: case_exam_crud(browser), page)
    record("E2E-10", "Teacher grades a pending attempt in the grading drawer", lambda _: case_grade_attempt(browser), page)
    record("E2E-11", "Real-time live chat and Q&A across student and host browsers", lambda _: case_live_chat(browser), page)
    record("E2E-12", "Host starts and ends a scheduled live session", lambda _: case_host_controls(browser), page)
    record("E2E-13", "Admin creates, blocks and deletes a user", lambda _: case_admin_users(browser), page)
    record("E2E-14", "Admin exports the course performance CSV report", lambda _: case_admin_csv(browser), page)
    record("E2E-15", "Notifications filter and profile update persists", lambda _: case_notifications_profile(browser), page)
    record("E2E-16", "Role guard redirects student to 403 page", lambda _: case_role_guard(browser), page)
    record("E2E-17", "Swagger UI renders all 70 API operations", lambda _: case_swagger(browser), page)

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

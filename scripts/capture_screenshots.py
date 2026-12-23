"""Capture the final screenshot gallery from the running StarClass app (backend 5050, frontend 5173)."""
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:5173"


def shot(page, name, full=False):
    path = OUT / name
    page.screenshot(path=str(path), full_page=full)
    print("saved", name)


def login(page, demo, wait_toast=True):
    page.goto(f"{BASE}/login?demo={demo}", wait_until="networkidle")
    page.wait_for_timeout(500)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_url("**/app/dashboard", timeout=20000)
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1400)
    if wait_toast:
        page.wait_for_timeout(2600)


def login_credentials(page, email, password):
    page.goto(BASE + "/login", wait_until="networkidle")
    page.wait_for_timeout(500)
    page.get_by_label("Email address").fill(email)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_url("**/app/dashboard", timeout=20000)
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1400)
    page.wait_for_timeout(2400)


def search_shot(page, query, name):
    box = page.locator(".global-search input")
    box.click()
    box.fill(query)
    page.wait_for_timeout(1100)
    shot(page, name)
    box.fill("")
    page.keyboard.press("Escape")
    page.wait_for_timeout(350)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)

    # ------------------------------------------------------------------ Public pages
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(1400)
    shot(page, "01_landing_hero.png")
    shot(page, "01b_landing_full.png", full=True)
    page.goto(BASE + "/login?demo=student", wait_until="networkidle")
    page.wait_for_timeout(600)
    shot(page, "02_login.png")
    page.goto(BASE + "/register", wait_until="networkidle")
    page.wait_for_timeout(600)
    shot(page, "03_register.png")
    ctx.close()

    # ------------------------------------------------------------------ Student workspace
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    login(page, "student")
    shot(page, "04_student_dashboard.png")
    shot(page, "04b_student_dashboard_full.png", full=True)
    search_shot(page, "Agile", "48_global_search_student.png")

    page.goto(BASE + "/app/courses", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "05_course_catalog.png")

    page.goto(BASE + "/app/courses/1", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "06_course_detail.png")
    page.locator(".detail-tab").filter(has_text="Chapters").click(); page.wait_for_timeout(600)
    shot(page, "06c_course_detail_chapters_ppt.png")
    page.locator(".detail-tab").filter(has_text="Exams").click(); page.wait_for_timeout(500)
    shot(page, "06b_course_detail_exams.png")
    page.goto(BASE + "/app/courses/9?tab=chapters", wait_until="networkidle"); page.wait_for_timeout(1100)
    shot(page, "51_course_materials_ppts.png")

    page.goto(BASE + "/app/my-courses", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "07_my_courses.png")

    page.goto(BASE + "/app/exams", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "08_exam_center.png")

    page.goto(BASE + "/app/results", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "09_my_results.png")
    # Graded result (CS201 Quiz 1)
    page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Quiz 1: Complexity").get_by_role("button", name="View result").click()
    page.wait_for_url("**/app/results/*", timeout=15000); page.wait_for_load_state("networkidle"); page.wait_for_timeout(1000)
    shot(page, "10_result_graded.png")
    shot(page, "10b_result_graded_full.png", full=True)
    # Pending result (DS210 Data Science Midterm)
    page.goto(BASE + "/app/results", wait_until="networkidle"); page.wait_for_timeout(900)
    page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Data Science Midterm").get_by_role("button", name="View submission").click()
    page.wait_for_url("**/app/results/*", timeout=15000); page.wait_for_load_state("networkidle"); page.wait_for_timeout(1000)
    shot(page, "11_result_pending.png")

    # Timed exam UI (start attempt, answer two questions, show submit modal, then leave without submitting)
    page.goto(BASE + "/app/exams/2/take", wait_until="networkidle"); page.wait_for_timeout(1500)
    page.locator(".answer-option").first.click(); page.wait_for_timeout(300)
    page.locator(".exam-nav-btn").nth(1).click(); page.wait_for_timeout(250)
    page.locator(".answer-option").first.click(); page.wait_for_timeout(300)
    page.locator(".exam-nav-btn").nth(0).click(); page.wait_for_timeout(400)
    shot(page, "12_exam_taking.png")
    page.locator(".exam-topbar-right .ant-btn-primary").click(); page.wait_for_timeout(600)
    shot(page, "13_exam_submit_modal.png")
    page.get_by_role("button", name="Keep working").click(); page.wait_for_timeout(1600)

    page.goto(BASE + "/app/live", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "14_live_sessions.png")
    page.goto(BASE + "/app/live/1/room", wait_until="networkidle"); page.wait_for_timeout(1600)
    shot(page, "15_live_room_student.png")
    page.locator(".live-tab").nth(1).click(); page.wait_for_timeout(600)
    shot(page, "15b_live_room_qa.png")
    page.locator(".live-tab").nth(2).click(); page.wait_for_timeout(600)
    shot(page, "15c_live_room_people.png")
    # Real state sync: mute mic, turn camera off and raise hand as the student.
    page.get_by_role("button", name="Mute microphone").click(); page.wait_for_timeout(500)
    page.get_by_role("button", name="Turn camera off").click(); page.wait_for_timeout(500)
    page.get_by_role("button", name="Raise hand").click(); page.wait_for_timeout(900)
    shot(page, "15d_live_room_controls.png")

    page.goto(BASE + "/app/notifications", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "16_notifications_student.png")
    page.goto(BASE + "/app/profile", wait_until="networkidle"); page.wait_for_timeout(900)
    shot(page, "17_profile.png")

    # 403 and 404
    page.goto(BASE + "/app/admin/users", wait_until="networkidle"); page.wait_for_timeout(800)
    shot(page, "18_forbidden_403.png")
    page.goto(BASE + "/this-page-does-not-exist", wait_until="networkidle"); page.wait_for_timeout(700)
    shot(page, "19_not_found_404.png")
    student_storage = page.evaluate("() => ({token: localStorage.getItem('starclass_token'), user: localStorage.getItem('starclass_user')})")
    ctx.close()

    # ------------------------------------------------------------------ Withheld result (student with a pending/withheld midterm attempt)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    login_credentials(page, "sofia.garcia@student.starclass.edu", "Student@123")
    page.goto(BASE + "/app/results", wait_until="networkidle"); page.wait_for_timeout(1100)
    page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="Midterm Exam: Data Structures").first.get_by_role("button", name="View status").click()
    page.wait_for_url("**/app/results/*", timeout=15000); page.wait_for_load_state("networkidle"); page.wait_for_timeout(1000)
    shot(page, "50_result_withheld.png")
    ctx.close()

    # ------------------------------------------------------------------ Teacher workspace
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    login(page, "teacher")
    shot(page, "20_teacher_dashboard.png")
    shot(page, "20b_teacher_dashboard_full.png", full=True)
    search_shot(page, "agile", "49_global_search_teacher.png")

    page.goto(BASE + "/app/manage/courses", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "21_teacher_courses.png")
    page.get_by_role("button", name="New course").first.click(); page.wait_for_timeout(600)
    modal = page.locator(".ant-modal")
    modal.locator("#title").fill("Cloud Security Essentials")
    modal.locator("#code").fill("CS410")
    modal.locator("#description").fill("Learn practical cloud security foundations: identity, least privilege, network segmentation, logging and incident response in modern cloud environments.")
    modal.locator(".color-swatch").filter(has_text="teal").click(); page.wait_for_timeout(300)
    shot(page, "22_course_modal.png")
    modal.get_by_role("button", name="Cancel").click(); page.wait_for_timeout(400)

    page.goto(BASE + "/app/manage/courses/1", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "23_manage_course.png")
    page.locator(".detail-tab").filter(has_text="Announcements").click(); page.wait_for_timeout(500)
    shot(page, "23b_manage_course_announcements.png")

    page.goto(BASE + "/app/questions", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "24_question_bank.png")
    page.get_by_role("button", name="New question").first.click(); page.wait_for_timeout(700)
    drawer = page.locator(".ant-drawer")
    drawer.locator("#stem").fill("Which data structure is best suited for implementing an LRU cache with O(1) average operations?")
    drawer.get_by_placeholder("Option A").fill("Hash map combined with a doubly linked list")
    drawer.get_by_placeholder("Option B").fill("Binary search tree")
    drawer.get_by_placeholder("Option C").fill("Queue")
    drawer.get_by_placeholder("Option D").fill("Stack")
    drawer.get_by_role("button", name="Mark option A as correct").click()
    drawer.locator("#explanation").fill("The hash map locates nodes in O(1), while the doubly linked list maintains recency order and supports O(1) moves and removals.")
    page.wait_for_timeout(400)
    shot(page, "25_question_drawer.png")
    drawer.get_by_role("button", name="Cancel").click(); page.wait_for_timeout(500)

    page.goto(BASE + "/app/manage/exams", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "26_teacher_exams.png")

    page.goto(BASE + "/app/manage/exams/21", wait_until="networkidle"); page.wait_for_timeout(1300)
    shot(page, "27_exam_builder.png")

    page.goto(BASE + "/app/manage/exams/2/attempts", wait_until="networkidle"); page.wait_for_timeout(1400)
    shot(page, "28_exam_attempts.png")
    page.locator(".ant-table-tbody tr.ant-table-row").filter(has_text="In progress").first.scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "28b_exam_attempts_monitor.png")
    page.get_by_role("button", name="Grade now").first.click(); page.wait_for_timeout(1200)
    shot(page, "29_grade_drawer.png")
    page.locator(".ant-drawer-close").click(); page.wait_for_timeout(500)

    page.goto(BASE + "/app/manage/live", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "30_manage_live.png")

    page.goto(BASE + "/app/live/1/room", wait_until="networkidle"); page.wait_for_timeout(1600)
    shot(page, "31_live_room_host.png")
    page.locator(".live-tab").nth(2).click(); page.wait_for_timeout(3600)
    shot(page, "31b_live_room_host_people.png")
    page.goto(BASE + "/app/live/3/room", wait_until="networkidle"); page.wait_for_timeout(1300)
    shot(page, "32_live_room_waiting_host.png")
    ctx.close()

    # ------------------------------------------------------------------ New teacher workspace (Alex Morgan · CS305 + DB230)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    login_credentials(page, "alex.morgan@starclass.edu", "Teacher@123")
    shot(page, "52_new_teacher_dashboard.png")
    ctx.close()

    # ------------------------------------------------------------------ Fresh student (empty dashboard)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(f"{BASE}/register", wait_until="networkidle"); page.wait_for_timeout(600)
    page.get_by_label("Full name").fill("Fresh Demo Student")
    page.get_by_label("Email address").fill(f"fresh.capture.{int(time.time())}@student.starclass.edu")
    page.get_by_label("Student number (optional)").fill(f"SC{str(int(time.time()))[-6:]}")
    page.get_by_label("Password", exact=True).fill("FreshPass@123")
    page.get_by_label("Confirm password").fill("FreshPass@123")
    page.get_by_role("button", name="Create student account").click()
    page.wait_for_url("**/app/dashboard", timeout=20000)
    page.wait_for_load_state("networkidle"); page.wait_for_timeout(3200)
    shot(page, "53_fresh_student_empty.png")
    shot(page, "53b_fresh_student_empty_full.png", full=True)
    ctx.close()

    # ------------------------------------------------------------------ Admin workspace
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    login(page, "admin")
    page.wait_for_timeout(700)
    shot(page, "40_admin_dashboard.png")
    shot(page, "40b_admin_dashboard_full.png", full=True)
    search_shot(page, "Rachel", "49b_global_search_admin.png")

    page.goto(BASE + "/app/admin/users", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "41_admin_users.png")
    page.get_by_role("button", name="Add user").first.click(); page.wait_for_timeout(600)
    shot(page, "42_admin_user_modal.png")
    page.keyboard.press("Escape"); page.wait_for_timeout(500)

    page.goto(BASE + "/app/admin/reports", wait_until="networkidle"); page.wait_for_timeout(1600)
    shot(page, "43_admin_reports.png")
    shot(page, "43b_admin_reports_full.png", full=True)

    page.goto(BASE + "/app/manage/courses", wait_until="networkidle"); page.wait_for_timeout(1000)
    shot(page, "44_admin_courses.png")
    ctx.close()

    # ------------------------------------------------------------------ Swagger UI
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto("http://127.0.0.1:5050/api/docs/", wait_until="networkidle"); page.wait_for_timeout(2400)
    shot(page, "45_swagger_docs.png")
    ctx.close()

    # ------------------------------------------------------------------ Mobile responsive captures
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    page = ctx.new_page()
    page.goto(BASE + "/", wait_until="networkidle"); page.wait_for_timeout(1200)
    shot(page, "46_mobile_landing.png")
    page.goto(BASE + "/login", wait_until="networkidle")
    page.evaluate(
        "([token, user]) => { localStorage.setItem('starclass_token', token); localStorage.setItem('starclass_user', user); }",
        [student_storage["token"], student_storage["user"]],
    )
    page.goto(BASE + "/app/dashboard", wait_until="networkidle"); page.wait_for_timeout(1500)
    shot(page, "47_mobile_dashboard.png")
    ctx.close()

    browser.close()
print("All screenshots captured")

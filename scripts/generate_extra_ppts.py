"""Generate the extra teacher/classmate presentation decks for StarClass v1.2:

  docs/Project_Phase_Report.pptx      — Phase 1 → Phase 5 report (12 slides, 16:9, notes)
  docs/10min_Representation.pptx      — Best-of 10-minute representation deck (12 slides, 16:9, notes)

Run after screenshots exist:
    python scripts/generate_extra_ppts.py
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SHOTS = DOCS / "screenshots"
DIAGRAMS = DOCS / "diagrams"

NAVY = RGBColor(0x10, 0x0E, 0x2B)
NAVY_2 = RGBColor(0x1B, 0x18, 0x4A)
INDIGO = RGBColor(0x5B, 0x4B, 0xFF)
INDIGO_SOFT = RGBColor(0xEE, 0xEC, 0xFF)
VIOLET = RGBColor(0x7C, 0x5C, 0xFF)
TEAL = RGBColor(0x0D, 0x94, 0x88)
TEAL_SOFT = RGBColor(0xE3, 0xF6, 0xF4)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_SOFT = RGBColor(0xFF, 0xF3, 0xDD)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
GREEN_SOFT = RGBColor(0xE7, 0xF8, 0xEF)
ROSE = RGBColor(0xBE, 0x12, 0x3C)
ROSE_SOFT = RGBColor(0xFF, 0xE9, 0xEE)
INK = RGBColor(0x17, 0x1B, 0x36)
TEXT = RGBColor(0x34, 0x40, 0x54)
MUTED = RGBColor(0x66, 0x70, 0x85)
LIGHT = RGBColor(0xF5, 0xF6, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xE4, 0xE7, 0xF1)
FONT = "Segoe UI"


def new_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def rect(slide, x, y, w, h, fill, line=None, radius=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line_w=1):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    return shp


def textbox(slide, x, y, w, h, text, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, line_spacing=1.12, font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def rich(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for idx, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = para.get("line_spacing", 1.12)
        p.space_after = Pt(para.get("space_after", 4))
        p.alignment = para.get("align", PP_ALIGN.LEFT)
        for txt, size, color, bold in para["runs"]:
            run = p.add_run()
            run.text = txt
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.bold = bold
    return tb


def bullets(slide, x, y, w, h, items, size=12.5, color=TEXT, marker_color=INDIGO, gap=8, line_spacing=1.16):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = line_spacing
        mark = p.add_run()
        mark.text = "●  "
        mark.font.name = FONT
        mark.font.size = Pt(max(7, size - 4))
        mark.font.color.rgb = marker_color
        run = p.add_run()
        if isinstance(item, tuple):
            run.text = item[0]
            run.font.bold = True
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.color.rgb = INK
            rest = p.add_run()
            rest.text = " " + item[1]
            rest.font.name = FONT
            rest.font.size = Pt(size)
            rest.font.color.rgb = color
        else:
            run.text = item
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.color.rgb = color
    return tb


def pill(slide, x, y, w, h, text, fill, color, size=10, bold=True):
    rect(slide, x, y, w, h, fill, None, radius=0.5)
    textbox(slide, x, y, w, h, text, size=size, color=color, bold=bold, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def add_image(slide, path, x, y, w, h, caption=None):
    path = Path(path)
    rect(slide, x - 0.05, y - 0.05, w + 0.10, h + 0.10, WHITE, LINE, radius=0.04, line_w=0.75)
    with Image.open(path) as img:
        iw, ih = img.size
    ratio = iw / ih
    if ratio > w / h:
        dw, dh = w, w / ratio
    else:
        dh, dw = h, h * ratio
    dx, dy = x + (w - dw) / 2, y + (h - dh) / 2
    slide.shapes.add_picture(str(path), Inches(dx), Inches(dy), Inches(dw), Inches(dh))
    if caption:
        textbox(slide, x, y + h + 0.08, w, 0.26, caption, size=9.6, color=MUTED, align=PP_ALIGN.CENTER)


def icon_circle(slide, x, y, d, fill, label, color, size=12):
    rect(slide, x, y, d, d, fill, None, radius=0.5, shape=MSO_SHAPE.OVAL)
    textbox(slide, x, y, d, d, label, size=size, color=color, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def content_slide(prs, kicker, title, page, total, accent=INDIGO):
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    rect(s, 0, 0, 13.333, 0.09, accent, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.55, 0.30, 10.5, 0.25, kicker.upper(), size=10.5, color=accent, bold=True)
    textbox(s, 0.55, 0.55, 12.2, 0.6, title, size=24.5, color=INK, bold=True)
    rect(s, 0.55, 7.08, 12.23, 0.012, LINE, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.55, 7.16, 8.0, 0.22, "StarClass · Smart Learning Platform · Software Project Development Training · v1.2", size=8.3, color=MUTED)
    textbox(s, 11.1, 7.16, 1.68, 0.22, f"{page:02d} / {total:02d}", size=8.3, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def stat_card(s, x, y, w, h, big, label, sub, color, tint):
    rect(s, x, y, w, h, WHITE, LINE, radius=0.07)
    rect(s, x, y, 0.09, h, color, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.24, y + 0.16, w - 0.4, 0.5, big, size=26, color=color, bold=True)
    textbox(s, x + 0.24, y + 0.68, w - 0.4, 0.28, label, size=11.5, color=INK, bold=True)
    textbox(s, x + 0.24, y + 0.94, w - 0.4, 0.42, sub, size=9.2, color=TEXT, line_spacing=1.1)


def title_slide(prs, kicker, title, subtitle, foot_left, foot_right):
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    rect(s, 9.5, -1.6, 5.2, 5.2, NAVY_2, None, shape=MSO_SHAPE.OVAL)
    rect(s, 11.4, 4.0, 3.4, 3.4, RGBColor(0x1E, 0x1A, 0x55), None, shape=MSO_SHAPE.OVAL)
    rect(s, -1.2, 4.7, 3.2, 3.2, RGBColor(0x17, 0x14, 0x3F), None, shape=MSO_SHAPE.OVAL)
    rect(s, 0.75, 0.72, 0.55, 0.55, VIOLET, None, radius=0.28)
    textbox(s, 0.75, 0.80, 0.55, 0.4, "✦", size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, 1.45, 0.78, 4.0, 0.4, "StarClass.", size=22, color=WHITE, bold=True)
    textbox(s, 1.45, 1.13, 5.5, 0.25, "SMART LEARNING PLATFORM", size=8.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    pill(s, 0.78, 2.15, 5.0, 0.36, kicker, RGBColor(0x24, 0x20, 0x66), RGBColor(0xD9, 0xD2, 0xFF), size=9.5)
    textbox(s, 0.78, 2.7, 11.8, 1.55, title, size=42, color=WHITE, bold=True, line_spacing=1.05)
    textbox(s, 0.8, 4.55, 11.3, 0.85, subtitle, size=17, color=RGBColor(0xD4, 0xD0, 0xF5), line_spacing=1.2)
    rect(s, 0.78, 6.15, 11.8, 0.012, RGBColor(0x36, 0x32, 0x70), shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.78, 6.35, 7.4, 0.55, foot_left, size=10.2, color=RGBColor(0xA9, 0xA4, 0xD4), line_spacing=1.35)
    textbox(s, 8.4, 6.35, 4.2, 0.55, foot_right, size=10.2, color=RGBColor(0xA9, 0xA4, 0xD4), align=PP_ALIGN.RIGHT, line_spacing=1.35)
    return s


# ============================================================================
# 1) PHASE-BY-PHASE PROJECT REPORT (12 slides)
# ============================================================================
def build_phase_report():
    prs = new_prs()
    total = 12
    s = title_slide(
        prs, "SOFTWARE PROJECT DEVELOPMENT TRAINING · PHASE 1 → PHASE 5",
        "StarClass — Phase-by-Phase Project Report",
        "What we completed in every phase: requirements, design, implementation, testing and deployment.",
        "Team: StudentID1 — Member A (Backend, DB, Testing) · StudentID2 — Member B (Frontend, UX, Docs)\nTopic T-08 extended · Version 1.2 · December 2026",
        "Live app: localhost:5173 · LAN: http://<your-IP>:5173\nAPI + Swagger: :5050/api/docs/",
    )
    notes(s, "This deck documents the project phase by phase: Phase 1 requirements, Phase 2 design, Phase 3 implementation sprints, Phase 4 testing and Phase 5 deployment/documentation. Use it when the teacher asks what was done in each phase of the software lifecycle.")

    # 2
    s = content_slide(prs, "Project at a glance", "A complete learning platform delivered across 5 phases", 2, total)
    stats = [
        ("13", "Courses (12 live)", "5 complete new courses added in 1.1: SWE301, DL310, CS101, DB230, CYB220", INDIGO, INDIGO_SOFT),
        ("47", "Accounts seeded", "40 students · 6 teachers (incl. Alex Morgan & Rachel Green) · 1 admin", TEAL, TEAL_SOFT),
        ("85 / 29", "Questions / exams", "Every published course has a Midterm & Final; 56 downloadable chapter PPT decks", AMBER, AMBER_SOFT),
        ("72 + 21", "Tests passing", "pytest unit/API tests · Playwright E2E flows · 32 documented functional cases", GREEN, GREEN_SOFT),
    ]
    for i, (big, label, sub, col, tint) in enumerate(stats):
        stat_card(s, 0.55 + i * 3.12, 1.42, 2.93, 1.72, big, label, sub, col, tint)
    phases = [
        ("Phase 1", "Requirements & Planning", "SRS D-1 · 81 FR + 24 NFR · use cases · scope · feasibility", INDIGO),
        ("Phase 2", "System & Database Design", "3-tier architecture · 17-table 3NF ER · 79 API operations · UI design system", TEAL),
        ("Phase 3", "Implementation (3 sprints)", "Core platform → assessment/live/search → content & PPT packs", AMBER),
        ("Phase 4", "Testing & Quality", "72 pytest · 21 Playwright E2E · 32 functional cases · 12 bugs fixed", ROSE),
        ("Phase 5", "Deployment & Docs", "Swagger/Postman · README · PDFs · phone/laptop LAN access · ZIP", GREEN),
    ]
    for i, (phase, head, body, col) in enumerate(phases):
        x = 0.55 + i * 2.46
        rect(s, x, 3.55, 2.3, 3.2, WHITE, LINE, radius=0.08)
        rect(s, x, 3.55, 2.3, 0.1, col, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.2, 3.82, 1.9, 0.3, phase.upper(), size=10, color=col, bold=True)
        textbox(s, x + 0.2, 4.18, 1.95, 0.6, head, size=13, color=INK, bold=True, line_spacing=1.05)
        textbox(s, x + 0.2, 4.88, 1.95, 1.65, body, size=9.4, color=TEXT, line_spacing=1.22)
        icon_circle(s, x + 0.2, 6.22, 0.36, tint_col(col), "✓", col, size=11)
    notes(s, "At a glance: 13 courses, 47 seeded accounts, 85 questions, 29 exams, 56 chapter PPT decks, 72 pytest tests and 21 Playwright browser flows. The bottom strip shows the five phases we will now explain.")

    # 3 Phase 1
    s = content_slide(prs, "Phase 1 · Requirements & planning", "Phase 1 — What the system must do", 3, total, INDIGO)
    cards = [
        ("Topic & scope", "T-08 Online Quiz & Self-Assessment extended into a Chaoxing-style learning platform with 3 roles and 6 core modules.", INDIGO, INDIGO_SOFT),
        ("SRS (D-1)", "81 numbered functional requirements + 24 non-functional requirements, permission matrix, 7 use cases and glossary.", TEAL, TEAL_SOFT),
        ("Users & goals", "Students learn & take exams; teachers author, monitor and release results; admins govern accounts, content and reports.", AMBER, AMBER_SOFT),
        ("Feasibility", "Local full-stack deployment, zero external services, English UI, responsive web for laptop and phone, 10-minute demo.", ROSE, ROSE_SOFT),
    ]
    for i, (head, body, col, tint) in enumerate(cards):
        x = 0.55 + (i % 2) * 6.16
        y = 1.42 + (i // 2) * 2.5
        rect(s, x, y, 5.9, 2.28, WHITE, LINE, radius=0.07)
        rect(s, x, y, 0.1, 2.28, col, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.3, y + 0.22, 5.2, 0.34, head, size=15, color=INK, bold=True)
        textbox(s, x + 0.3, y + 0.74, 5.25, 1.25, body, size=11.5, color=TEXT, line_spacing=1.25)
    rect(s, 0.55, 6.48, 12.23, 0.44, NAVY, None, radius=0.06)
    textbox(s, 0.8, 6.56, 11.8, 0.28, "Deliverable: D-1 SRS Markdown + PDF · use-case diagram (SVG/PNG) · traceability matrix · approval page",
            size=10.5, color=RGBColor(0xE5, 0xE7, 0xF3), bold=True)
    notes(s, "Phase 1 defined what we would build. We chose Topic T-08 and extended it into a learning platform. The main output was D-1 SRS with 81 functional and 24 non-functional requirements, use cases and a traceability matrix. We also checked feasibility: everything runs locally with Python and Node, no paid services are required.")

    # 4 Phase 2
    s = content_slide(prs, "Phase 2 · System & database design", "Phase 2 — Architecture, data and API design", 4, total, TEAL)
    add_image(s, DIAGRAMS / "architecture.png", 0.5, 1.4, 6.0, 3.55, "Three-tier architecture: React SPA → Flask REST API → SQLAlchemy → SQLite/MySQL")
    items = [
        ("Architecture", "Presentation (React 18 + Ant Design + Axios) · Business logic (Flask controllers → services → repositories) · Data access (SQLAlchemy ORM, FK enforcement)."),
        ("Database", "17 tables in 3NF: users, courses, enrollments, chapters (+PPT material fields), questions/options, exams, attempts/answers, live sessions/messages/participant_states, discussions, audit logs."),
        ("REST contract", "57 paths / 79 operations documented in OpenAPI 3.0.3 + Swagger UI + Postman collection (88 requests). JWT Bearer auth, unified {code,message,data} envelope."),
        ("UX design", "Design system, responsive breakpoints (1440 → 390 px), wireframes, role-aware navigation and 3 focused workspaces."),
    ]
    y = 1.42
    for i, (head, body) in enumerate(items):
        rect(s, 6.75, y, 6.03, 1.15, WHITE, LINE, radius=0.07)
        rect(s, 6.75, y, 0.09, 1.15, [TEAL, AMBER, INDIGO, ROSE][i], None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, 7.0, y + 0.11, 5.5, 0.26, head, size=11.5, color=INK, bold=True)
        textbox(s, 7.0, y + 0.39, 5.55, 0.7, body, size=8.9, color=TEXT, line_spacing=1.12)
        y += 1.25
    rect(s, 0.5, 5.5, 6.0, 0.95, WHITE, LINE, radius=0.07)
    textbox(s, 0.72, 5.62, 5.6, 0.28, "DELIVERABLES", size=9.5, color=TEAL, bold=True)
    textbox(s, 0.72, 5.94, 5.6, 0.4, "D-2 System Design + PDF · ER diagram · architecture/use-case/user-flow/wireframes · MySQL 8 DDL",
            size=9.6, color=TEXT, line_spacing=1.15)
    notes(s, "Phase 2 turned requirements into design. We produced the three-tier architecture you see on the left: React SPA, Flask REST API in controllers/services/repositories, and SQLAlchemy over SQLite with MySQL DDL included. The database has 17 normalized tables. We documented all 79 API operations in OpenAPI and Postman, and designed a responsive UI system with wireframes.")

    # 5 Phase 3 sprint 1
    s = content_slide(prs, "Phase 3 · Implementation — Sprint 1", "Sprint 1 — Core platform, accounts & content", 5, total, AMBER)
    cols = [
        ("Authentication & RBAC", ["Register / login / logout", "bcrypt password hashing", "JWT HS256 (24 h) + Axios interceptor", "3 roles + ownership checks", "Profile editing, password change", "Blocked accounts rejected"], INDIGO, INDIGO_SOFT),
        ("Courses & learning content", ["13 courses, 12 published", "Enrollment / leave + progress", "Chapters + learning notes + links", "Announcements", "Discussions + replies", "Admin course oversight"], TEAL, TEAL_SOFT),
        ("Question bank & exams", ["4 question types with dynamic options", "Difficulty, explanation, answer key", "Usage protection (no delete if used)", "Exam builder, schedule, publish/close", "Auto-grade objective questions", "Atomic manual grading + feedback"], AMBER, AMBER_SOFT),
    ]
    for i, (head, items_list, col, tint) in enumerate(cols):
        x = 0.55 + i * 4.12
        rect(s, x, 1.42, 3.92, 4.95, WHITE, LINE, radius=0.07)
        rect(s, x, 1.42, 3.92, 0.55, col, None, radius=0.07)
        textbox(s, x + 0.24, 1.57, 3.45, 0.28, head, size=13, color=WHITE, bold=True)
        bullets(s, x + 0.24, 2.18, 3.48, 3.9, items_list, size=10.8, marker_color=col, gap=10)
    note = "Sprint 1 delivered the foundation: secure JWT + bcrypt auth with RBAC, courses, chapters, enrollment, discussions, the 4-type question bank and the complete exam authoring/grading lifecycle."
    rect(s, 0.55, 6.55, 12.23, 0.38, NAVY, None, radius=0.06)
    textbox(s, 0.8, 6.62, 11.8, 0.25, note, size=9.8, color=RGBColor(0xE5, 0xE7, 0xF3))
    notes(s, note)

    # 6 Phase 3 sprint 2
    s = content_slide(prs, "Phase 3 · Implementation — Sprint 2", "Sprint 2 — Assessment controls, live state & search", 6, total, ROSE)
    add_image(s, SHOTS / "28b_exam_attempts_monitor.png", 0.5, 1.4, 6.05, 3.45, "Teacher monitor: in-progress first, 2/7 answered, +5 min extend, Force submit")
    add_image(s, SHOTS / "15d_live_room_controls.png", 6.78, 1.4, 6.0, 3.45, "Real mic / camera / hand controls sync to the host People tab within 3 s")
    cards = [
        ("Server autosave & attempt-state", "Answers upsert to attempt_answers every ~1.1 s; resume returns saved_answers; 6 s state poll reacts to teacher changes.", INDIGO),
        ("Teacher controls & release gate", "Monitor live progress, extend +5 min, force-submit from autosave; per-exam results_released masks scores until released.", ROSE),
        ("Live state & host moderation", "live_participant_states stores mic/camera/hand per user+session; host can mute/camera-off any student or Mute all.", TEAL),
        ("Global role-aware search", "Header search groups courses, exams, live sessions, staff question bank and admin user directory with role/enrolment scoping.", AMBER),
    ]
    for i, (head, body, col) in enumerate(cards):
        x = 0.55 + i * 3.1
        rect(s, x, 5.38, 2.95, 1.45, WHITE, LINE, radius=0.07)
        rect(s, x, 5.38, 0.08, 1.45, col, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.2, 5.5, 2.62, 0.28, head, size=10.8, color=INK, bold=True, line_spacing=1.0)
        textbox(s, x + 0.2, 5.82, 2.64, 0.9, body, size=8.4, color=TEXT, line_spacing=1.1)
    notes(s, "Sprint 2 added teacher-controlled assessment, synchronised live classroom state and global search. The teacher's attempts page refreshes every six seconds and lists in-progress attempts first with progress, extend and force-submit. Results are withheld by default until the teacher releases them. In live rooms, mic, camera and hand-raise are real database-backed states. Global search is server-scoped by role.")

    # 7 Phase 3 content expansion
    s = content_slide(prs, "Phase 3 · Implementation — Sprint 3", "Sprint 3 — New courses, PPT material packs & mobile access", 7, total, TEAL)
    add_image(s, SHOTS / "51_course_materials_ppts.png", 0.5, 1.4, 6.05, 3.45, "Every chapter has a downloadable PPTX lecture deck, notes and resource links")
    add_image(s, SHOTS / "52_new_teacher_dashboard.png", 6.78, 1.4, 6.0, 3.45, "New teacher Alex Morgan — CS305 & DB230, 21 students, upcoming live clinic")
    facts = [
        ("Five new complete courses", "SWE301 Software Engineering · DL310 Deep Learning · CS101 Intro to CS · DB230 Database Systems · CYB220 Cybersecurity — 5 chapters, 7 questions, Midterm & Final each."),
        ("56 PPT decks generated", "One 5-slide PPTX per chapter stored in frontend/public/course_materials; chapter cards offer direct Download PPTX buttons on desktop and phone."),
        ("New teacher & fresh students", "Alex Morgan (alex.morgan@starclass.edu / Teacher@123) owns CS305 + DB230; new registrations start with a clean empty dashboard."),
        ("LAN / phone ready", "Vite + Flask listen on 0.0.0.0; the SPA derives the API host from the page so http://<LAN-IP>:5173 works on phones and laptops."),
    ]
    for i, (head, body) in enumerate(facts):
        x = 0.55 + (i % 2) * 6.16
        y = 5.35 + (i // 2) * 0.82
        rect(s, x, y, 5.9, 0.7, WHITE, LINE, radius=0.06)
        textbox(s, x + 0.18, y + 0.08, 1.85, 0.26, head, size=9.8, color=TEAL, bold=True)
        textbox(s, x + 2.05, y + 0.07, 3.72, 0.58, body, size=8.3, color=TEXT, line_spacing=1.07)
    notes(s, "Sprint 3 expands the product for the final demo: five complete new courses, 56 downloadable PPT slide decks (one per chapter) plus notes and resource links, a new teacher Alex Morgan with two active courses, and LAN/phone access so classmates can open the app from their own devices. Existing seeded accounts look busy; newly registered students intentionally start empty.")

    # 8 Phase 4 testing
    s = content_slide(prs, "Phase 4 · Testing & QA", "Phase 4 — How we proved it works", 8, total, GREEN)
    cards = [
        ("72 / 72", "pytest tests", "16 unit + 56 API/integration tests on a fresh seeded in-memory DB per test", GREEN, GREEN_SOFT),
        ("21 / 21", "Playwright E2E flows", "All roles, withheld→released results, monitor controls, live state sync, search, CSV, guards", INDIGO, INDIGO_SOFT),
        ("32 / 32", "Functional cases", "Six-field template covering normal + abnormal paths for students, teachers and admins", TEAL, TEAL_SOFT),
        ("12 / 12", "Bugs fixed", "Every defect in D-3 bug log fixed & verified; 0 Critical/Major open at freeze", AMBER, AMBER_SOFT),
    ]
    for i, (big, label, body, col, tint) in enumerate(cards):
        stat_card(s, 0.55 + i * 3.12, 1.42, 2.93, 1.75, big, label, body, col, tint)
    rect(s, 0.55, 3.5, 6.05, 3.3, WHITE, LINE, radius=0.07)
    textbox(s, 0.8, 3.68, 5.5, 0.3, "WHAT THE SUITE COVERS", size=10, color=GREEN, bold=True)
    bullets(s, 0.8, 4.1, 5.5, 2.5, [
        "Auth, bcrypt, JWT tamper/expiry, RBAC + ownership boundaries",
        "All CRUD modules, validation errors and 409 state conflicts",
        "Exam authoring, autosave/resume, extend/force-submit, release gating",
        "Live mic/camera/hand sync + host moderation + mute-all",
        "Role-scoped search, five new courses, 56 PPT decks, fresh student dashboard",
    ], size=10.2, marker_color=GREEN, gap=8)
    rect(s, 6.8, 3.5, 5.98, 3.3, NAVY, None, radius=0.07)
    textbox(s, 7.05, 3.68, 5.4, 0.3, "EVIDENCE & BUG LOG", size=10, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    bullets(s, 7.05, 4.1, 5.35, 2.45, [
        ("pytest_results.txt", "— 72 passed, every test named"),
        ("e2e_results.json/.txt", "— 21 browser flows, screenshots"),
        ("course_report_export.csv", "— 14 rows exported by admin"),
        ("D-3 Test Report", "— 32 functional cases + 12-bug log"),
        ("Example BUG-011", "— in-progress attempts moved to first row on monitor"),
    ], size=10.2, color=RGBColor(0xE5, 0xE7, 0xF3), marker_color=RGBColor(0xFD, 0xBA, 0x74), gap=8)
    notes(s, "Phase 4 was testing. 72 pytest tests, 21 Playwright E2E flows on real Chrome, 32 functional cases and Swagger/Postman checks all pass. The bug log records 12 real defects found during development and fixed, for example seed attempts scoring zero, Swagger merging its Swagger 2 template, and the live-monitor ordering bug we found during E2E. Evidence files are included in docs/test-evidence.")

    # 9 Phase 5 deployment docs
    s = content_slide(prs, "Phase 5 · Deployment & documentation", "Phase 5 — Ready to open, demo and submit", 9, total, INDIGO)
    add_image(s, SHOTS / "45_swagger_docs.png", 0.5, 1.4, 6.0, 3.5, "Self-hosted Swagger UI — 79 operations across 57 paths")
    rights = [
        ("Runs locally", "Backend :5050 + Vite frontend :5173; `scripts/start_all.bat` or two commands."),
        ("Phone & laptop", "Both servers bind 0.0.0.0; open http://<LAN-IP>:5173 on any device on the same Wi-Fi."),
        ("Demos in one click", "Login page has quick-fill demo buttons: Student, Teacher (Daniel), New Teacher (Alex), Admin."),
        ("Documentation set", "D-1 SRS, D-2 Design, D-3 Test Report, D-4 19-slide deck, README, Viva Q&A, PDFs."),
        ("Submission", "Source + database DDL + docs + screenshots + evidence + Git history packed in submission ZIP."),
    ]
    y = 1.42
    for head, body in rights:
        rect(s, 6.78, y, 6.0, 0.76, WHITE, LINE, radius=0.06)
        icon_circle(s, 6.94, y + 0.19, 0.36, INDIGO_SOFT, "✓", INDIGO, size=10)
        textbox(s, 7.42, y + 0.1, 5.1, 0.24, head, size=10.8, color=INK, bold=True)
        textbox(s, 7.42, y + 0.35, 5.15, 0.38, body, size=8.8, color=TEXT, line_spacing=1.05)
        y += 0.84
    rect(s, 0.5, 5.57, 6.0, 1.25, NAVY, None, radius=0.07)
    textbox(s, 0.75, 5.72, 5.5, 0.28, "DELIVERABLES PACKAGE", size=9.8, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    textbox(s, 0.75, 6.03, 5.5, 0.68, "D-1 SRS · D-2 Design · D-3 Test Report · D-4 Slides · D-5 README & source · PDFs · 62 screenshots · course material PPTs · 56-chapter PPT folder · CI-style evidence logs",
            size=9.8, color=RGBColor(0xE5, 0xE7, 0xF3), line_spacing=1.22)
    notes(s, "Phase 5 prepared delivery. Everything runs locally with two processes, Swagger UI is self-hosted, the login page has quick-fill demo buttons, and both servers bind all interfaces so phones on the same Wi-Fi can open the web app. All documents, PDFs, PPTs, 62 screenshots, 56 chapter PPT decks and test evidence are included in the zip.")

    # 10 demo accounts
    s = content_slide(prs, "Demo accounts & what to show", "Ready-to-use logins and what each person sees", 10, total, AMBER)
    rows = [
        ("Admin", "admin@starclass.edu", "Admin@12345", "Amelia Carter — 47 users, 13 courses, reports, CSV, audit", INDIGO),
        ("New teacher", "alex.morgan@starclass.edu", "Teacher@123", "Alex Morgan — CS305 + DB230, 21 students, PPTs, live clinic", TEAL),
        ("Teacher", "teacher@starclass.edu", "Teacher@123", "Daniel Chen — CS201, SWE301, CS499 draft, grading queue", TEAL),
        ("Student", "student@starclass.edu", "Student@123", "Elena Petrova — 7 courses, results, attempts, live sessions", AMBER),
        ("Student", "liam.zhang@student.starclass.edu", "Student@123", "Liam Zhang — CS201, CS305, DS210, SWE301, DB230, live", AMBER),
        ("Student", "sofia.garcia@student.starclass.edu", "Student@123", "Sofia Garcia — BUS150, CS201 (withheld result demo)", AMBER),
        ("Fresh student", "Register new account", "any ≥8 chars", "Empty dashboard: 0 courses, 0 exams — shows clean onboarding", ROSE),
    ]
    for i, (role, email, password, desc, col) in enumerate(rows):
        y = 1.38 + i * 0.76
        rect(s, 0.55, y, 12.23, 0.66, WHITE, LINE, radius=0.06)
        pill(s, 0.72, y + 0.15, 1.3, 0.34, role, tint_col(col), col, size=9)
        textbox(s, 2.18, y + 0.1, 3.25, 0.24, email, size=10.2, color=INK, bold=True)
        textbox(s, 2.18, y + 0.35, 3.25, 0.22, f"Password: {password}", size=8.8, color=MUTED)
        textbox(s, 5.55, y + 0.18, 7.05, 0.34, desc, size=9.8, color=TEXT)
    notes(s, "These are the demo accounts. Admin sees the whole platform. New teacher Alex Morgan has two ongoing courses, CS305 and DB230, with question banks, exams, PPT materials and a scheduled live clinic. Daniel teaches CS201, SWE301 and the CS499 draft. Elena has 7 enrolled courses and ongoing activity, Liam and Sofia show other student histories, and a newly registered student sees the fresh empty dashboard.")

    # 11 challenges
    s = content_slide(prs, "Reflection", "Challenges we faced and how we solved them", 11, total, ROSE)
    rows = [
        ("No paid media / hosting infrastructure", "Everything runs locally: React/Vite + Flask + SQLite; live chat/state via 3 s polling instead of paid WebSocket/WebRTC; screen-share labelled simulated.", ROSE),
        ("Teacher controls & live-attempt ordering", "Built server autosave + attempt-state poll; E2E exposed in-progress attempts sorted behind completed rows (BUG-011). Fixed monitor sort; added +5 min extend and force-submit.", AMBER),
        ("Security boundaries across 3 roles", "Central JWT + role decorator, ownership checks and scoped search; found and fixed non-participant admin state toggle (BUG-012); 56 API tests cover 401/403/409.", INDIGO),
        ("Keeping phone + laptop responsive", "Responsive CSS grids, sidebar-to-drawer, header search dropdown, chapter PPT download buttons; tested at 1440 px and 390 px; LAN host derivation in Axios client.", TEAL),
        ("Tooling conflicts & Swagger spec", "Moved API to port 5050 after local conflict (BUG-009); stripped Flasgger Swagger-2 defaults so 79 OpenAPI 3 ops render correctly (BUG-008).", GREEN),
    ]
    for i, (head, body, col) in enumerate(rows):
        y = 1.42 + i * 1.05
        rect(s, 0.55, y, 12.23, 0.94, WHITE, LINE, radius=0.07)
        rect(s, 0.55, y, 0.1, 0.94, col, None, shape=MSO_SHAPE.RECTANGLE)
        icon_circle(s, 0.82, y + 0.2, 0.52, tint_col(col), str(i + 1), col, size=14)
        textbox(s, 1.55, y + 0.14, 3.35, 0.68, head, size=12, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, 5.1, y + 0.13, 7.45, 0.7, body, size=9.8, color=TEXT, line_spacing=1.12, anchor=MSO_ANCHOR.MIDDLE)
    notes(s, "These are the main engineering challenges. We kept everything local, used polling for chat and state, designed proper server-side authorization and fixed real bugs from our bug log. We also solved practical problems like port conflicts, Swagger rendering and responsive layouts for phones and laptops.")

    # 12 conclusion
    s = content_slide(prs, "Conclusion", "Outcome, lessons learned & next steps", 12, total, GREEN)
    rect(s, 0.55, 1.42, 6.0, 5.25, WHITE, LINE, radius=0.07)
    textbox(s, 0.82, 1.62, 5.4, 0.3, "WHAT WE DELIVERED", size=10.2, color=GREEN, bold=True)
    bullets(s, 0.82, 2.08, 5.4, 4.2, [
        "A complete full-stack learning platform with 3 roles and 6 modules",
        "Rich demo data: 13 courses, 5 complete new courses, 56 chapter PPT decks",
        "Teacher-controlled exams: autosave, monitor, extend, force-submit, release results",
        "Live classroom with synchronised mic/camera/hand state and host moderation",
        "Role-aware global search, responsive laptop + phone UI",
        "Strong evidence: 72 pytest, 21 E2E, 32 functional cases, 62 screenshots",
    ], size=11, marker_color=GREEN, gap=9)
    rect(s, 6.78, 1.42, 6.0, 2.45, NAVY, None, radius=0.07)
    textbox(s, 7.05, 1.62, 5.4, 0.3, "LESSONS LEARNED", size=10.2, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    bullets(s, 7.05, 2.04, 5.4, 1.7, [
        "Design the data model and API contract before coding.",
        "Enforce security and role rules on the server, never only in UI.",
        "Automate browser E2E — it catches UI/order bugs unit tests miss.",
    ], size=10.2, color=RGBColor(0xE5, 0xE7, 0xF3), marker_color=RGBColor(0xFD, 0xBA, 0x74), gap=6)
    rect(s, 6.78, 4.05, 6.0, 2.62, WHITE, LINE, radius=0.07)
    textbox(s, 7.05, 4.22, 5.4, 0.3, "FUTURE ROADMAP", size=10.2, color=TEAL, bold=True)
    bullets(s, 7.05, 4.62, 5.4, 1.9, [
        "WebRTC audio/video + screen sharing (state sync already built)",
        "WebSocket push instead of polling; cloud deployment + CI",
        "Full-text search index; file uploads for teachers; mobile PWA",
    ], size=10.2, marker_color=TEAL, gap=7)
    notes(s, "To conclude: we delivered a complete platform, a rich seeded catalog with materials and PPTs, teacher-controlled exams and live classroom state sync, all backed by strong testing evidence. The key lesson is to design the data model and secure the server first, then verify real browser flows. Next steps would be WebRTC, WebSocket push and cloud deployment.")

    out = DOCS / "Project_Phase_Report.pptx"
    prs.save(str(out))
    print("Saved", out, "slides:", len(prs.slides))


# ============================================================================
# 2) 10-MINUTE REPRESENTATION DECK (12 slides)
# ============================================================================
def build_10min_deck():
    prs = new_prs()
    total = 12
    s = title_slide(
        prs, "FINAL REPRESENTATION · 10 MINUTES",
        "StarClass — Smart Learning Platform",
        "A Chaoxing-inspired, role-based platform for courses, assessments, live classrooms and global search.",
        "Team: StudentID1 — Member A (Backend, DB, Testing) · StudentID2 — Member B (Frontend, UX, Docs)\nTopic T-08 extended · Version 1.2 · December 2026",
        "Live: http://127.0.0.1:5173 (or LAN IP)\nSwagger: http://127.0.0.1:5050/api/docs/",
    )
    notes(s, "[0:00–0:30] Good morning everyone. We are Team StudentID1 and StudentID2. Our project is StarClass, a smart learning platform inspired by Chaoxing. It brings courses, study materials, timed exams, live classrooms and administration into one role-based web application for students, teachers and administrators.")

    # 2
    s = content_slide(prs, "The problem & our solution", "Learning tools are scattered — StarClass brings everything together", 2, total, ROSE)
    cards = [
        ("Student pain", "Materials, quizzes, live classes, DEADLINES and grades are spread across chat groups, links and separate apps.", "Student", INDIGO, INDIGO_SOFT),
        ("Teacher pain", "Rebuilding quizzes by hand, grading short answers in spreadsheets and lacking control over live exams and results release.", "Teacher", TEAL, TEAL_SOFT),
        ("Admin pain", "No single, auditable view of accounts, courses, exams and live activity; manual reporting.", "Admin", AMBER, AMBER_SOFT),
    ]
    for i, (head, body, tag, col, tint) in enumerate(cards):
        x = 0.55 + i * 4.12
        rect(s, x, 1.42, 3.92, 2.75, WHITE, LINE, radius=0.07)
        rect(s, x, 1.42, 3.92, 0.09, col, None, shape=MSO_SHAPE.RECTANGLE)
        icon_circle(s, x + 0.25, 1.76, 0.52, tint, {"Student": "S", "Teacher": "T", "Admin": "A"}[tag], col, size=16)
        textbox(s, x + 0.92, 1.82, 2.8, 0.36, head, size=15, color=INK, bold=True)
        textbox(s, x + 0.25, 2.58, 3.4, 1.3, body, size=11.5, color=TEXT, line_spacing=1.25)
    rect(s, 0.55, 4.42, 12.23, 2.3, NAVY, None, radius=0.07)
    textbox(s, 0.9, 4.68, 11.5, 0.35, "OUR SOLUTION", size=11, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    bullets(s, 0.9, 5.12, 11.5, 1.5, [
        "One platform, three focused workspaces: Student, Teacher, Administrator — secured by JWT + bcrypt + role-based access control.",
        "13 courses (12 published) with lecture materials, PPT decks, question banks, timed Midterms & Finals, live classrooms and real-time analytics.",
        "Teacher-controlled assessment + synchronised live classroom state + global role-aware search — our three standout features.",
    ], size=11.5, color=RGBColor(0xE5, 0xE7, 0xF3), marker_color=RGBColor(0xFD, 0xBA, 0x74), gap=7)
    notes(s, "[0:30–1:20] The problem is fragmentation: students juggle materials and deadlines, teachers rebuild quizzes and lack control, and administrators cannot see the whole picture. Our solution is one role-based platform with three workspaces. It contains 13 courses with materials and PPT decks, question banks, timed exams, live classrooms, and two features that make it special: teacher-controlled exams and synchronised live classroom state, plus role-aware global search.")

    # 3
    s = content_slide(prs, "Project at a glance", "What we built — numbers that matter", 3, total, INDIGO)
    cards = [
        ("13", "Courses", "12 published + 1 draft · 5 complete new courses", INDIGO, INDIGO_SOFT),
        ("47", "Demo accounts", "40 students · 6 teachers · 1 admin", TEAL, TEAL_SOFT),
        ("85 / 29", "Questions / exams", "4 question types · every course has Midterm + Final", AMBER, AMBER_SOFT),
        ("56", "PPT slide decks", "One 5-slide PPTX per chapter + notes & resource links", ROSE, ROSE_SOFT),
    ]
    for i, (big, label, sub, col, tint) in enumerate(cards):
        stat_card(s, 0.55 + i * 3.12, 1.42, 2.93, 1.78, big, label, sub, col, tint)
    cards2 = [
        ("17 tables", "3NF relational schema with enforced foreign keys", TEAL),
        ("79 API ops", "57 REST paths in OpenAPI + Swagger UI + Postman", INDIGO),
        ("72 + 21", "pytest tests + Playwright browser E2E flows", GREEN),
        ("32 cases", "Documented functional test cases + 12 bugs fixed", AMBER),
    ]
    for i, (big, body, col) in enumerate(cards2):
        x = 0.55 + i * 3.12
        rect(s, x, 3.55, 2.93, 1.35, WHITE, LINE, radius=0.07)
        textbox(s, x + 0.22, 3.72, 2.5, 0.42, big, size=20, color=col, bold=True)
        textbox(s, x + 0.22, 4.24, 2.5, 0.52, body, size=9.8, color=TEXT, line_spacing=1.12)
    rect(s, 0.55, 5.25, 12.23, 1.45, NAVY, None, radius=0.07)
    textbox(s, 0.85, 5.42, 11.4, 0.28, "DELIVERABLES", size=9.8, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    textbox(s, 0.85, 5.78, 11.55, 0.65, "D-1 SRS · D-2 System Design · D-3 Test Report · D-4 19-slide Deck · D-5 README & Source · PDFs · Viva Guide · 62 Screenshots · Swagger UI · Postman · Git history",
            size=11.8, color=RGBColor(0xE5, 0xE7, 0xF3), bold=True, line_spacing=1.2)
    notes(s, "[1:20–2:00] By the numbers: 13 courses including five complete new ones, 47 seeded accounts with six teachers, 85 questions and 29 exams, 56 downloadable PPT slide decks, a 17-table database, 79 API operations, 72 automated backend tests and 21 browser E2E flows. All deliverables D-1 to D-5 are included.")

    # 4
    s = content_slide(prs, "Architecture", "Three-tier architecture with clean layers", 4, total, TEAL)
    add_image(s, DIAGRAMS / "architecture.png", 0.5, 1.38, 7.3, 5.1)
    points = [
        ("React 18 SPA", "Vite build, Ant Design, Axios JWT interceptor, Recharts; responsive on laptop & phone.", INDIGO),
        ("Flask REST API", "Controllers → services → repositories; 13 services incl. exam controls, live state, search; global envelope.", TEAL),
        ("Database", "SQLAlchemy ORM over SQLite (MySQL 8 DDL included); 17 tables in 3NF, foreign keys enforced.", AMBER),
        ("Security", "JWT HS256 + bcrypt + RBAC/ownership checks on every request; Swagger at /api/docs/.", GREEN),
    ]
    y = 1.42
    for head, body, col in points:
        rect(s, 7.98, y, 4.8, 1.15, WHITE, LINE, radius=0.07)
        rect(s, 7.98, y, 0.09, 1.15, col, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, 8.22, y + 0.12, 4.4, 0.28, head, size=12, color=INK, bold=True)
        textbox(s, 8.22, y + 0.42, 4.42, 0.66, body, size=9.2, color=TEXT, line_spacing=1.12)
        y += 1.25
    notes(s, "[2:00–2:50] Architecturally we follow the course's three-tier model. The React SPA never receives server HTML; it only talks REST/JSON to Flask. Flask validates the JWT, checks role and ownership in services, and accesses the database only through repositories and SQLAlchemy. The database has 17 normalized tables with foreign keys. Everything returns a unified JSON envelope and is documented in Swagger UI.")

    # 5
    s = content_slide(prs, "Database design", "17 normalized tables in Third Normal Form (3NF)", 5, total, AMBER)
    add_image(s, DIAGRAMS / "er-diagram.png", 0.42, 1.36, 8.0, 5.2)
    facts = [
        ("17 tables", "users, courses, enrollments, chapters, questions, options, exams, questions, attempts, answers, live sessions, messages, participant states, announcements, discussions, replies, audit logs."),
        ("3NF", "Options are rows, not repeating columns (1NF); surrogate keys avoid partial dependencies (2NF); facts live in one table and are referenced by FK (3NF)."),
        ("Key additions", "exams.results_released gates scores; live_participant_states stores mic/camera/hand per session+user; chapters store PPT material files."),
    ]
    for i, (head, body) in enumerate(facts):
        y = 1.4 + i * 1.78
        rect(s, 8.55, y, 4.23, 1.62, WHITE, LINE, radius=0.07)
        textbox(s, 8.76, y + 0.13, 3.8, 0.28, head, size=11.5, color=AMBER if i == 0 else TEAL, bold=True)
        textbox(s, 8.76, y + 0.45, 3.82, 1.1, body, size=8.6, color=TEXT, line_spacing=1.1)
    notes(s, "[2:50–3:30] The database has 17 related tables in third normal form. For example, question options are rows instead of repeating columns, enrollment resolves students and courses, and exam questions store per-exam points. Release 1.2 added results_released on exams, live participant state per session and user, and PPT material fields on chapters. The schema and MySQL DDL are included in the zip.")

    # 6 student & new courses
    s = content_slide(prs, "Student experience & content", "Five new courses, each with materials and PPT decks", 6, total, TEAL)
    add_image(s, SHOTS / "51_course_materials_ppts.png", 0.5, 1.4, 6.4, 3.6, "Course chapters: notes, curated links and a downloadable PPTX deck per chapter")
    add_image(s, SHOTS / "05_course_catalog.png", 6.98, 1.4, 5.8, 3.6, "Course catalog: 12 published courses with search, filters and enrollment")
    courses = ["SWE301 Software Engineering", "DL310 Deep Learning", "CS101 Intro to Computer Science", "DB230 Database Systems", "CYB220 Cybersecurity Fundamentals"]
    for i, name in enumerate(courses):
        x = 0.55 + i * 2.46
        rect(s, x, 5.42, 2.3, 0.56, WHITE, LINE, radius=0.07)
        textbox(s, x + 0.12, 5.52, 2.08, 0.38, name, size=9.8, color=INK, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 0.55, 6.16, 12.2, 0.55, "Demos: student@starclass.edu / Student@123 (7 courses, results, live sessions)  ·  fresh registration starts empty with 0 courses — onboarding is clearly separate from ongoing demo activity.",
            size=9.8, color=TEXT, align=PP_ALIGN.CENTER)
    notes(s, "[3:30–4:40] For students, each chapter has written notes, curated links and now a downloadable PowerPoint deck. There are 56 chapter decks across all courses. The catalog contains 12 published courses, including five complete new courses: Software Engineering, Deep Learning, Introduction to Computer Science, Database Systems and Cybersecurity Fundamentals. Every one has chapters, 7 questions, a Midterm and a Final. The seeded student Elena has 7 courses and ongoing results; a newly registered student starts with a clean empty dashboard.")

    # 7 teacher controls
    s = content_slide(prs, "Teacher controls", "Teacher-controlled exams: monitor, extend, force-submit, release", 7, total, INDIGO)
    add_image(s, SHOTS / "28b_exam_attempts_monitor.png", 0.5, 1.4, 6.4, 3.55, "Attempts page auto-refreshes every 6 s — live attempt first with 2/7 answered, +5 min and Force submit")
    add_image(s, SHOTS / "50_result_withheld.png", 6.98, 1.4, 5.8, 3.55, "Student view while results are withheld — submission received, score locked")
    cards = [
        ("Server autosave", "Answers saved to attempt_answers every ~1.1 s; resume returns saved_answers on any device.", INDIGO),
        ("Live monitor", "Teacher sees answered progress, last activity, deadline; in-progress attempts listed first.", TEAL),
        ("Extend & force-submit", "+5 min moves deadline; student state poll updates timer. Force-submit grades autosaved answers.", AMBER),
        ("Release / withhold", "New exams default withheld. Students see score & feedback only after Release results; action audited.", ROSE),
    ]
    for i, (head, body, col) in enumerate(cards):
        x = 0.55 + i * 3.12
        rect(s, x, 5.38, 2.93, 1.45, WHITE, LINE, radius=0.07)
        rect(s, x, 5.38, 0.08, 1.45, col, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.2, 5.5, 2.6, 0.28, head, size=11, color=INK, bold=True)
        textbox(s, x + 0.2, 5.8, 2.62, 0.9, body, size=8.7, color=TEXT, line_spacing=1.1)
    notes(s, "[4:40–5:50] Our assessment feature is teacher-controlled. While a student works, answers autosave to the server. The teacher's attempts page refreshes every six seconds, lists in-progress attempts first, and offers two buttons: extend by five minutes and force-submit. The student's timer updates through a lightweight poll. Results are withheld by default, so the student sees a locked page until the teacher clicks Release results. Demos: teacher@starclass.edu / Teacher@123 or new teacher alex.morgan@starclass.edu / Teacher@123.")

    # 8 live
    s = content_slide(prs, "Live classroom", "Real chat, Q&A and synchronised mic / camera / hand state", 8, total, ROSE)
    add_image(s, SHOTS / "15d_live_room_controls.png", 0.5, 1.4, 6.3, 3.6, "Student mutes mic, turns camera off and raises hand — state chips confirm")
    add_image(s, SHOTS / "31b_live_room_host_people.png", 6.9, 1.4, 5.9, 3.6, "Host People tab: Hand raised / Muted / Camera off badges, moderation buttons & Mute all")
    cards = [
        ("Chat & Q&A polling", "Messages poll every 2.2 s with after_id cursor; host-only official answers."),
        ("State sync in 3 s", "live_participant_states stores flags per user+session; all browsers converge."),
        ("Host moderation", "Host can mute/unmute or disable camera for any student, or Mute all students."),
        ("Honest scope", "No WebRTC media streams; screen sharing remains clearly labelled simulated."),
    ]
    for i, (head, body) in enumerate(cards):
        x = 0.55 + i * 3.12
        rect(s, x, 5.42, 2.93, 1.3, WHITE, LINE, radius=0.07)
        textbox(s, x + 0.2, 5.54, 2.6, 0.26, head, size=10.8, color=INK, bold=True)
        textbox(s, x + 0.2, 5.82, 2.62, 0.8, body, size=8.8, color=TEXT, line_spacing=1.1)
    notes(s, "[5:50–6:50] The live classroom is close to Chaoxing. Students and the host join a live room with a waiting room, dark stage, Chat, Q&A and People tabs. Chat polls every 2.2 seconds. New in this release: microphone, camera and raise-hand buttons are functional state stored in the database and synchronised every 3 seconds. The host sees badges and can mute or disable a camera, or Mute all. Screen sharing is the only simulated control. Demo: student and teacher both open the live room in two browsers.")

    # 9 search & admin
    s = content_slide(prs, "Discovery & governance", "Global role-aware search + admin control", 9, total, AMBER)
    add_image(s, SHOTS / "48_global_search_student.png", 0.5, 1.4, 6.0, 3.55, "Student header search: Courses / Exams / Live sessions only, scoped to enrolment")
    add_image(s, SHOTS / "49b_global_search_admin.png", 6.78, 1.4, 6.0, 3.55, "Admin search: adds the user directory — here finding new teacher Rachel Green")
    rect(s, 0.55, 5.38, 6.0, 1.45, WHITE, LINE, radius=0.07)
    textbox(s, 0.8, 5.52, 5.5, 0.28, "HOW SEARCH STAYS SECURE", size=10.5, color=AMBER, bold=True)
    bullets(s, 0.8, 5.86, 5.5, 0.85, [
        "Single GET /api/search?q=… composes role-scoped repository queries.",
        "Teachers see own question bank; admins add users; students never see drafts or staff-only data.",
    ], size=9.2, marker_color=AMBER, gap=3, line_spacing=1.07)
    rect(s, 6.78, 5.38, 6.0, 1.45, NAVY, None, radius=0.07)
    textbox(s, 7.03, 5.52, 5.5, 0.28, "ADMIN CAPABILITIES", size=10.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    textbox(s, 7.03, 5.86, 5.5, 0.85, "47 accounts · 13 courses · 219 enrolments · reports + 14-row CSV · audit trail of release/withhold, extend, force-submit, live moderation and grading. Demo: admin@starclass.edu / Admin@12345.",
            size=9.0, color=RGBColor(0xE5, 0xE7, 0xF3), line_spacing=1.15)
    notes(s, "[6:50–7:35] The header search is role-aware. As a student I only find published courses and exams or live sessions from my enrolled courses. A teacher also finds their own question bank. An administrator also gets the user directory, like finding new teacher Rachel Green. Search is enforced on the server, not just filtered in the UI. The admin workspace gives full oversight, reports, CSV export and an audit trail.")

    # 10 security + testing
    s = content_slide(prs, "Security & quality evidence", "Security built in, quality proven with automated evidence", 10, total, GREEN)
    security = [
        ("JWT + bcrypt", "HS256 24 h token; salted bcrypt hashes never returned."),
        ("RBAC + ownership", "3 roles; 401 vs 403 vs 409; tests for cross-teacher & unenrolled access."),
        ("Masked results", "Withheld scores/answers never leak from list, detail, card or dashboard."),
        ("Search scoping", "Server-side role & enrolment filters prevent data leakage."),
        ("Audit log", "Release, extend, force-submit, live moderation and grading all recorded."),
        ("Validation", "400 errors for bad emails, dates, ranges, unsafe material filenames and JSON shapes."),
    ]
    for i, (head, body) in enumerate(security):
        x = 0.55 + (i % 2) * 6.16
        y = 1.4 + (i // 2) * 1.28
        rect(s, x, y, 5.9, 1.13, WHITE, LINE, radius=0.07)
        icon_circle(s, x + 0.2, y + 0.27, 0.48, GREEN_SOFT, "✓", GREEN, size=12)
        textbox(s, x + 0.86, y + 0.18, 4.7, 0.28, head, size=11.8, color=INK, bold=True)
        textbox(s, x + 0.86, y + 0.49, 4.78, 0.5, body, size=9.2, color=TEXT, line_spacing=1.12)
    rect(s, 0.55, 5.38, 12.23, 1.45, NAVY, None, radius=0.07)
    metrics = [("72 / 72", "pytest tests"), ("21 / 21", "Playwright E2E"), ("32 / 32", "Functional cases"), ("12 / 12", "Bugs fixed")]
    for i, (big, label) in enumerate(metrics):
        x = 0.85 + i * 3.0
        textbox(s, x, 5.58, 2.6, 0.5, big, size=27, color=WHITE, bold=True)
        textbox(s, x, 6.14, 2.6, 0.3, label, size=10.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    notes(s, "[7:35–8:40] Security is built into every layer: JWT and bcrypt authentication, role and ownership checks, validation, server-side masking of withheld results, server-side search scoping and an audit log. Quality evidence: 72 pytest tests with 56 API/integration tests, 21 Playwright browser flows, 32 documented functional cases and 12 real bugs found and fixed. All evidence files are in docs/test-evidence.")

    # 11 demo accounts & live plan
    s = content_slide(prs, "Live demo & accounts", "One-click accounts for the classroom demo", 11, total, INDIGO)
    add_image(s, SHOTS / "52_new_teacher_dashboard.png", 0.5, 1.4, 6.0, 3.55, "New teacher Alex Morgan: CS305 + DB230, 21 students, upcoming live clinic")
    add_image(s, SHOTS / "53_fresh_student_empty.png", 6.78, 1.4, 6.0, 3.55, "Fresh student: 0 courses, 0 exams — clean onboarding vs ongoing seeded activity")
    accounts = [
        ("Admin", "admin@starclass.edu", "Admin@12345", INDIGO),
        ("New Teacher", "alex.morgan@starclass.edu", "Teacher@123", TEAL),
        ("Teacher", "teacher@starclass.edu", "Teacher@123", TEAL),
        ("Student", "student@starclass.edu", "Student@123", AMBER),
        ("Student", "liam.zhang@student.starclass.edu", "Student@123", AMBER),
    ]
    for i, (role, email, pwd, col) in enumerate(accounts):
        x = 0.55 + i * 2.45
        w = 2.33
        rect(s, x, 5.38, w, 1.25, WHITE, LINE, radius=0.07)
        textbox(s, x + 0.13, 5.5, w - 0.22, 0.24, role.upper(), size=9, color=col, bold=True)
        textbox(s, x + 0.13, 5.78, w - 0.2, 0.3, email, size=7.7, color=INK, bold=True)
        textbox(s, x + 0.13, 6.12, w - 0.22, 0.24, f"Password: {pwd}", size=8.2, color=MUTED)
    notes(s, "[8:40–9:40] For the live demo: log in as Alex Morgan to show the new teacher with two active courses and downloadable PPT materials; open the CS201 Midterm attempts page as Daniel to demonstrate extend, force-submit and release; open two browsers in the live room to show mic/camera/hand sync and Mute all; then search in the header and open the Admin dashboard for reports and CSV. Finally register a fresh student to show the clean empty onboarding state. Passwords are simple demo values; placeholders for team names remain to be replaced before submission.")

    # 12 thank you
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    rect(s, 9.7, -1.8, 5.6, 5.6, NAVY_2, None, shape=MSO_SHAPE.OVAL)
    rect(s, -1.4, 4.2, 3.6, 3.6, RGBColor(0x17, 0x14, 0x3F), None, shape=MSO_SHAPE.OVAL)
    rect(s, 0.85, 0.85, 0.6, 0.6, VIOLET, None, radius=0.28)
    textbox(s, 0.85, 0.93, 0.6, 0.4, "✦", size=26, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    pill(s, 0.85, 1.85, 5.5, 0.36, "10 MINUTES · STARCLASS v1.2", RGBColor(0x25, 0x21, 0x64), RGBColor(0xD9, 0xD2, 0xFF), size=9.5)
    textbox(s, 0.85, 2.55, 11.6, 1.35, "Let's build smarter classrooms.\nQuestions?", size=44, color=WHITE, bold=True, line_spacing=1.08)
    pill(s, 0.85, 4.5, 3.55, 0.42, "Live app: http://127.0.0.1:5173", RGBColor(0x25, 0x21, 0x64), RGBColor(0xD9, 0xD2, 0xFF), size=10.5)
    pill(s, 4.6, 4.5, 4.3, 0.42, "Swagger: http://127.0.0.1:5050/api/docs/", RGBColor(0x0E, 0x3D, 0x4A), RGBColor(0xB8, 0xF3, 0xEC), size=10.5)
    rect(s, 0.85, 5.3, 11.6, 0.012, RGBColor(0x36, 0x32, 0x70), shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.85, 5.5, 11.4, 0.75, "StarClass v1.2 — Smart Learning Platform · Topic T-08 extended · Built with React 18, Ant Design, Flask, SQLAlchemy, SQLite and Playwright.\nFull documentation: README · D-1 SRS · D-2 System Design · D-3 Test Report · D-4 Slides · Viva Q&A · 10-min speaking script PDF.",
            size=10.2, color=RGBColor(0xA9, 0xA4, 0xD4), line_spacing=1.35)
    notes(s, "[9:40–10:00] To conclude: StarClass combines courses, materials, assessment, live classroom state and administration in one polished, responsive platform with strong evidence. Thank you for listening — we are ready for your questions.")

    out = DOCS / "10min_Representation.pptx"
    prs.save(str(out))
    print("Saved", out, "slides:", len(prs.slides))


def tint_col(col):
    return {INDIGO: INDIGO_SOFT, TEAL: TEAL_SOFT, AMBER: AMBER_SOFT, GREEN: GREEN_SOFT, ROSE: ROSE_SOFT}.get(col, INDIGO_SOFT)


if __name__ == "__main__":
    build_phase_report()
    build_10min_deck()

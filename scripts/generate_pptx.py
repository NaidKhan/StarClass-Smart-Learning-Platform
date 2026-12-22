"""Generate the D-4 defense presentation (16:9 PowerPoint with speaker notes) using python-pptx."""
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
OUT = DOCS / "D-4_Presentation.pptx"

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

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
TOTAL_SLIDES = 17


def add_slide():
    return prs.slides.add_slide(BLANK)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def rect(slide, x, y, w, h, fill, line=None, radius=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line_w=1):
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    else:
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
    shp.shadow.inherit = False
    return shp


def textbox(slide, x, y, w, h, text, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT, font=FONT, anchor=MSO_ANCHOR.TOP, line_spacing=1.0, space_after=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def rich_textbox(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP):
    """paragraphs: list of dicts {runs:[(text,size,color,bold)], align, space_after, bullet?}"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = para.get("align", PP_ALIGN.LEFT)
        p.space_after = Pt(para.get("space_after", 4))
        p.line_spacing = para.get("line_spacing", 1.05)
        for run_text, size, color, bold in para["runs"]:
            run = p.add_run()
            run.text = run_text
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
    return tb


def add_image(slide, path, x, y, w, h, caption=None, caption_color=MUTED, border=True):
    """Fit image preserving aspect ratio inside box; optionally draw border and caption below."""
    path = Path(path)
    if border:
        rect(slide, x - 0.05, y - 0.05, w + 0.10, h + 0.10, WHITE, LINE, radius=0.04, line_w=0.75)
    with Image.open(path) as img:
        iw, ih = img.size
    img_ratio = iw / ih
    box_ratio = w / h
    if img_ratio > box_ratio:
        dw = w
        dh = w / img_ratio
    else:
        dh = h
        dw = h * img_ratio
    dx = x + (w - dw) / 2
    dy = y + (h - dh) / 2
    slide.shapes.add_picture(str(path), Inches(dx), Inches(dy), Inches(dw), Inches(dh))
    if caption:
        textbox(slide, x, y + h + 0.08, w, 0.28, caption, size=10, color=caption_color, align=PP_ALIGN.CENTER)


def accent_bg(slide, color=INDIGO, x=0, y=0, w=13.333, h=0.075):
    rect(slide, x, y, w, h, color, None, shape=MSO_SHAPE.RECTANGLE)


def content_slide(kicker, title, page, accent=INDIGO):
    slide = add_slide()
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = LIGHT
    rect(slide, 0, 0, 13.333, 0.09, accent, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.55, 0.32, 8.0, 0.25, kicker.upper(), size=10.5, color=accent, bold=True)
    textbox(slide, 0.55, 0.56, 12.2, 0.55, title, size=25, color=INK, bold=True)
    # footer
    rect(slide, 0.55, 7.12, 12.23, 0.012, LINE, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.55, 7.19, 6.0, 0.22, "StarClass · Smart Learning Platform · Software Project Training", size=8.5, color=MUTED)
    textbox(slide, 11.3, 7.19, 1.48, 0.22, f"{page:02d} / {TOTAL_SLIDES:02d}", size=8.5, color=MUTED, align=PP_ALIGN.RIGHT)
    return slide


def pill(slide, x, y, w, h, text, fill, color, size=10, bold=True):
    rect(slide, x, y, w, h, fill, None, radius=0.5)
    textbox(slide, x, y, w, h, text, size=size, color=color, bold=bold, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def circle(slide, x, y, d, fill, line=None, line_w=1):
    return rect(slide, x, y, d, d, fill, line, shape=MSO_SHAPE.OVAL, line_w=line_w)


def icon_circle(slide, x, y, d, fill, label, color, size=14):
    circle(slide, x, y, d, fill)
    textbox(slide, x, y, d, d, label, size=size, color=color, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def chevron_arrow(slide, x, y, w, h, fill=INDIGO):
    shp = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill; shp.line.fill.background(); shp.shadow.inherit = False
    return shp


# ============================================================================
# SLIDE 1 — TITLE
# ============================================================================
s = add_slide()
s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
circle(s, 9.4, -1.6, 5.2, NAVY_2)
circle(s, 11.3, 3.9, 3.4, RGBColor(0x1E, 0x1A, 0x55))
circle(s, -1.2, 4.7, 3.2, RGBColor(0x17, 0x14, 0x3F))
rect(s, 0.75, 0.72, 0.55, 0.55, VIOLET, None, radius=0.28)
textbox(s, 0.75, 0.80, 0.55, 0.4, "✦", size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
textbox(s, 1.45, 0.78, 4.0, 0.4, "StarClass.", size=22, color=WHITE, bold=True)
textbox(s, 1.45, 1.13, 4.0, 0.25, "SMART LEARNING PLATFORM", size=8.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
pill(s, 0.78, 2.15, 4.0, 0.36, "SOFTWARE PROJECT TRAINING · FINAL DEFENSE", RGBColor(0x24, 0x20, 0x66), RGBColor(0xD9, 0xD2, 0xFF), size=9.5)
textbox(s, 0.75, 2.72, 11.9, 1.7, "StarClass — Smart Learning Platform", size=44, color=WHITE, bold=True)
textbox(s, 0.78, 3.85, 11.3, 0.9, "A Chaoxing-inspired, role-based learning platform for courses, question banks,\ntimed exams and live virtual classrooms.", size=18, color=RGBColor(0xD4, 0xD0, 0xF5), line_spacing=1.18)
for i, (label, fill, col) in enumerate([("React 18 + Ant Design", RGBColor(0x2B, 0x26, 0x75), WHITE), ("Flask REST API", RGBColor(0x0E, 0x3D, 0x4A), RGBColor(0xB8, 0xF3, 0xEC)), ("SQLite · 16 tables · 3NF", RGBColor(0x4A, 0x33, 0x10), RGBColor(0xFD, 0xE3, 0xB0)), ("JWT + bcrypt", RGBColor(0x2B, 0x26, 0x75), WHITE), ("57 pytest + 17 E2E", RGBColor(0x14, 0x3D, 0x2B), RGBColor(0xB7, 0xF0, 0xCE))]):
    pill(s, 0.78 + i * 2.43, 5.0, 2.28, 0.42, label, fill, col, size=10.5)
rect(s, 0.78, 6.15, 11.8, 0.012, RGBColor(0x36, 0x32, 0x70), None, shape=MSO_SHAPE.RECTANGLE)
textbox(s, 0.78, 6.35, 6.2, 0.6, "Team: StudentID1 — Member A (Backend & DB)  ·  StudentID2 — Member B (Frontend & UX)\nTopic T-08 extended · Version 1.0 · December 2026", size=10.5, color=RGBColor(0xA9, 0xA4, 0xD4), line_spacing=1.3)
textbox(s, 8.8, 6.35, 3.8, 0.6, "Live demo: localhost:5173\nAPI docs: localhost:5050/api/docs/", size=10.5, color=RGBColor(0xA9, 0xA4, 0xD4), align=PP_ALIGN.RIGHT, line_spacing=1.3)
notes(s, "Good morning/afternoon. We are Team [StudentID1/StudentID2] and our project is StarClass, a Chaoxing-inspired smart learning platform. It is a full-stack web application with separate student, teacher and administrator workspaces covering courses, a question bank, timed online exams and live virtual classrooms. In the next 10 minutes we will show the problem, the solution, the architecture, a live demo and our testing evidence, and then answer your questions. Both team members can explain every part of the system.")

# ============================================================================
# SLIDE 2 — AT A GLANCE / AGENDA
# ============================================================================
s = content_slide("Executive summary", "StarClass at a glance", 2)
facts = [
    ("01", "Problem", "Courses, quizzes, live classes and grades are scattered across chat groups, form tools and spreadsheets.", INDIGO, INDIGO_SOFT),
    ("02", "Solution", "One REST-driven platform: courses + question bank + timed exams + live classroom with chat/Q&A.", TEAL, TEAL_SOFT),
    ("03", "Built with", "React 18 + Ant Design + Axios frontend · Flask + SQLAlchemy REST API · SQLite 3NF (16 tables).", AMBER, AMBER_SOFT),
    ("04", "Proven by", "57/57 pytest tests · 17/17 Playwright E2E flows · 26/26 functional cases · 70 documented API operations.", GREEN, GREEN_SOFT),
]
for i, (num, head, body, col, tint) in enumerate(facts):
    x = 0.55 + i * 3.12
    rect(s, x, 1.5, 2.92, 3.55, WHITE, LINE, radius=0.06)
    rect(s, x, 1.5, 2.92, 0.09, col, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.25, 1.78, 1.2, 0.5, num, size=26, color=col, bold=True)
    textbox(s, x + 0.25, 2.38, 2.45, 0.45, head, size=19, color=INK, bold=True)
    textbox(s, x + 0.25, 2.95, 2.45, 1.8, body, size=12.5, color=TEXT, line_spacing=1.32)
rect(s, 0.55, 5.35, 12.23, 1.45, NAVY, None, radius=0.06)
textbox(s, 0.85, 5.55, 3.0, 0.3, "PRESENTATION ROADMAP", size=9.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
agenda = [("Problem & solution", "03–04"), ("Architecture & data", "06–07"), ("Live demo walkthrough", "05, 08–12"), ("Security & testing", "13–14"), ("Challenges, demo script & Q&A", "15–17")]
for i, (label, pages) in enumerate(agenda):
    x = 0.85 + i * 2.38
    textbox(s, x, 5.92, 2.2, 0.3, label, size=11.5, color=WHITE, bold=True)
    textbox(s, x, 6.24, 2.2, 0.25, f"Slides {pages}", size=9.5, color=RGBColor(0xA9, 0xA4, 0xD4))
notes(s, "This slide summarises the whole talk. The problem is fragmentation; the solution is one platform with three workspaces; the stack follows the course recommendations; and the fourth card previews our evidence: 57 pytest tests, 17 browser E2E flows and 26 functional cases, all passing after our bug fixes. We will now walk through each part.")

# ============================================================================
# SLIDE 3 — PROBLEM
# ============================================================================
s = content_slide("Problem statement", "Learning tools are fragmented — students and teachers pay the price", 3, ROSE)
problems = [
    ("For students", "Deadlines, live classes and learning materials live in different apps; students miss sessions and cannot see progress in one place.", "📚", ROSE, ROSE_SOFT),
    ("For teachers", "Rebuilding quizzes, manually marking objective questions, chasing submissions and hosting classes across separate tools wastes teaching time.", "🧑‍🏫", AMBER, AMBER_SOFT),
    ("For administrators", "No single, auditable view of accounts, courses, exams and live activity — reporting is manual and error-prone.", "🛡️", INDIGO, INDIGO_SOFT),
]
for i, (head, body, ico, col, tint) in enumerate(problems):
    x = 0.55 + i * 4.12
    rect(s, x, 1.5, 3.92, 2.7, WHITE, LINE, radius=0.06)
    icon_circle(s, x + 0.25, 1.75, 0.6, tint, ico, col, size=18)
    textbox(s, x + 0.25, 2.55, 3.4, 0.4, head, size=18, color=INK, bold=True)
    textbox(s, x + 0.25, 3.0, 3.42, 1.1, body, size=12.5, color=TEXT, line_spacing=1.3)
rect(s, 0.55, 4.5, 12.23, 1.05, INDIGO_SOFT, LINE, radius=0.06)
textbox(s, 0.85, 4.7, 11.6, 0.3, "BENCHMARK: CHAOXING (超星学习通)", size=9.5, color=INDIGO, bold=True)
textbox(s, 0.85, 4.98, 11.6, 0.4, "One role-based platform combining course content, self-assessment, examinations and live teaching — adapted to an English-language international campus.", size=13, color=INK, bold=False)
rect(s, 0.55, 5.8, 12.23, 0.92, NAVY, None, radius=0.06)
textbox(s, 0.85, 6.0, 11.5, 0.5, "Our goal: let a student learn and test, a teacher create and host, and an administrator govern — from one professional web application.", size=14, color=WHITE, bold=True)
notes(s, "We started from a real pain point. Students juggle chat groups, shared folders and separate quiz tools. Teachers rebuild questions and grade the same objective items by hand. Administrators cannot see the whole picture. Chaoxing solves this in the Chinese market by combining courses, assessments and live teaching; we built an English-language, full-stack version for this course. The goal statement at the bottom is what we will demonstrate live.")

# ============================================================================
# SLIDE 4 — SOLUTION / THREE WORKSPACES
# ============================================================================
s = content_slide("Solution overview", "One platform, three focused workspaces", 4)
roles = [
    ("Student", "indigo", "🎓", ["Browse & enroll in courses", "Read chapters, announcements, discussions", "Take timed exams with countdown & auto-save", "Review scores, answers & teacher feedback", "Join live classes, chat & ask questions"], INDIGO, INDIGO_SOFT),
    ("Teacher", "teal", "🧑‍🏫", ["Create courses, chapters & announcements", "Reusable question bank (4 question types)", "Exam builder, scheduling, publish / close", "Auto-grade objectives + manual short answers", "Host live sessions and answer Q&A"], TEAL, TEAL_SOFT),
    ("Admin", "amber", "🛡️", ["Create, edit, block or delete any account", "Oversee every course, exam, live session", "Platform reports with charts & CSV export", "Traceable audit log of key actions", "Full question bank oversight"], AMBER, AMBER_SOFT),
]
for i, (name, key, ico, items, col, tint) in enumerate(roles):
    x = 0.55 + i * 4.12
    rect(s, x, 1.48, 3.92, 4.95, WHITE, LINE, radius=0.06)
    rect(s, x, 1.48, 3.92, 0.95, col, None, radius=0.06)
    rect(s, x, 2.2, 3.92, 0.23, col, None, shape=MSO_SHAPE.RECTANGLE)
    icon_circle(s, x + 0.28, 1.68, 0.55, RGBColor(0xFF, 0xFF, 0xFF), ico, col, size=17)
    textbox(s, x + 0.98, 1.72, 2.6, 0.35, f"{name} workspace", size=17, color=WHITE, bold=True)
    textbox(s, x + 0.98, 2.06, 2.7, 0.25, "role-protected routes + API", size=9.5, color=RGBColor(0xF2, 0xF0, 0xFF), bold=False)
    for j, item in enumerate(items):
        y = 2.68 + j * 0.68
        circle(s, x + 0.3, y + 0.08, 0.16, tint)
        textbox(s, x + 0.58, y, 3.12, 0.58, item, size=11.8, color=TEXT, line_spacing=1.15)
    pill(s, x + 0.28, 6.02, 1.5, 0.28, "JWT + RBAC", tint, col, size=9)
notes(s, "StarClass has three workspaces. A student can enroll, study, take timed exams, review results and join live classes. A teacher owns courses and a reusable question bank, assembles exams, grades short answers and hosts live sessions. An administrator manages all accounts and content, exports reports and reviews the audit log. Every workspace is protected by JWT authentication and role-based access control; the navigation and available API actions change with the signed-in role.")

# ============================================================================
# SLIDE 5 — PRODUCT TOUR
# ============================================================================
s = content_slide("Product tour", "A professional, responsive experience from landing page to live classroom", 5)
add_image(s, SHOTS / "01_landing_hero.png", 0.55, 1.42, 6.9, 4.3, "Landing page — live platform statistics and featured courses from the API")
add_image(s, SHOTS / "04_student_dashboard.png", 7.65, 1.42, 5.12, 2.05, "Student dashboard — progress, pending exams, live classes")
add_image(s, SHOTS / "15_live_room_student.png", 7.65, 3.82, 5.12, 2.05, "Live classroom — dark stage + real-time chat / Q&A")
rect(s, 0.55, 6.02, 12.23, 0.88, NAVY, None, radius=0.06)
for i, (k, v) in enumerate([("22+", "pages & drawers"), ("3", "role workspaces"), ("50", "seeded questions"), ("9", "seeded live sessions"), ("16", "normalized tables")]):
    x = 0.85 + i * 2.4
    textbox(s, x, 6.13, 1.0, 0.35, k, size=17, color=RGBColor(0xC7, 0xBF, 0xFF), bold=True)
    textbox(s, x + 0.92, 6.24, 1.4, 0.25, v, size=9.5, color=RGBColor(0xB9, 0xB4, 0xD9))
notes(s, "This is what the product actually looks like. The landing page is public and loads live stats and featured courses from the REST API. After login, each role gets a dedicated dashboard — here is Elena's student dashboard with four enrolled courses, pending exams, live sessions and results. On the next slides we go deeper into the exam, grading and live classroom experiences that make StarClass feel like Chaoxing.")

# ============================================================================
# SLIDE 6 — ARCHITECTURE
# ============================================================================
s = content_slide("System design", "Three-tier architecture with clean layer separation", 6, TEAL)
add_image(s, DIAGRAMS / "architecture.png", 0.45, 1.38, 8.75, 5.15)
bullets = [
    ("Presentation layer", "React 18 SPA + Ant Design + Axios JWT interceptor. No server-side templates — the frontend consumes only REST/JSON.", INDIGO),
    ("Business logic layer", "Flask blueprints → services → repositories. Validation, ownership, grading workflows, audit logging and OpenAPI docs live here.", TEAL),
    ("Data access layer", "SQLAlchemy ORM over SQLite (MySQL DDL included). 16 tables in 3NF; foreign keys enforced with PRAGMA foreign_keys=ON.", AMBER),
    ("Contract first", "70 documented REST operations across 48 paths, unified {code, message, data} envelope and global error handlers.", GREEN),
]
for i, (head, body, col) in enumerate(bullets):
    y = 1.45 + i * 1.28
    rect(s, 9.42, y, 3.38, 1.14, WHITE, LINE, radius=0.08)
    rect(s, 9.42, y, 0.08, 1.14, col, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 9.64, y + 0.12, 3.0, 0.28, head, size=12, color=INK, bold=True)
    textbox(s, 9.64, y + 0.4, 3.02, 0.7, body, size=9.8, color=TEXT, line_spacing=1.15)
notes(s, "Architecturally we strictly follow the course's three-tier requirement. The React SPA never receives server-rendered HTML; it talks to Flask through REST/JSON using an Axios instance that attaches the JWT. In Flask a request flows through CORS, routing, the login_required decorator that validates the JWT and role, a controller, a service that contains business rules and ownership checks, and a repository that runs SQLAlchemy queries. The database enforces referential integrity. Everything returns the same JSON envelope, and we expose an OpenAPI contract with Swagger UI and a Postman collection.")

# ============================================================================
# SLIDE 7 — DATABASE
# ============================================================================
s = content_slide("Database design", "16 related tables in Third Normal Form (3NF)", 7, AMBER)
add_image(s, DIAGRAMS / "er-diagram.png", 0.42, 1.38, 9.2, 5.25)
facts = [
    ("16 tables", "users, courses, enrollments, chapters, questions, question_options, exams, exam_questions, exam_attempts, attempt_answers, live_sessions, live_messages, announcements, discussions, discussion_replies, audit_logs."),
    ("Why 3NF?", "Options are rows, not repeating columns (1NF). Surrogate keys avoid partial dependencies (2NF). Teacher/course/question facts live in one place and are referenced by FK (3NF)."),
    ("Integrity", "CASCADE for owned content, RESTRICT for teacher-owned content, SET NULL for audit/grader references. Composite UNIQUE keys prevent duplicate enrollments, exam questions and attempts."),
]
for i, (head, body) in enumerate(facts):
    y = 1.45 + i * 1.68
    rect(s, 9.82, y, 2.98, 1.52, WHITE, LINE, radius=0.08)
    textbox(s, 10.0, y + 0.13, 2.65, 0.28, head, size=12.5, color=AMBER if i == 0 else (TEAL if i == 1 else INDIGO), bold=True)
    textbox(s, 10.0, y + 0.42, 2.66, 1.05, body, size=8.9, color=TEXT, line_spacing=1.12)
notes(s, "The database has 16 related tables. We used the conceptual → logical → physical process: entities first, then keys and cardinalities, then schema.sql. The main design choices: question options are separate rows to satisfy 1NF; exam_questions resolves the many-to-many relationship between exams and questions while holding per-exam points and order; enrollments resolves students and courses; exam_attempts is unique per exam and student. We included both a SQLite schema and a MySQL 8 InnoDB script. On delete rules protect data: for example a teacher with courses cannot be deleted, while deleting an exam cascades to its attempts only after application-level guards allow it.")

# ============================================================================
# SLIDE 8 — EXAM DELIVERY
# ============================================================================
s = content_slide("Student experience", "Timed online exams: focused, fair and tamper-resistant", 8, INDIGO)
add_image(s, SHOTS / "12_exam_taking.png", 0.5, 1.4, 7.2, 4.35, "One question at a time, flagging, navigator, countdown ring, focus mode")
features = [
    ("Server-authoritative timer", "Expiry = min(start + duration, exam end); UI adjusts using server_now, turns amber/red and auto-submits at 00:00."),
    ("Auto-save & resume", "Answers and flags are saved per attempt in localStorage; refresh resumes the same attempt; graceful beforeunload warning."),
    ("Integrity signals", "Tab switches are counted and stored with the attempt; the teacher sees them in the grading view."),
    ("Safe payload", "Correct answers, option flags and explanations are never sent to the student while taking the exam."),
]
for i, (head, body) in enumerate(features):
    y = 1.45 + i * 1.16
    icon_circle(s, 7.98, y, 0.34, INDIGO_SOFT, "✓", INDIGO, size=11)
    textbox(s, 8.46, y - 0.02, 4.35, 0.28, head, size=12, color=INK, bold=True)
    textbox(s, 8.46, y + 0.26, 4.35, 0.7, body, size=9.6, color=TEXT, line_spacing=1.14)
textbox(s, 0.5, 6.05, 7.2, 0.62, "After submission: objective items are auto-graded instantly (35/45 = 77.8%), short answers stay pending until the teacher grades them, and the result page shows every answer for review.", size=10.2, color=TEXT, line_spacing=1.15)
notes(s, "The exam screen is a focused full-screen layout. The countdown is based on a deadline calculated from the server timestamp, so changing the local clock does not help. Students answer one question at a time, can flag questions, see a navigator of answered/current/flagged questions, and get a summary modal before submitting. Answers are auto-saved locally, so an accidental refresh resumes the same server-side attempt. In the background we count tab switches. On submission, objective questions are graded instantly and the result page shows the score; short answers remain pending until the teacher grades them.")

# ============================================================================
# SLIDE 9 — ASSESSMENT WORKFLOW
# ============================================================================
s = content_slide("Assessment workflow", "From attempt analytics to manual grading with feedback", 9, TEAL)
add_image(s, SHOTS / "28_exam_attempts.png", 0.5, 1.4, 6.1, 3.55, "Attempts & analytics: submissions, graded, pending, average, pass rate")
add_image(s, SHOTS / "29_grade_drawer.png", 6.77, 1.4, 6.1, 3.55, "Grading drawer: answer key, student answer, points, feedback")
steps = [("1", "Auto-grade", "Objective answers graded on submit"), ("2", "Analytics", "Counts, average, highest, pass rate"), ("3", "Manual review", "Model answer + student response side by side"), ("4", "Finalize", "All short answers graded atomically; feedback saved"), ("5", "Publish result", "Score, pass/fail and feedback shown to student")]
for i, (num, head, body) in enumerate(steps):
    x = 0.5 + i * 2.5
    rect(s, x, 5.55, 2.32, 1.2, WHITE, LINE, radius=0.08)
    icon_circle(s, x + 0.16, 5.7, 0.36, TEAL_SOFT, num, TEAL, size=11)
    textbox(s, x + 0.16, 6.1, 2.0, 0.25, head, size=11.5, color=INK, bold=True)
    textbox(s, x + 0.16, 6.36, 2.02, 0.36, body, size=8.6, color=TEXT, line_spacing=1.1)
notes(s, "This is the assessment loop. Every attempt is listed with integrity info such as tab switches, status and score, and the cards at the top show analytics: submissions, graded, pending review, average percentage and pass rate. When a teacher opens a pending attempt, the grading drawer shows each question, the correct answer, the student's response and, for short answers, a model answer. The teacher awards points and feedback for every short answer and saves. The API validates the whole grading request atomically, recomputes the total score, marks the attempt graded and records who graded it and when. The student then sees the updated result and feedback.")

# ============================================================================
# SLIDE 10 — LIVE CLASSROOM
# ============================================================================
s = content_slide("Live virtual classroom", "Real-time chat & Q&A with host controls — no external media server needed", 10, ROSE)
add_image(s, SHOTS / "15_live_room_student.png", 0.5, 1.4, 6.1, 3.6, "Student view: live stage, chat, Q&A and People tabs")
add_image(s, SHOTS / "31_live_room_host.png", 6.77, 1.4, 6.1, 3.6, "Host view: end-session controls, official answers, start/end lifecycle")
chips = [("Waiting room", "Live countdown before the host opens the room"), ("Near real-time", "Messages polled every 2.2 s; session status every 5 s"), ("Q&A workflow", "Students post questions; only the host can post answers"), ("Host lifecycle", "Scheduled → live → ended; chat becomes read-only"), ("Participants", "Host + enrolled students; active chatters highlighted")]
for i, (head, body) in enumerate(chips):
    x = 0.5 + i * 2.5
    rect(s, x, 5.5, 2.32, 1.25, WHITE, LINE, radius=0.08)
    textbox(s, x + 0.16, 5.64, 2.0, 0.26, head, size=11.5, color=INK, bold=True)
    textbox(s, x + 0.16, 5.92, 2.02, 0.72, body, size=8.8, color=TEXT, line_spacing=1.12)
notes(s, "The live classroom is one of the features that makes StarClass closest to Chaoxing. A session is scheduled with a unique meeting code. Before the host starts it, students see a waiting room with a live countdown. The host starts the session and sees a dark live stage with a presenter card and simulated microphone, camera and screen-share controls. On the right, participants use Chat and Q&A; only the host can post official answers. We implemented near real-time behaviour with polling: messages every 2.2 seconds using an after_id cursor, and session status every 5 seconds. Our E2E test opened two browsers and verified that a student message reached the host and a host answer reached the student without reloading. The host can end the session, after which history stays readable.")

# ============================================================================
# SLIDE 11 — TEACHER WORKSPACE
# ============================================================================
s = content_slide("Teacher workspace", "Course management, question bank and exam builder in one place", 11, TEAL)
add_image(s, SHOTS / "20_teacher_dashboard.png", 0.5, 1.4, 6.1, 3.55, "Teacher dashboard: courses, students, grading queue, live sessions")
add_image(s, SHOTS / "27_exam_builder.png", 6.77, 1.4, 6.1, 3.55, "Exam builder: question list, points, reordering and bank picker")
education = [("Courses & chapters", "Draft / published / archived, 8 cover themes, chapter resources, announcements, enrolled-student progress"), ("Question bank", "Single, multiple, true/false and short answer | difficulty, explanation, search, filters, usage protection"), ("Exam lifecycle", "Draft → published → closed; locked once attempts exist | builder adds, reorders, sets points from the same course bank"), ("Grading queue", "Pending count badge on dashboard + per-exam analytics and short-answer grading drawer")]
for i, (head, body) in enumerate(education):
    x = 0.5 + i * 3.12
    rect(s, x, 5.5, 2.93, 1.25, WHITE, LINE, radius=0.08)
    textbox(s, x + 0.16, 5.64, 2.6, 0.26, head, size=11.5, color=TEAL if i % 2 == 0 else INDIGO, bold=True)
    textbox(s, x + 0.16, 5.92, 2.64, 0.74, body, size=8.7, color=TEXT, line_spacing=1.12)
notes(s, "Teachers get a dashboard that shows their courses, unique students, question bank size, pending grading and average score, plus a grading queue and live sessions. The question bank supports four question types with dynamic option editing, correct-answer marking, difficulty, explanation, search and filters. Questions used in an exam cannot be deleted or change type. The exam builder lets the teacher add questions from the same course, set points, reorder and remove them, then publish; once the first student starts, questions and settings lock to protect the attempt data.")

# ============================================================================
# SLIDE 12 — ADMIN & ANALYTICS
# ============================================================================
s = content_slide("Administrator workspace", "Full governance with live analytics, reports and an audit trail", 12, AMBER)
add_image(s, SHOTS / "40_admin_dashboard.png", 0.5, 1.4, 6.1, 3.55, "Admin dashboard: users by role, enrollments, averages, recent accounts and audit activity")
add_image(s, SHOTS / "43_admin_reports.png", 6.77, 1.4, 6.1, 3.55, "Reports: course performance chart, top students, course table and CSV export")
admin_points = [("User management", "Create any role, edit, block/unblock, reset password, delete. Self-demotion/block/delete is prevented; teachers with courses cannot be deleted."), ("Oversight", "Admin can manage every course, question, exam and live session using the same management pages as teachers."), ("Reports", "Course performance table, pass rates, top students ranked by normalized average, CSV export and 12 recent audit logs."), ("Auditability", "Registrations, admin changes, course/question/exam/live mutations and grading are recorded with actor, action and time.")]
for i, (head, body) in enumerate(admin_points):
    x = 0.5 + i * 3.12
    rect(s, x, 5.5, 2.93, 1.25, WHITE, LINE, radius=0.08)
    textbox(s, x + 0.16, 5.64, 2.6, 0.26, head, size=11.5, color=AMBER, bold=True)
    textbox(s, x + 0.16, 5.92, 2.64, 0.74, body, size=8.7, color=TEXT, line_spacing=1.12)
notes(s, "The administrator workspace gives complete visibility. The dashboard shows account distribution by role, enrollments by course, average score by course, pending grading, recent accounts and audit activity. User management supports the full lifecycle with important safeguards: an admin cannot block, demote or delete their own account, there is always at least one active admin, and a teacher who still teaches courses cannot be deleted until those courses are handled. Reports aggregate course performance and top students and can be exported to CSV, which we tested in the browser download. Every key mutation is written to the audit log.")

# ============================================================================
# SLIDE 13 — SECURITY & QUALITY
# ============================================================================
s = content_slide("Security & quality", "JWT + bcrypt + RBAC + ownership checks on every request", 13, INDIGO)
flow = [("Client", "POST /login\nemail + password"), ("Verify", "bcrypt.checkpw\nagainst stored hash"), ("Issue", "JWT HS256\nsub, role, exp"), ("Attach", "Axios interceptor\nBearer <token>"), ("Guard", "login_required\nJWT + role"), ("Service", "ownership +\nstate checks")]
for i, (head, body) in enumerate(flow):
    x = 0.55 + i * 2.08
    rect(s, x, 1.5, 1.82, 1.2, WHITE, LINE, radius=0.08)
    rect(s, x, 1.5, 1.82, 0.07, INDIGO if i < 4 else TEAL, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.14, 1.68, 1.6, 0.3, head, size=12.5, color=INK, bold=True)
    textbox(s, x + 0.14, 1.99, 1.62, 0.62, body, size=9.2, color=TEXT, line_spacing=1.12)
    if i < len(flow) - 1:
        chevron_arrow(s, x + 1.87, 1.95, 0.17, 0.3, INDIGO if i < 4 else TEAL)
security_cards = [
    ("Password safety", "bcrypt with per-password salt (cost 10; 4 in tests). Never serialized. JWT payload holds only id, role, name, expiry.", INDIGO, INDIGO_SOFT),
    ("RBAC + ownership", "Student, teacher and admin decorators; service-level owner/admin checks. 401 for identity, 403 for permission, 409 for state conflicts.", TEAL, TEAL_SOFT),
    ("Input validation", "Email regex, password ≥ 8 chars / 72-byte limit, enums, date ordering, 1–100 points, URL scheme, max lengths, JSON shape validation.", AMBER, AMBER_SOFT),
    ("Exam integrity", "Answer keys stripped from student payloads; hidden when show_answers=false; tab-switch count stored; atomic grading; attempts lock exams.", ROSE, ROSE_SOFT),
    ("Audit logging", "Key actions recorded with actor, action, entity, detail, timestamp and exposed to administrators with pagination.", GREEN, GREEN_SOFT),
    ("Code quality", "Controller → Service → Repository → ORM layering, pure grading functions, environment configuration, 57 automated tests, OpenAPI contract.", INDIGO, INDIGO_SOFT),
]
for i, (head, body, col, tint) in enumerate(security_cards):
    x = 0.55 + (i % 3) * 4.12
    y = 3.03 + (i // 3) * 1.95
    rect(s, x, y, 3.92, 1.75, WHITE, LINE, radius=0.08)
    icon_circle(s, x + 0.22, y + 0.22, 0.44, tint, "✓", col, size=13)
    textbox(s, x + 0.78, y + 0.2, 2.98, 0.3, head, size=13, color=INK, bold=True)
    textbox(s, x + 0.24, y + 0.76, 3.46, 0.9, body, size=10, color=TEXT, line_spacing=1.18)
notes(s, "Security is enforced end to end. Passwords are hashed with bcrypt and a unique salt and are never returned. Login issues a signed JWT with only user id, role, name and expiry. The Axios interceptor attaches it to every request. On the backend the login_required decorator validates signature, expiry, account status and role; services then verify ownership and state rules. Validation returns 400 for bad data, 401 for identity problems, 403 for permissions and 409 for conflicts. Students never receive answer keys while taking an exam, and hidden-answer exams do not reveal correctness even after grading. Finally, audit logs give administrators traceability.")

# ============================================================================
# SLIDE 14 — TESTING EVIDENCE
# ============================================================================
s = content_slide("Quality assurance", "74 automated checks passing after fixing 10 real defects", 14, GREEN)
cards = [("57 / 57", "pytest tests", "16 unit + 41 API/integration tests, fresh seeded in-memory DB per test", GREEN, GREEN_SOFT), ("17 / 17", "Playwright E2E flows", "All three roles, two-browser live chat, grading, CSV download, guards", INDIGO, INDIGO_SOFT), ("26 / 26", "Functional test cases", "Normal + abnormal paths, both roles, six-field template with actual evidence", TEAL, TEAL_SOFT), ("10 / 10", "Bugs fixed & verified", "0 Critical / Major open at code freeze; regression suite green", AMBER, AMBER_SOFT)]
for i, (big, head, body, col, tint) in enumerate(cards):
    x = 0.55 + i * 3.12
    rect(s, x, 1.45, 2.93, 1.9, WHITE, LINE, radius=0.08)
    rect(s, x, 1.45, 0.09, 1.9, col, None, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.25, 1.65, 2.5, 0.55, big, size=30, color=col, bold=True)
    textbox(s, x + 0.25, 2.25, 2.5, 0.3, head, size=12.5, color=INK, bold=True)
    textbox(s, x + 0.25, 2.58, 2.5, 0.62, body, size=9.5, color=TEXT, line_spacing=1.15)
rect(s, 0.55, 3.62, 6.05, 3.12, WHITE, LINE, radius=0.08)
textbox(s, 0.8, 3.8, 5.5, 0.3, "WHAT WE TESTED (AUTOMATED)", size=9.5, color=INDIGO, bold=True)
test_areas = ["Unit: answer normalization, objective grading, ISO dates, bcrypt uniqueness, JWT claims/expiry/tamper", "API: auth, RBAC, ownership, course CRUD/enrollment, question validation, exam authoring/delivery/grading", "Security: hidden answers, blocked accounts, cross-teacher access, non-enrolled exam/live access, self-protection", "E2E: register → login → enroll → discussion → timed exam → grade → live chat/Q&A → admin CRUD/CSV → Swagger"]
for i, item in enumerate(test_areas):
    circle(s, 0.85, 4.32 + i * 0.58, 0.13, INDIGO)
    textbox(s, 1.08, 4.24 + i * 0.58, 5.25, 0.55, item, size=10.3, color=TEXT, line_spacing=1.15)
rect(s, 6.8, 3.62, 5.98, 3.12, NAVY, None, radius=0.08)
textbox(s, 7.05, 3.8, 5.5, 0.3, "SELECTED REAL BUGS WE FOUND AND FIXED", size=9.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
bugs = [("BUG-001", "Seed attempts scored 0 — string keys vs integer question IDs"), ("BUG-002", "Question option update hit UNIQUE(question_id, option_key)"), ("BUG-003", "Admin reports 500 — wrong aggregate column in top-students query"), ("BUG-008", "Swagger UI rejected spec merged with Flasgger Swagger 2.0 defaults")]
for i, (bid, desc) in enumerate(bugs):
    textbox(s, 7.05, 4.26 + i * 0.55, 0.85, 0.3, bid, size=9.5, color=RGBColor(0xFD, 0xBA, 0x74), bold=True)
    textbox(s, 7.95, 4.24 + i * 0.55, 4.65, 0.52, desc, size=9.6, color=RGBColor(0xE5, 0xE7, 0xF3), line_spacing=1.1)
textbox(s, 7.05, 6.47, 5.55, 0.25, "Full log: docs/test-evidence/pytest_results.txt · e2e_results.json · D-3 Test Report", size=8.5, color=RGBColor(0x9C, 0x96, 0xC8))
notes(s, "Testing is a major part of our grade and our evidence. We have 57 pytest tests: 16 unit tests for pure logic like grading, hashing, JWT and datetime handling, and 41 API/integration tests against a fresh seeded in-memory database for each test. On top of that, 17 Playwright end-to-end flows exercise the real browser UI for all three roles, including a two-browser live chat test, grading a pending attempt, CSV download and the role guard. We also documented 26 functional test cases with the six-field template. Our bug log records ten real defects we found and fixed — for example seed scores were all zero, updating question options violated a unique constraint, and Flasgger merged a Swagger 2.0 template into our OpenAPI 3 spec. All are fixed and verified, with zero critical or major bugs open at code freeze.")

# ============================================================================
# SLIDE 15 — CHALLENGES & SOLUTIONS
# ============================================================================
s = content_slide("Engineering reflection", "Challenges we faced and how we solved them", 15, ROSE)
rows = [
    ("Live classroom without media servers", "Built a realistic stage with host controls plus near real-time chat/Q&A using polling (after_id cursor, 2.2 s messages, 5 s status) and two-browser E2E verification.", ROSE, ROSE_SOFT),
    ("Protecting exam integrity after students start", "Lock exam settings/questions once any attempt exists; keep answer keys out of student payloads; snapshot grading; count tab switches; auto-submit from server-adjusted timer.", AMBER, AMBER_SOFT),
    ("Complex authorization across three roles", "Central login_required(*roles) decorator + service-level ownership helpers + API tests for every boundary (401 vs 403 vs 409) and admin self-protection.", INDIGO, INDIGO_SOFT),
    ("Keeping UI usable at 1280 px and on mobile", "Design-system CSS, responsive grids, sidebar-to-drawer conversion, compact action icon buttons with tooltips, screenshot checks at 1440 and 390 px.", TEAL, TEAL_SOFT),
    ("Tooling conflicts: port 5000 & Swagger rendering", "Moved backend default to port 5050 after a pre-existing local service conflict; stripped Flasgger's Swagger 2.0 defaults from /api/openapi.json to render a valid OpenAPI 3.0.3 UI.", GREEN, GREEN_SOFT),
]
for i, (head, body, col, tint) in enumerate(rows):
    y = 1.42 + i * 1.07
    rect(s, 0.55, y, 12.23, 0.96, WHITE, LINE, radius=0.07)
    rect(s, 0.55, y, 0.1, 0.96, col, None, shape=MSO_SHAPE.RECTANGLE)
    icon_circle(s, 0.82, y + 0.2, 0.52, tint, str(i + 1), col, size=15)
    textbox(s, 1.55, y + 0.14, 3.55, 0.7, head, size=12.2, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 5.25, y + 0.12, 7.3, 0.74, body, size=10, color=TEXT, line_spacing=1.14, anchor=MSO_ANCHOR.MIDDLE)
notes(s, "A few honest challenges. We could not rely on an external WebRTC service, so we built a convincing live stage and implemented real chat and Q&A with polling and an after_id cursor; our two-browser test proves messages flow both ways. Exam integrity required thought: once a student starts, the exam settings and questions lock, answer keys never reach the student, and grading is atomic. Authorization has many boundaries, so we centralised it in decorators and ownership helpers and tested each boundary. We also fixed real tooling issues: port 5000 was already used by another local app, so the backend runs on 5050; and Flasgger merged its own Swagger 2 fields into our spec, which we strip so Swagger UI renders our OpenAPI 3 contract.")

# ============================================================================
# SLIDE 16 — DEMO SCRIPT & CONTRIBUTIONS
# ============================================================================
s = content_slide("Defense plan", "10-minute live demo script & team contributions", 16, TEAL)
rect(s, 0.55, 1.42, 6.45, 5.25, WHITE, LINE, radius=0.08)
textbox(s, 0.8, 1.6, 5.8, 0.3, "LIVE DEMO SCRIPT (10 MINUTES)", size=9.5, color=INDIGO, bold=True)
demo = [
    ("0:00", "Landing page + platform stats from API (public overview)."),
    ("1:00", "Student: login, dashboard, catalog, enroll, course detail tabs, discussion."),
    ("3:00", "Student: start timed exam, answer, submit; show result pending review."),
    ("4:30", "Teacher: dashboard, question bank drawer, exam builder, publish."),
    ("6:00", "Teacher: grade the pending attempt with points + feedback -> student result updated."),
    ("8:00", "Live classroom: student chat reaches host; host answers Q&A; host ends session."),
    ("9:15", "Admin: dashboard charts, user block/unblock, reports + CSV export, audit log."),
    ("10:00", "Swagger UI: 70 operations; Q&A."),
]
for i, (time, step) in enumerate(demo):
    y = 2.02 + i * 0.55
    pill(s, 0.8, y, 0.72, 0.3, time, INDIGO_SOFT, INDIGO, size=9)
    textbox(s, 1.65, y + 0.01, 5.15, 0.52, step, size=10.2, color=TEXT, line_spacing=1.08)
rect(s, 7.25, 1.42, 5.53, 2.5, WHITE, LINE, radius=0.08)
textbox(s, 7.5, 1.6, 5.0, 0.3, "TEAM CONTRIBUTIONS (PLACEHOLDERS — UPDATE WITH REAL NAMES)", size=9.2, color=TEAL, bold=True)
rich_textbox(s, 7.5, 2.0, 5.05, 1.8, [
    {"runs": [("StudentID1 — Member A", 12, INK, True), ("  ·  Backend, database, testing", 10, MUTED, False)], "space_after": 2},
    {"runs": [("Flask REST API & layered architecture; 16-table 3NF schema; JWT/bcrypt/RBAC; seed data; pytest unit/API tests; OpenAPI contract & Swagger.", 10, TEXT, False)], "space_after": 8},
    {"runs": [("StudentID2 — Member B", 12, INK, True), ("  ·  Frontend, UX, documentation", 10, MUTED, False)], "space_after": 2},
    {"runs": [("React 18 + Ant Design design system; 24 page modules; exam & live-room experiences; Playwright E2E; screenshots, SRS, design report, PPT.", 10, TEXT, False)], "space_after": 0},
])
rect(s, 7.25, 4.12, 5.53, 2.55, NAVY, None, radius=0.08)
textbox(s, 7.5, 4.3, 5.0, 0.3, "DELIVERABLES IN THE ZIP", size=9.5, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
deliverables = ["D-1 SRS + use case diagram + data dictionary", "D-2 Design report: architecture, ER, API contract, wireframes", "D-3 Test report + pytest/E2E logs + bug log", "D-4 Presentation slides (this deck) + demo script", "D-5 README + full source (`frontend/`, `backend/`, `database/schema.sql`)", "Extras: Postman collection, OpenAPI, Swagger UI, 50 screenshots"]
for i, item in enumerate(deliverables):
    textbox(s, 7.5, 4.68 + i * 0.31, 5.0, 0.28, f"✓  {item}", size=9.8, color=RGBColor(0xE5, 0xE7, 0xF3))
notes(s, "For the live demo we follow a strict ten-minute script: start on the landing page, then student flows including taking and submitting an exam, then teacher question bank, exam builder and grading the pending attempt, then the live classroom with two browsers, then admin reports and user management, and finish on Swagger UI. The right side shows the contribution split. Replace the placeholder names with your real names and student IDs before submission. The zip contains all five deliverables plus the Postman collection, OpenAPI contract and screenshot gallery.")

# ============================================================================
# SLIDE 17 — Q&A / THANK YOU
# ============================================================================
s = add_slide()
s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
circle(s, 9.7, -1.8, 5.6, NAVY_2)
circle(s, -1.4, 4.2, 3.6, RGBColor(0x17, 0x14, 0x3F))
circle(s, 0.85, 0.85, 0.6, VIOLET, None)
textbox(s, 0.85, 0.93, 0.6, 0.4, "✦", size=26, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
textbox(s, 0.85, 2.0, 10.8, 0.5, "THANK YOU · QUESTIONS & ANSWERS", size=12, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
textbox(s, 0.85, 2.6, 11.6, 1.3, "Let's build smarter classrooms.\nQuestions?", size=46, color=WHITE, bold=True, line_spacing=1.08)
pill(s, 0.85, 4.55, 3.2, 0.42, "Live app: http://127.0.0.1:5173", RGBColor(0x25, 0x21, 0x64), RGBColor(0xD9, 0xD2, 0xFF), size=10.5)
pill(s, 4.2, 4.55, 3.75, 0.42, "Swagger: http://127.0.0.1:5050/api/docs/", RGBColor(0x0E, 0x3D, 0x4A), RGBColor(0xB8, 0xF3, 0xEC), size=10.5)
rect(s, 0.85, 5.35, 11.6, 0.012, RGBColor(0x36, 0x32, 0x70), None, shape=MSO_SHAPE.RECTANGLE)
textbox(s, 0.85, 5.55, 11.4, 0.6, "StarClass — Smart Learning Platform · Topic T-08 extended · Built with React 18, Ant Design, Flask, SQLAlchemy, SQLite and Playwright.\nFull documentation: README · D-1 SRS · D-2 System Design · D-3 Test Report · D-4 Slides · Viva Q&A guide.", size=10.5, color=RGBColor(0xA9, 0xA4, 0xD4), line_spacing=1.35)
notes(s, "That is StarClass. Thank you for listening. We are happy to take questions on any part of the system — architecture, database design, API contract, security, testing, or the live demo. Both team members can walk through the database schema, API logic and frontend flow, and we have our SRS, design report, test report and code available in the submission archive.")

prs.save(str(OUT))
print("Saved", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))

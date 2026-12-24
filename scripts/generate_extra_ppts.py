"""Generate bright, professional presentation decks for StarClass v1.3.

Outputs:
  docs/Project_Phase_Report.pptx  — bright 16-slide Phase 1 → Phase 5 / team report
  docs/10min_Representation.pptx  — bright 14-slide 10-minute class presentation

Both decks use light backgrounds, high-contrast dark text and saturated accent cards so they
remain readable on classroom projectors and bright rooms. Every slide has speaker notes.

Run:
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

# Bright, projector-friendly palette
BG = RGBColor(0xF7, 0xF9, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x0B, 0x12, 0x20)
TEXT = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LINE = RGBColor(0xD9, 0xE2, 0xF2)
INDIGO = RGBColor(0x43, 0x38, 0xCA)
INDIGO_T = RGBColor(0xEE, 0xF2, 0xFF)
BLUE = RGBColor(0x03, 0x69, 0xA1)
BLUE_T = RGBColor(0xE0, 0xF2, 0xFE)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_T = RGBColor(0xE6, 0xFF, 0xFA)
GREEN = RGBColor(0x15, 0x80, 0x3D)
GREEN_T = RGBColor(0xEC, 0xFD, 0xF5)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_T = RGBColor(0xFF, 0xF7, 0xED)
ROSE = RGBColor(0xBE, 0x12, 0x3C)
ROSE_T = RGBColor(0xFF, 0xF1, 0xF2)
VIOLET = RGBColor(0x6D, 0x28, 0xD9)
VIOLET_T = RGBColor(0xF5, 0xF3, 0xFF)
FONT = "Segoe UI"

TEAM = [
    ("Khattak Naid Khan", "202353080141", "Team Leader · Architecture & Backend Lead", INDIGO, INDIGO_T),
    ("Mubashir Ali", "202353080133", "Database, Backend & QA Engineer", TEAL, TEAL_T),
    ("Musab Khan", "202353080123", "Frontend & UX Engineer", AMBER, AMBER_T),
    ("Shah Daud", "202353080169", "Documentation, Presentation & QA", ROSE, ROSE_T),
]
GITHUB_PROFILE = "github.com/NaidKhan"
GITHUB_REPO = "github.com/NaidKhan/StarClass-Smart-Learning-Platform"
ASSETS = DOCS / "assets" / "team"
TEAM_PHOTOS = {
    "Khattak Naid Khan": ASSETS / "khattak_naid_khan.png",
    "Mubashir Ali": ASSETS / "mubashir_ali.png",
    "Musab Khan": ASSETS / "musab_khan.png",
    "Shah Daud": ASSETS / "shah_daud.png",
}
PROF_PHOTO = ASSETS / "prof_tan_ling.png"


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
            anchor=MSO_ANCHOR.TOP, line_spacing=1.1, font=FONT):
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


def bullets(slide, x, y, w, h, items, size=12.5, color=TEXT, marker_color=INDIGO, gap=7, line_spacing=1.14):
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
        if isinstance(item, tuple):
            head, rest = item
            r1 = p.add_run(); r1.text = head
            r1.font.name = FONT; r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = INK
            r2 = p.add_run(); r2.text = " " + rest
            r2.font.name = FONT; r2.font.size = Pt(size); r2.font.color.rgb = color
        else:
            r = p.add_run(); r.text = item
            r.font.name = FONT; r.font.size = Pt(size); r.font.color.rgb = color
    return tb


def pill(slide, x, y, w, h, text, fill, color, size=10, bold=True, line=None):
    rect(slide, x, y, w, h, fill, line, radius=0.5)
    textbox(slide, x, y, w, h, text, size=size, color=color, bold=bold, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def add_image(slide, path, x, y, w, h, caption=None):
    path = Path(path)
    rect(slide, x - 0.045, y - 0.045, w + 0.09, h + 0.09, WHITE, LINE, radius=0.035, line_w=0.9)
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
        textbox(slide, x, y + h + 0.07, w, 0.27, caption, size=9.6, color=MUTED, align=PP_ALIGN.CENTER)


def icon_circle(slide, x, y, d, fill, label, color, size=12):
    rect(slide, x, y, d, d, fill, None, radius=0.5, shape=MSO_SHAPE.OVAL)
    textbox(slide, x, y, d, d, label, size=size, color=color, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def photo_circle(slide, path, x, y, d, ring=WHITE, ring_w=0.045):
    """Circular portrait with a coloured ring border (PNG is pre-masked to a circle)."""
    rect(slide, x - ring_w, y - ring_w, d + 2 * ring_w, d + 2 * ring_w, ring, None, shape=MSO_SHAPE.OVAL)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(d), Inches(d))


def content_slide(prs, kicker, title, page, total, accent=INDIGO):
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    # bright top accent band (three colored blocks for a lively, high-contrast look)
    rect(s, 0, 0, 13.333, 0.12, accent, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 10.8, 0, 1.25, 0.12, AMBER, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 12.05, 0, 1.283, 0.12, TEAL, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 0, 0.12, 13.333, 6.96, BG, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.55, 0.34, 11.0, 0.25, kicker.upper(), size=11, color=accent, bold=True)
    textbox(s, 0.55, 0.62, 12.2, 0.62, title, size=26, color=INK, bold=True)
    rect(s, 0.55, 7.06, 12.23, 0.012, LINE, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.55, 7.14, 9.2, 0.22,
            "StarClass v1.3 · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan",
            size=8.3, color=MUTED)
    textbox(s, 11.1, 7.14, 1.68, 0.22, f"{page:02d} / {total:02d}", size=8.3, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def stat_card(s, x, y, w, h, big, label, sub, color, tint):
    rect(s, x, y, w, h, WHITE, LINE, radius=0.09)
    rect(s, x, y, w, 0.09, color, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.22, y + 0.19, w - 0.4, 0.55, big, size=27, color=color, bold=True)
    textbox(s, x + 0.22, y + 0.74, w - 0.4, 0.27, label, size=11.8, color=INK, bold=True)
    textbox(s, x + 0.22, y + 1.01, w - 0.4, h - 1.05, sub, size=9.2, color=TEXT, line_spacing=1.1)


def title_slide(prs, kicker, title, subtitle):
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = RGBColor(0xF2, 0xF6, 0xFF)
    # Bright geometric accents
    rect(s, 9.6, -1.5, 4.7, 4.7, RGBColor(0xDD, 0xE7, 0xFF), None, shape=MSO_SHAPE.OVAL)
    rect(s, 11.2, 2.8, 3.2, 3.2, RGBColor(0xFF, 0xED, 0xD5), None, shape=MSO_SHAPE.OVAL)
    rect(s, -1.1, 4.9, 3.0, 3.0, RGBColor(0xD9, 0xFA, 0xF2), None, shape=MSO_SHAPE.OVAL)
    rect(s, 0, 0, 13.333, 0.16, INDIGO, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 10.6, 0, 1.4, 0.16, AMBER, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 12.0, 0, 1.333, 0.16, TEAL, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 0.7, 0.62, 0.58, 0.58, INDIGO, None, radius=0.28)
    textbox(s, 0.7, 0.7, 0.58, 0.4, "✦", size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, 1.42, 0.66, 4.5, 0.4, "StarClass.", size=23, color=INK, bold=True)
    textbox(s, 1.42, 1.02, 6.0, 0.25, "SMART LEARNING PLATFORM · VERSION 1.3", size=8.8, color=INDIGO, bold=True)
    # Team portraits across the top-right: Naid (Leader), Mubashir, Musab, Shah Daud
    team_top = [
        ("Khattak Naid Khan", "Khattak", INDIGO),
        ("Mubashir Ali", "Mubashir", TEAL),
        ("Musab Khan", "Musab", AMBER),
        ("Shah Daud", "Shah Daud", ROSE),
    ]
    for i, (full_name, short, col) in enumerate(team_top):
        px = 8.0 + i * 1.19
        photo_circle(s, TEAM_PHOTOS[full_name], px, 0.35, 1.12, ring=col, ring_w=0.052)
        textbox(s, px - 0.14, 1.53, 1.4, 0.24, short, size=8.9, color=col, bold=True, align=PP_ALIGN.CENTER)
    pill(s, 0.72, 1.85, 5.9, 0.38, kicker, INDIGO_T, INDIGO, size=10)
    textbox(s, 0.72, 2.42, 11.8, 1.5, title, size=42, color=INK, bold=True, line_spacing=1.04)
    textbox(s, 0.75, 4.22, 11.0, 0.72, subtitle, size=15.5, color=TEXT, line_spacing=1.18)
    # team identity card
    rect(s, 0.72, 5.12, 8.55, 1.72, WHITE, RGBColor(0xC7, 0xD4, 0xFC), radius=0.07)
    textbox(s, 0.98, 5.26, 7.9, 0.26, "TEAM — SOFTWARE PROJECT DEVELOPMENT TRAINING · TOPIC T-08 EXTENDED", size=9.4, color=INDIGO, bold=True)
    lines = [
        ("Khattak Naid Khan (Team Leader, 202353080141)", INDIGO),
        ("Mubashir Ali (202353080133)", TEAL),
        ("Musab Khan (202353080123)", AMBER),
        ("Shah Daud (202353080169)", ROSE),
    ]
    for i, (label, col) in enumerate(lines):
        colx = 0.98 + (i % 2) * 4.18
        rowy = 5.62 + (i // 2) * 0.5
        rect(s, colx, rowy + 0.06, 0.12, 0.3, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, colx + 0.22, rowy + 0.04, 3.85, 0.34, label, size=11.2, color=INK, bold=True)
    rect(s, 9.45, 5.12, 3.18, 1.72, INDIGO, None, radius=0.07)
    textbox(s, 9.7, 5.28, 2.75, 0.26, "GITHUB REPOSITORY", size=9.2, color=RGBColor(0xC7, 0xD2, 0xFE), bold=True)
    textbox(s, 9.7, 5.58, 2.72, 0.62, GITHUB_REPO, size=10.2, color=WHITE, bold=True, line_spacing=1.12)
    textbox(s, 9.7, 6.25, 2.72, 0.4, "github.com/NaidKhan\n53+ commits · tags v1.0–v1.3 · CI", size=8.8,
            color=RGBColor(0xE0, 0xE7, 0xFF), line_spacing=1.15)
    textbox(s, 0.75, 6.98, 11.9, 0.28,
            "Live demo: localhost:5173 (LAN: http://<laptop-IP>:5173) · Swagger UI: localhost:5050/api/docs/ · With sincere thanks to Prof. Tan Ling (谈玲) · December 2026",
            size=8.7, color=MUTED)
    return s


def closing_slide(prs, title, subtitle, notes_text, kicker="THANK YOU · QUESTIONS & ANSWERS"):
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = RGBColor(0xF2, 0xF6, 0xFF)
    rect(s, 0, 0, 13.333, 0.16, INDIGO, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 10.6, 0, 1.4, 0.16, AMBER, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 12.0, 0, 1.333, 0.16, TEAL, shape=MSO_SHAPE.RECTANGLE)
    rect(s, 9.5, -1.7, 5.2, 5.2, RGBColor(0xDD, 0xE7, 0xFF), None, shape=MSO_SHAPE.OVAL)
    rect(s, -1.2, 4.4, 3.4, 3.4, RGBColor(0xFF, 0xED, 0xD5), None, shape=MSO_SHAPE.OVAL)
    rect(s, 10.8, 4.9, 3.6, 3.6, RGBColor(0xD9, 0xFA, 0xF2), None, shape=MSO_SHAPE.OVAL)
    icon_circle(s, 0.85, 0.8, 0.68, INDIGO, "✦", WHITE, size=22)
    textbox(s, 1.75, 0.88, 6.5, 0.34, "StarClass.", size=24, color=INK, bold=True)
    textbox(s, 1.75, 1.24, 7.0, 0.25, "SMART LEARNING PLATFORM", size=8.8, color=INDIGO, bold=True)
    pill(s, 0.85, 1.95, 5.3, 0.4, kicker, INDIGO_T, INDIGO, size=10)
    textbox(s, 0.85, 2.62, 11.6, 1.55, title, size=43, color=INK, bold=True, line_spacing=1.06)
    textbox(s, 0.85, 4.32, 11.0, 0.72, subtitle, size=16, color=TEXT, line_spacing=1.2)
    pill(s, 0.85, 5.32, 4.35, 0.46, "GitHub: github.com/NaidKhan", INDIGO, WHITE, size=11)
    pill(s, 5.42, 5.32, 6.95, 0.46, "Repository: github.com/NaidKhan/StarClass-Smart-Learning-Platform", TEAL, WHITE, size=10.2)
    rect(s, 0.85, 6.08, 11.65, 0.012, LINE, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.85, 6.16, 11.6, 0.86,
            "With sincere thanks to our course instructor, Prof. Tan Ling (谈玲), NUIST — for her inspiring teaching, guidance and encouragement.\n"
            "Team Leader: Khattak Naid Khan (202353080141) · Mubashir Ali (202353080133) · Musab Khan (202353080123) · Shah Daud (202353080169)\n"
            "Deliverables: D-1 SRS · D-2 Design · D-3 Test Report · D-4 Slides · D-5 README/Code · Project Report · Phase Report · 10-min Guide · 56 PPTX decks",
            size=8.9, color=MUTED, line_spacing=1.3)
    notes(s, notes_text)
    return s



def instructor_slide(prs, page, total):
    """Dedicated course-instructor intro + appreciation slide with her photograph."""
    s = content_slide(prs, "Our course instructor · with appreciation", "Thank you, Prof. Tan Ling (谈玲)", page, total, VIOLET)
    # Left profile card
    rect(s, 0.55, 1.35, 4.75, 5.55, WHITE, LINE, radius=0.08)
    rect(s, 0.55, 1.35, 4.75, 0.1, VIOLET, shape=MSO_SHAPE.RECTANGLE)
    photo_circle(s, PROF_PHOTO, 1.7, 1.62, 2.45, ring=VIOLET, ring_w=0.055)
    pill(s, 1.62, 4.25, 2.6, 0.32, "COURSE INSTRUCTOR", VIOLET_T, VIOLET, size=9)
    textbox(s, 0.75, 4.68, 4.35, 0.46, "Prof. Tan Ling (谈玲)", size=22.5, color=INK, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, 0.72, 5.18, 4.42, 0.3, "Professor · Supervisor of Doctorate Candidates", size=10.6, color=VIOLET, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, 0.72, 5.56, 4.42, 0.56,
            "School of Computer Science and Software\n(Public Computer Teaching Department) · NUIST",
            size=9.7, color=TEXT, align=PP_ALIGN.CENTER, line_spacing=1.16)
    textbox(s, 0.72, 6.34, 4.42, 0.32, "Software Project Development Training", size=9.2, color=MUTED, bold=True, align=PP_ALIGN.CENTER)

    # Right-top: professor profile / intro from her course slide
    rect(s, 5.55, 1.35, 7.23, 2.14, VIOLET_T, RGBColor(0xCF, 0xC6, 0xFA), radius=0.08)
    rect(s, 5.55, 1.35, 0.12, 2.14, VIOLET, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 5.86, 1.51, 6.6, 0.3, "PROFESSOR PROFILE · INTRODUCTION", size=10.2, color=VIOLET, bold=True)
    bullets(s, 5.86, 1.88, 6.66, 1.5, [
        "Professor and Supervisor of Doctorate Candidates",
        "School of Computer Science and Software (Public Computer Teaching Department) · NUIST",
        "Research: Artificial Intelligence · Intelligent IoT · Computer Vision · Deep Learning · Meteorological Big Data",
    ], size=11.4, color=TEXT, marker_color=VIOLET, gap=6, line_spacing=1.14)

    # Right-bottom: appreciation message
    rect(s, 5.55, 3.68, 7.23, 3.22, INDIGO, None, radius=0.08)
    rect(s, 5.55, 3.68, 0.13, 3.22, AMBER, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 5.9, 3.86, 6.6, 0.3, "OUR SINCERE APPRECIATION", size=10.2, color=RGBColor(0xFD, 0xE6, 0x8A), bold=True)
    textbox(s, 5.9, 4.2, 6.58, 0.86, "Thank you for your inspiring teaching, patience and guidance.", size=19.5, color=WHITE, bold=True, line_spacing=1.07)
    textbox(s, 5.9, 5.14, 6.58, 1.06,
            "Your clear explanations, thoughtful feedback and encouragement throughout this course helped us turn an idea into a complete, working platform — and taught us how to work as a real software team. We are grateful for everything you shared with us.",
            size=11.2, color=RGBColor(0xE8, 0xEC, 0xFF), line_spacing=1.22)
    textbox(s, 5.9, 6.26, 6.58, 0.26, "With gratitude — Team StarClass", size=10.6, color=RGBColor(0xFD, 0xE6, 0x8A), bold=True)
    textbox(s, 5.9, 6.53, 6.58, 0.24, "Khattak Naid Khan · Mubashir Ali · Musab Khan · Shah Daud", size=9.2, color=RGBColor(0xC7, 0xD2, 0xFE))
    notes(s, "Before we begin, we want to thank our course instructor, Prof. Tan Ling (谈玲) — Professor and Supervisor of Doctorate Candidates at the School of Computer Science and Software (Public Computer Teaching Department), NUIST. Her research covers Artificial Intelligence, Intelligent IoT, Computer Vision, Deep Learning and Meteorological Big Data. Thank you, Professor Tan Ling, for your inspiring teaching, patience, clear guidance and encouragement throughout this course — they shaped both StarClass and our growth as a software team.")
    return s


# ============================================================================
# BRIGHT 14-SLIDE 10-MINUTE REPRESENTATION DECK
# ============================================================================
def build_10min_deck():
    prs = new_prs()
    total = 14

    # 1 — Course instructor & special thanks
    s = instructor_slide(prs, 1, total)

    # 2 — Title (team portraits at the top)
    s = title_slide(
        prs,
        "FINAL REPRESENTATION · 10 MINUTES · TEAM T-08",
        "StarClass — Smart Learning Platform",
        "A bright, full-stack, role-based platform for courses, lecture PPTs, teacher-controlled timed exams, synchronised live classrooms and global search.",
    )
    notes(s, "[0:00–0:25] Good morning everyone. We are Team StarClass — Khattak Naid Khan, our team leader, and members Mubashir Ali, Musab Khan and Shah Daud. We first thank our course instructor, Prof. Tan Ling, and then present StarClass — a smart learning platform inspired by Chaoxing, available at github.com/NaidKhan.")

    # 3 — Problem & solution
    s = content_slide(prs, "Problem & solution", "Learning tools are scattered — StarClass brings them together", 3, total, ROSE)
    pains = [
        ("Student pain", "Materials, quizzes, live classes, deadlines and grades are spread across chat groups, links and separate apps.", INDIGO, INDIGO_T, "S"),
        ("Teacher pain", "Rebuilding assessments by hand, grading short answers in spreadsheets and no live control over exams or results release.", TEAL, TEAL_T, "T"),
        ("Admin pain", "No single, auditable view of accounts, courses, exams and live activity; manual reporting is slow and error-prone.", AMBER, AMBER_T, "A"),
    ]
    for i, (head, body, col, tint, letter) in enumerate(pains):
        x = 0.55 + i * 4.12
        rect(s, x, 1.45, 3.92, 2.55, WHITE, LINE, radius=0.08)
        rect(s, x, 1.45, 3.92, 0.1, col, shape=MSO_SHAPE.RECTANGLE)
        icon_circle(s, x + 0.24, 1.78, 0.56, tint, letter, col, size=17)
        textbox(s, x + 0.94, 1.86, 2.75, 0.34, head, size=15.5, color=INK, bold=True)
        textbox(s, x + 0.24, 2.58, 3.45, 1.3, body, size=12.2, color=TEXT, line_spacing=1.24)
    rect(s, 0.55, 4.25, 12.23, 2.48, INDIGO_T, RGBColor(0xB8, 0xC4, 0xFC), radius=0.08)
    rect(s, 0.55, 4.25, 0.13, 2.48, INDIGO, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.92, 4.42, 11.5, 0.34, "OUR SOLUTION — ONE PLATFORM, THREE FOCUSED WORKSPACES", size=11.5, color=INDIGO, bold=True)
    bullets(s, 0.92, 4.86, 11.5, 1.7, [
        "Student, Teacher and Administrator workspaces secured by JWT + bcrypt + role-based access control.",
        "13 courses (12 published) with notes, 56 downloadable chapter PPTX decks, question banks, Midterm & Final exams and live classrooms.",
        "Three standout features: teacher-controlled exams, real synchronised mic/camera/hand state with host moderation, and role-aware global search.",
    ], size=12.8, marker_color=INDIGO, gap=6)
    notes(s, "[0:25–1:10] The problem is fragmentation: students juggle materials and deadlines, teachers rebuild assessments and cannot supervise live exams, administrators lack one auditable view. Our solution is one role-based platform with three workspaces. It includes 13 courses with materials and PPT decks, question banks, timed exams, live classrooms, and three standout features: teacher-controlled exams, synchronised live classroom state and role-aware global search.")

    # 3 — At a glance
    s = content_slide(prs, "Project at a glance", "What we built — numbers that matter", 4, total, INDIGO)
    cards = [
        ("13", "Courses", "12 published + 1 draft · 5 complete new courses", INDIGO),
        ("47", "Seeded accounts", "40 students · 6 teachers · 1 admin", TEAL),
        ("85 / 29", "Questions / exams", "4 question types · every course has Midterm + Final", AMBER),
        ("56", "PPT slide decks", "Real 5-slide PPTX per chapter + notes & links", ROSE),
    ]
    for i, (big, label, sub, col) in enumerate(cards):
        stat_card(s, 0.55 + i * 3.12, 1.45, 2.93, 1.78, big, label, sub, col, tint_for(col))
    minis = [
        ("17 tables", "3NF relational schema, enforced FKs", TEAL),
        ("79 API ops", "57 paths in OpenAPI, Swagger UI & Postman", INDIGO),
        ("72 + 21", "72 pytest tests + 21 Playwright E2E flows", GREEN),
        ("32 cases", "Functional test cases + 12 bugs fixed", AMBER),
    ]
    for i, (big, body, col) in enumerate(minis):
        x = 0.55 + i * 3.12
        rect(s, x, 3.55, 2.93, 1.42, WHITE, LINE, radius=0.08)
        rect(s, x, 3.55, 0.09, 1.42, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.24, 3.72, 2.5, 0.46, big, size=21, color=col, bold=True)
        textbox(s, x + 0.24, 4.25, 2.55, 0.55, body, size=10, color=TEXT, line_spacing=1.12)
    rect(s, 0.55, 5.35, 12.23, 1.36, GREEN_T, RGBColor(0xA7, 0xE3, 0xC3), radius=0.08)
    textbox(s, 0.82, 5.5, 11.7, 0.28, "DELIVERABLES", size=10, color=GREEN, bold=True)
    textbox(s, 0.82, 5.84, 11.75, 0.68,
            "D-1 SRS · D-2 System Design · D-3 Test Report · D-4 19-slide Deck · D-5 README & Source\nExpanded Project Report · 16-slide Phase Report · 14-slide 10-minute Deck · Speaking Guide + 8 Q&As · Viva Guide · 56 PPTs · 62 screenshots",
            size=10.9, color=INK, bold=True, line_spacing=1.25)
    notes(s, "[1:10–1:45] By the numbers: 13 courses including five complete new ones, 47 seeded accounts with six teachers, 85 questions and 29 exams, 56 downloadable PPT slide decks, a 17-table database, 79 API operations, 72 automated backend tests and 21 browser E2E flows. All deliverables D-1 to D-5 plus the phase report, final report and speaking guide are complete.")

    # 4 — Team roles & day/phase contributions
    s = content_slide(prs, "Team roles & day/phase contributions", "Four members, five phases, one shared delivery", 5, total, TEAL)
    roles = [
        ("Khattak Naid Khan", "202353080141 · Team Leader", ["Architecture & API contract", "Auth/security, exam engine, admin", "Release, GitHub repo/CI, integration"], INDIGO, INDIGO_T),
        ("Mubashir Ali", "202353080133", ["17-table 3NF database + DDL", "Backend services, seed, PPT metadata", "72-test pytest suite & fixes"], TEAL, TEAL_T),
        ("Musab Khan", "202353080123", ["React/Ant Design, 24 pages", "Exam, live, search, PPT download UI", "Responsive phone/LAN + screenshots"], AMBER, AMBER_T),
        ("Shah Daud", "202353080169", ["SRS/Design/Test/Viva/Reports", "Diagrams & 21-flow E2E evidence", "Phase/10-min decks + speaking guide"], ROSE, ROSE_T),
    ]
    for i, (name, sid, items, col, tint) in enumerate(roles):
        x = 0.55 + i * 3.12
        rect(s, x, 1.42, 2.93, 2.85, WHITE, LINE, radius=0.08)
        rect(s, x, 1.42, 2.93, 0.1, col, shape=MSO_SHAPE.RECTANGLE)
        photo_circle(s, TEAM_PHOTOS[name], x + 0.17, 1.6, 0.82, ring=col, ring_w=0.045)
        textbox(s, x + 1.08, 1.68, 1.72, 0.52, name, size=11.4, color=INK, bold=True, line_spacing=1.0)
        textbox(s, x + 0.2, 2.48, 2.55, 0.24, sid, size=8.9, color=col, bold=True)
        bullets(s, x + 0.2, 2.78, 2.55, 1.42, items, size=9.2, marker_color=col, gap=4, line_spacing=1.08)
    phases = [
        ("Days 1–2", "Phase 1 · Requirements", "Leader scope & plan · Mubashir data rules · Musab UX journeys · Shah D-1 SRS", INDIGO),
        ("Days 3–5", "Phase 2 · Design", "Leader architecture/API · Mubashir 17-table ER · Musab design system · Shah D-2/diagrams", TEAL),
        ("Days 6–11", "Phase 3 · 3 sprints", "Core platform → teacher controls/live/search → 5 courses, 56 PPTs, phone/LAN access", AMBER),
        ("Days 12–13", "Phase 4 · Testing", "72 pytest (Mubashir) · 21 E2E/32 cases (Shah) · UI/responsive QA (Musab) · triage/CI (Leader)", GREEN),
        ("Day 14", "Phase 5 · Release", "GitHub repo/tags/CI (Leader) · seed/PPT checks (Mubashir) · build/LAN (Musab) · docs/decks (Shah)", ROSE),
    ]
    # two rows for readability: 3 + 2
    for i, (days, head, who, col) in enumerate(phases):
        if i < 3:
            x = 0.55 + i * 4.12
            w = 3.92
            y = 4.47
        else:
            x = 0.55 + (i - 3) * 6.18
            w = 5.93
            y = 5.72
        rect(s, x, y, w, 1.12, tint_for(col), RGBColor(0xD5, 0xDE, 0xF5), radius=0.07)
        pill(s, x + 0.14, y + 0.12, 1.05, 0.25, days, col, WHITE, size=7.9)
        textbox(s, x + 1.28, y + 0.11, w - 1.4, 0.26, head, size=10.5, color=INK, bold=True)
        textbox(s, x + 0.14, y + 0.45, w - 0.28, 0.6, who, size=8.7, color=TEXT, line_spacing=1.08)
    notes(s, "[1:45–2:35] We worked in five phases over 14 days. As team leader I handled architecture, backend security/auth, exam engine, release engineering, GitHub and CI. Mubashir designed the 17-table database, backend services, seed data and wrote the 72-test pytest suite. Musab built the React frontend, 24 pages, exam/live controls, PPT download UI and responsive phone access. Shah Daud produced all reports, diagrams, E2E evidence, presentation decks and speaking guide. The bottom strip maps each member's work across phases.")

    # 5 — Architecture
    s = content_slide(prs, "Architecture", "Three-tier architecture with clean layers", 6, total, TEAL)
    add_image(s, DIAGRAMS / "architecture.png", 0.45, 1.32, 7.45, 5.25)
    points = [
        ("React 18 SPA", "Vite 5, Ant Design 5, Axios JWT interceptor, Recharts; responsive on laptop & phone.", INDIGO),
        ("Flask REST API", "Controllers → services → repositories; validation, ownership, grading, autosave/monitor/release, live state & search.", TEAL),
        ("Database", "SQLAlchemy ORM over SQLite (MySQL 8 DDL included); 17 tables in 3NF; FK enforcement.", AMBER),
        ("Contract & security", "79 documented operations across 57 paths; Swagger UI; JWT HS256 + bcrypt + RBAC.", ROSE),
    ]
    y = 1.38
    for head, body, col in points:
        rect(s, 8.05, y, 4.73, 1.18, WHITE, LINE, radius=0.07)
        rect(s, 8.05, y, 0.1, 1.18, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, 8.3, y + 0.13, 4.3, 0.28, head, size=12.3, color=INK, bold=True)
        textbox(s, 8.3, y + 0.44, 4.32, 0.68, body, size=9.4, color=TEXT, line_spacing=1.1)
        y += 1.28
    notes(s, "[2:35–3:20] The architecture has three clean tiers. React 18 + Ant Design + Axios on the frontend; Flask REST API with controllers, services and repositories on the backend; and SQLAlchemy ORM over SQLite with MySQL DDL included. JWT auth and role-based access control protect every protected endpoint. Swagger UI documents 79 operations across 57 paths.")

    # 6 — Database
    s = content_slide(prs, "Database design", "17 normalized tables in Third Normal Form (3NF)", 7, total, AMBER)
    add_image(s, DIAGRAMS / "er-diagram.png", 0.4, 1.3, 8.05, 5.25)
    facts = [
        ("17 tables", "users, courses, enrollments, chapters, questions/options, exams, exam_questions, attempts/answers, live sessions/messages/participant_states, announcements, discussions/replies, audit_logs.", AMBER),
        ("Why 3NF?", "Options are rows, not repeating columns (1NF); surrogate keys avoid partial dependencies (2NF); facts live once and are linked by FK (3NF).", TEAL),
        ("v1.1–1.3 additions", "exams.results_released gates scores; live_participant_states stores mic/camera/hand flags; chapters.material_file/title link 56 PPT decks.", INDIGO),
    ]
    y = 1.32
    for i, (head, body, col) in enumerate(facts):
        rect(s, 8.58, y, 4.2, 1.68, WHITE, LINE, radius=0.07)
        rect(s, 8.58, y, 4.2, 0.08, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, 8.8, y + 0.16, 3.8, 0.28, head, size=11.6, color=col, bold=True)
        textbox(s, 8.8, y + 0.48, 3.82, 1.12, body, size=8.8, color=TEXT, line_spacing=1.1)
        y += 1.78
    notes(s, "[3:20–3:55] The database has 17 related tables in third normal form. Question options are rows; enrollments resolve students and courses; exam questions hold per-exam points. Our later releases added live_participant_states for mic/camera/hand flags, exams.results_released to gate scores, and chapters.material_file / material_title for downloadable PPT decks. Foreign keys are enforced.")

    # 7 — Student experience/new courses/PPTs
    s = content_slide(prs, "Student experience & content", "Five new courses, each with notes and PPT slide decks", 8, total, TEAL)
    add_image(s, SHOTS / "51_course_materials_ppts.png", 0.5, 1.35, 6.35, 3.55, "Every chapter: notes, curated link and a green Download PPTX button")
    add_image(s, SHOTS / "05_course_catalog.png", 7.0, 1.35, 5.78, 3.55, "Course catalog: 12 published courses with search, filters and enrollment")
    courses = [("SWE301", "Software Engineering"), ("DL310", "Deep Learning"), ("CS101", "Intro to Computer Science"), ("DB230", "Database Systems"), ("CYB220", "Cybersecurity Fundamentals")]
    for i, (code, name) in enumerate(courses):
        x = 0.55 + i * 2.46
        rect(s, x, 5.38, 2.32, 0.75, TEAL_T, RGBColor(0xB7, 0xEB, 0xE3), radius=0.07)
        textbox(s, x + 0.1, 5.45, 2.12, 0.25, code, size=9.8, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
        textbox(s, x + 0.1, 5.7, 2.12, 0.35, name, size=8.4, color=INK, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.0)
    rect(s, 0.55, 6.28, 12.23, 0.48, INDIGO_T, RGBColor(0xC7, 0xD2, 0xFE), radius=0.06)
    textbox(s, 0.75, 6.37, 11.85, 0.3,
            "56 real 5-slide 16:9 PPTX chapter decks · Seeded student Elena has 7 courses with ongoing activity · Fresh registration starts clean with 0 courses",
            size=9.8, color=INK, bold=True, align=PP_ALIGN.CENTER)
    notes(s, "[3:55–4:55] Students browse 12 published courses including five new ones: Software Engineering, Deep Learning, Intro to Computer Science, Database Systems and Cybersecurity Fundamentals. Every chapter now has notes, curated links and a real 5-slide PPTX lecture deck — 56 decks in total, downloaded with one click. Seeded students like Elena have 7 active courses; a fresh registration starts with an empty dashboard. Teacher pages also show the material links.")

    # 8 — Teacher controls
    s = content_slide(prs, "Teacher controls", "Teacher-controlled exams: monitor, extend, force-submit, release", 9, total, INDIGO)
    add_image(s, SHOTS / "28b_exam_attempts_monitor.png", 0.5, 1.35, 6.35, 3.5, "Live monitor: in-progress first, 2/7 answered, deadline, +5 min & Force submit")
    add_image(s, SHOTS / "50_result_withheld.png", 6.98, 1.35, 5.8, 3.5, "Student locked page while results are withheld by teacher")
    cards = [
        ("Server autosave", "Answers upsert into attempt_answers every ~1.1 s; resume returns saved_answers on any device.", INDIGO),
        ("Live monitor", "Attempts page refreshes every 6 s; in-progress attempts first with progress, activity and deadline.", TEAL),
        ("Extend & force-submit", "+5 min moves deadline; state poll updates student timer. Force-submit grades autosaved answers.", AMBER),
        ("Release / withhold", "New exams default withheld; students see score/answers only after release; action is audit-logged.", ROSE),
    ]
    for i, (head, body, col) in enumerate(cards):
        x = 0.55 + i * 3.12
        rect(s, x, 5.3, 2.93, 1.5, WHITE, LINE, radius=0.07)
        rect(s, x, 5.3, 2.93, 0.09, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.2, 5.47, 2.55, 0.28, head, size=11, color=INK, bold=True)
        textbox(s, x + 0.2, 5.78, 2.58, 0.9, body, size=8.8, color=TEXT, line_spacing=1.1)
    notes(s, "[4:55–5:55] Our assessment feature is teacher-controlled. While students work, answers autosave to the server; the attempts page refreshes every six seconds and lists in-progress attempts first with progress and deadline. Teachers can extend by 5 minutes, force-submit from saved answers, and release or withhold results. New exams default to withheld: students see a locked status page until the teacher releases scores and feedback. Every action is audit-logged.")

    # 9 — Live classroom
    s = content_slide(prs, "Live classroom", "Real chat, Q&A and synchronised mic / camera / hand state", 10, total, ROSE)
    add_image(s, SHOTS / "15d_live_room_controls.png", 0.5, 1.35, 6.3, 3.55, "Student mutes mic, turns camera off and raises hand — state chips confirm")
    add_image(s, SHOTS / "31b_live_room_host_people.png", 6.95, 1.35, 5.82, 3.55, "Host People tab: badges, per-student moderation buttons & Mute all")
    chips = [
        ("Chat & Q&A", "Messages poll every 2.2 s with after_id; host-only official answers.", INDIGO),
        ("State sync in 3 s", "live_participant_states per session+user; every browser converges.", TEAL),
        ("Host moderation", "Host can mute/unmute or disable camera for any student, or Mute all.", ROSE),
        ("Honest scope", "Real state, chat/Q&A; screen share is clearly labelled simulated (no WebRTC).", AMBER),
    ]
    for i, (head, body, col) in enumerate(chips):
        x = 0.55 + i * 3.12
        rect(s, x, 5.36, 2.93, 1.42, WHITE, LINE, radius=0.07)
        rect(s, x, 5.36, 0.09, 1.42, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.2, 5.5, 2.5, 0.27, head, size=10.8, color=INK, bold=True)
        textbox(s, x + 0.2, 5.8, 2.58, 0.86, body, size=8.8, color=TEXT, line_spacing=1.1)
    notes(s, "[5:55–6:50] In the live classroom, chat and Q&A poll every 2.2 seconds. Microphone, camera and raise-hand buttons persist in live_participant_states and sync to every browser within three seconds. The host sees Muted, Camera off and Hand raised badges and can mute or disable a camera, or Mute all students. Students can unmute themselves. Screen sharing is the only simulated control.")

    # 10 — Search & admin
    s = content_slide(prs, "Discovery & governance", "Global role-aware search + full admin control", 11, total, AMBER)
    add_image(s, SHOTS / "48_global_search_student.png", 0.5, 1.35, 6.0, 3.5, "Student header search: Courses / Exams / Live sessions — scoped to enrollment")
    add_image(s, SHOTS / "49b_global_search_admin.png", 6.78, 1.35, 6.0, 3.5, "Admin search: adds user directory — finding new teacher Rachel Green")
    rect(s, 0.55, 5.3, 6.0, 1.48, INDIGO_T, RGBColor(0xC7, 0xD2, 0xFE), radius=0.07)
    textbox(s, 0.8, 5.44, 5.5, 0.28, "HOW SEARCH STAYS SECURE", size=10.5, color=INDIGO, bold=True)
    bullets(s, 0.8, 5.78, 5.5, 0.9, [
        "Single GET /api/search?q=… composes role-scoped repository queries on the server.",
        "Teachers see own question bank; admins add users; students never see drafts or staff data.",
    ], size=9.2, marker_color=INDIGO, gap=3, line_spacing=1.07)
    rect(s, 6.78, 5.3, 6.0, 1.48, AMBER_T, RGBColor(0xFD, 0xD9, 0xA8), radius=0.07)
    textbox(s, 7.03, 5.44, 5.5, 0.28, "ADMIN CAPABILITIES", size=10.5, color=AMBER, bold=True)
    textbox(s, 7.03, 5.78, 5.5, 0.9,
            "47 accounts (40 students, 6 teachers, 1 admin) · 13 courses · 219 enrollments · reports + 14-row CSV · audit trail of release/extend/force-submit/live moderation/grading.",
            size=9.3, color=TEXT, line_spacing=1.15)
    notes(s, "[6:50–7:35] Our global header search is role-aware and enforced on the server. Students only see published courses plus exams and live sessions from enrolled courses; teachers also see their own question bank; administrators also see the user directory, for example finding new teacher Rachel Green. The admin dashboard shows 47 accounts, 13 courses, reports, a 14-row CSV export and a full audit trail.")

    # 11 — Security, testing & GitHub
    s = content_slide(prs, "Security, quality & GitHub", "Strong security, proven quality, GitHub-ready delivery", 12, total, GREEN)
    cards = [
        ("JWT + bcrypt + RBAC", "HS256 24 h tokens; salted bcrypt; role + ownership checks on every request.", INDIGO),
        ("Result masking", "Withheld scores/answers never leak from list, detail, card, dashboard or notifications.", ROSE),
        ("Validation & audit", "400 errors for bad input/files; release, extend, force-submit, moderation & grading audited.", AMBER),
        ("Search scoping", "Server-side role/enrollment/ownership filters prevent data leaks.", TEAL),
    ]
    for i, (head, body, col) in enumerate(cards):
        x = 0.55 + (i % 2) * 6.16
        y = 1.35 + (i // 2) * 1.12
        rect(s, x, y, 5.9, 0.98, WHITE, LINE, radius=0.07)
        icon_circle(s, x + 0.18, y + 0.24, 0.46, tint_for(col), "✓", col, size=12)
        textbox(s, x + 0.8, y + 0.12, 4.9, 0.27, head, size=11.3, color=INK, bold=True)
        textbox(s, x + 0.8, y + 0.42, 4.95, 0.45, body, size=9.0, color=TEXT, line_spacing=1.1)
    metrics = [("72 / 72", "pytest tests", GREEN), ("21 / 21", "Playwright E2E", INDIGO), ("32 / 32", "Functional cases", TEAL), ("12 / 12", "Bugs fixed", AMBER)]
    for i, (big, label, col) in enumerate(metrics):
        x = 0.55 + i * 1.92
        rect(s, x, 3.72, 1.8, 0.98, tint_for(col), RGBColor(0xD5, 0xDE, 0xF5), radius=0.07)
        textbox(s, x + 0.1, 3.8, 1.6, 0.42, big, size=19, color=col, bold=True, align=PP_ALIGN.CENTER)
        textbox(s, x + 0.1, 4.27, 1.6, 0.28, label, size=9.2, color=INK, bold=True, align=PP_ALIGN.CENTER)
    rect(s, 8.4, 3.72, 4.38, 0.98, GREEN_T, RGBColor(0xA7, 0xE3, 0xC3), radius=0.07)
    textbox(s, 8.58, 3.82, 4.05, 0.28, "12 real bugs found & fixed", size=11, color=GREEN, bold=True)
    textbox(s, 8.58, 4.12, 4.05, 0.45, "BUG-001 seed scoring, BUG-008 Swagger, BUG-011 monitor order, BUG-012 live-state guard", size=8.2, color=TEXT, line_spacing=1.08)
    rect(s, 0.55, 4.92, 12.23, 1.82, INDIGO, None, radius=0.08)
    rect(s, 0.55, 4.92, 0.13, 1.82, AMBER, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.9, 5.06, 11.5, 0.3, "GITHUB REPOSITORY & CI — github.com/NaidKhan/StarClass-Smart-Learning-Platform", size=11, color=WHITE, bold=True)
    bullets(s, 0.9, 5.44, 11.6, 1.2, [
        "Real identities in history: Khattak Naid Khan (Leader, 10), Mubashir Ali (14), Musab Khan (12), Shah Daud (17) before v1.3 + v1.3 commits.",
        "53+ meaningful commits, tags v1.0-test → v1.3-test, remote origin configured; `.github/workflows/ci.yml` runs pytest + Vite build + 56-PPT sanity check.",
        "Evidence: docs/test-evidence/git_contribution_summary.txt, GitHub_Repository_Guide.md and push_to_github.bat.",
    ], size=10.3, color=RGBColor(0xE8, 0xEC, 0xFF), marker_color=RGBColor(0xFD, 0xBA, 0x74), gap=4, line_spacing=1.1)
    notes(s, "[7:35–8:35] Security uses JWT + bcrypt, role/ownership checks on every mutation, withheld-result masking, server-scoped search and audit logging. Quality is proven by 72 passing pytest tests, 21 Playwright browser flows, 32 functional cases and 12 fixed bugs. The project is GitHub-ready at github.com/NaidKhan/StarClass-Smart-Learning-Platform: real member authors, 53+ commits, tags v1.0–v1.3, a CI workflow running pytest + Vite build, and evidence in git_contribution_summary.txt.")

    # 12 — Demo accounts & live plan
    s = content_slide(prs, "Demo accounts & live plan", "One-click accounts for the classroom demo", 13, total, INDIGO)
    add_image(s, SHOTS / "52_new_teacher_dashboard.png", 0.5, 1.32, 6.0, 2.95, "New teacher Alex Morgan: CS305 + DB230, 21 students, upcoming live clinic")
    add_image(s, SHOTS / "53_fresh_student_empty.png", 6.78, 1.32, 6.0, 2.95, "Fresh registered student: 0 courses/exams — clean onboarding")
    accounts = [
        ("ADMIN", "admin@starclass.edu", "Admin@12345", INDIGO),
        ("NEW TEACHER", "alex.morgan@starclass.edu", "Teacher@123", TEAL),
        ("TEACHER", "teacher@starclass.edu", "Teacher@123", TEAL),
        ("STUDENT (7 COURSES)", "student@starclass.edu", "Student@123", AMBER),
    ]
    for i, (role, email, pwd, col) in enumerate(accounts):
        x = 0.55 + i * 3.12
        rect(s, x, 4.72, 2.93, 0.98, WHITE, LINE, radius=0.07)
        textbox(s, x + 0.15, 4.8, 2.6, 0.22, role, size=8.4, color=col, bold=True)
        textbox(s, x + 0.15, 5.05, 2.65, 0.25, email, size=8.6, color=INK, bold=True)
        textbox(s, x + 0.15, 5.33, 2.65, 0.22, f"Password: {pwd}", size=8.2, color=MUTED)
    rect(s, 0.55, 5.86, 12.23, 0.88, TEAL_T, RGBColor(0xA7, 0xE3, 0xD9), radius=0.07)
    textbox(s, 0.78, 5.96, 11.85, 0.68,
            "LIVE DEMO PLAN: Alex dashboard + PPT downloads → Daniel attempts monitor (+5 min / Force submit / Release results) → student released result → live room in two browsers (chat, mic/camera/hand sync, Mute all) → header search → admin reports/CSV → fresh registration.\n"
            "Phone/laptop on same Wi-Fi: http://<laptop-IP>:5173 (demo: http://10.0.158.187:5173) — API host auto-derived.",
            size=8.9, color=INK, line_spacing=1.14)
    notes(s, "[8:35–9:35] For the live demo: log in as new teacher Alex Morgan — alex.morgan@starclass.edu — to show two active courses, 14 questions, an upcoming live clinic and PPT downloads. Use Daniel to demonstrate autosave, extend, force-submit and release results. Open Elena (student@starclass.edu) for active student data, or register a fresh student for the clean empty dashboard. Open the header search, admin reports/CSV, and the live room in two windows to show mic/camera/hand sync. Phone access is on the same Wi-Fi at http://<laptop-IP>:5173.")

    # 14 — Closing
    closing_slide(
        prs,
        "Let's build smarter classrooms.\nQuestions?",
        "With sincere thanks to Prof. Tan Ling (谈玲) · StarClass v1.3 · Team Leader Khattak Naid Khan · github.com/NaidKhan",
        "[9:35–10:00] To conclude: StarClass combines courses, materials, teacher-controlled assessment, a synchronised live classroom and administration in one bright, responsive platform with strong evidence. Next steps would be WebRTC media, WebSocket push and cloud deployment. Thank you — we are ready for your questions. GitHub: github.com/NaidKhan.",
    )

    out = DOCS / "10min_Representation.pptx"
    prs.save(str(out))
    print("Saved", out, "slides:", len(prs.slides))


def tint_for(col):
    return {
        INDIGO: INDIGO_T, TEAL: TEAL_T, AMBER: AMBER_T, ROSE: ROSE_T, GREEN: GREEN_T, BLUE: BLUE_T, VIOLET: VIOLET_T,
    }.get(col, INDIGO_T)


# ============================================================================
# BRIGHT 15-SLIDE PHASE-BY-PHASE PROJECT REPORT
# ============================================================================
def contribution_strip(s, y, items, h=0.82):
    """Four bright member contribution boxes at the bottom of a phase slide."""
    colors = [INDIGO, TEAL, AMBER, ROSE]
    names = ["Khattak (Leader)", "Mubashir", "Musab", "Shah Daud"]
    for i, text in enumerate(items):
        x = 0.55 + i * 3.12
        rect(s, x, y, 2.93, h, tint_for(colors[i]), RGBColor(0xD5, 0xDE, 0xF5), radius=0.06)
        textbox(s, x + 0.14, y + 0.06, 2.65, 0.22, names[i].upper(), size=8.4, color=colors[i], bold=True)
        textbox(s, x + 0.14, y + 0.28, 2.68, h - 0.3, text, size=8.3, color=TEXT, line_spacing=1.06)


def build_phase_report():
    prs = new_prs()
    total = 16

    # 1 — Course instructor & special thanks
    s = instructor_slide(prs, 1, total)

    # 2 — Title (team portraits at the top)
    s = title_slide(
        prs,
        "SOFTWARE PROJECT DEVELOPMENT TRAINING · PHASE 1 → PHASE 5 REPORT",
        "StarClass — Phase-by-Phase\nProject Report",
        "What we completed in every phase — requirements, design, three implementation sprints, testing, GitHub and deployment — with each member's contribution.",
    )
    notes(s, "This bright 16-slide deck documents the project phase by phase and day by day: Phase 1 requirements, Phase 2 design, Phase 3 implementation sprints, Phase 4 testing and Phase 5 GitHub/deployment, including what each of the four members did.")

    # 3 — Project at a glance
    s = content_slide(prs, "Project at a glance", "A complete learning platform delivered across 5 phases", 3, total)
    stats = [
        ("13", "Courses (12 live)", "5 complete new courses: SWE301, DL310, CS101, DB230, CYB220", INDIGO),
        ("47", "Accounts seeded", "40 students · 6 teachers (incl. Alex Morgan & Rachel Green) · 1 admin", TEAL),
        ("85 / 29", "Questions / exams", "4 question types · every published course has Midterm + Final", AMBER),
        ("72 + 21", "Tests passing", "72 pytest tests · 21 Playwright E2E flows · 32 functional cases", GREEN),
    ]
    for i, (big, label, sub, col) in enumerate(stats):
        stat_card(s, 0.55 + i * 3.12, 1.37, 2.93, 1.72, big, label, sub, col, tint_for(col))
    phases = [
        ("Phase 1", "Days 1–2", "Requirements & Planning", "SRS D-1 · 81 FR + 24 NFR · use cases · scope · feasibility", INDIGO),
        ("Phase 2", "Days 3–5", "System & DB Design", "3-tier architecture · 17-table 3NF ER · 79 API ops · UI system", TEAL),
        ("Phase 3", "Days 6–11", "Implementation (3 sprints)", "Core platform → assessment/live/search → content, 56 PPTs, LAN", AMBER),
        ("Phase 4", "Days 12–13", "Testing & QA", "72 pytest · 21 E2E · 32 functional cases · 12 real bugs fixed", ROSE),
        ("Phase 5", "Day 14", "GitHub, Docs & Release", "GitHub repo/CI/tags · README · PDFs · ZIP · bright decks", GREEN),
    ]
    for i, (phase, days, head, body, col) in enumerate(phases):
        x = 0.55 + i * 2.46
        rect(s, x, 3.4, 2.32, 3.35, WHITE, LINE, radius=0.07)
        rect(s, x, 3.4, 2.32, 0.55, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.14, 3.47, 2.05, 0.22, phase.upper(), size=9.8, color=WHITE, bold=True)
        textbox(s, x + 0.14, 3.69, 2.05, 0.2, days, size=8.4, color=RGBColor(0xFF, 0xFF, 0xFF), bold=False)
        textbox(s, x + 0.15, 4.08, 2.02, 0.58, head, size=12.4, color=INK, bold=True, line_spacing=1.02)
        textbox(s, x + 0.15, 4.75, 2.05, 1.6, body, size=8.9, color=TEXT, line_spacing=1.16)
        icon_circle(s, x + 0.15, 6.15, 0.36, tint_for(col), "✓", col, size=11)
    notes(s, "At a glance: 13 courses, 47 seeded accounts, 85 questions, 29 exams, 56 chapter PPT decks, 72 pytest tests and 21 Playwright browser flows. The bottom strip shows the five phases and working days we will now explain, including each member's contribution.")

    # 3 — Team roles
    s = content_slide(prs, "Team roles & responsibilities", "Four members, clear ownership across every phase", 4, total, TEAL)
    details = [
        ("Khattak Naid Khan", "202353080141 · Team Leader", INDIGO, INDIGO_T, [
            "Project leadership, scope & day/phase plan",
            "Three-tier architecture & REST contract",
            "Auth/security endpoints, exam engine, admin & audit",
            "Release engineering, tags, GitHub remote/CI, PDF/ZIP integration",
        ], "10 commits in v1.0–v1.2 history"),
        ("Mubashir Ali", "202353080133", TEAL, TEAL_T, [
            "17-table 3NF ER model, SQLite/MySQL DDL",
            "SQLAlchemy models, repositories & seed data",
            "Course/question/live/search/teacher-control backend",
            "56 PPT material metadata + 72-test pytest suite",
        ], "14 commits in v1.0–v1.2 history"),
        ("Musab Khan", "202353080123", AMBER, AMBER_T, [
            "React 18 + Ant Design design system & 24 pages",
            "Landing/auth, dashboards, course/question/exam/live/admin UI",
            "Global search, monitor/release, live mic/camera/hand controls",
            "PPT download buttons, responsive phone/LAN host, 62 screenshots",
        ], "12 commits in v1.0–v1.2 history"),
        ("Shah Daud", "202353080169", ROSE, ROSE_T, [
            "D-1 SRS, D-2 Design, D-3 Test, D-4, Viva, Project Report",
            "Architecture, ER, use-case, flow, wireframes diagrams",
            "21-flow Playwright E2E evidence, bug log, coverage traceability",
            "Bright 10-min/phase decks, speaking script + 8 classmate Q&As, PDFs",
        ], "17 commits in v1.0–v1.2 history"),
    ]
    for i, (name, sid, col, tint, items, commits) in enumerate(details):
        x = 0.55 + i * 3.12
        rect(s, x, 1.38, 2.93, 4.55, WHITE, LINE, radius=0.08)
        rect(s, x, 1.38, 2.93, 0.1, col, shape=MSO_SHAPE.RECTANGLE)
        photo_circle(s, TEAM_PHOTOS[name], x + 0.17, 1.58, 0.86, ring=col, ring_w=0.045)
        textbox(s, x + 1.1, 1.66, 1.7, 0.56, name, size=11.8, color=INK, bold=True, line_spacing=1.0)
        textbox(s, x + 0.2, 2.5, 2.55, 0.24, sid, size=8.6, color=col, bold=True)
        bullets(s, x + 0.2, 2.82, 2.55, 2.4, items, size=9.5, marker_color=col, gap=7, line_spacing=1.12)
        pill(s, x + 0.2, 5.42, 2.53, 0.3, commits, tint, col, size=8.4)
    rect(s, 0.55, 6.08, 12.23, 0.66, INDIGO_T, RGBColor(0xC7, 0xD2, 0xFE), radius=0.07)
    textbox(s, 0.8, 6.19, 11.8, 0.45,
            "GitHub: github.com/NaidKhan/StarClass-Smart-Learning-Platform · Profile: github.com/NaidKhan · Tags: v1.0-test → v1.3-test · All commit authors rewritten to the four real members.",
            size=10.2, color=INK, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    notes(s, "These are our four roles and actual deliverables. Khattak Naid Khan is team leader and handles architecture, backend security/auth/exam/admin, release and GitHub. Mubashir Ali handles database design, backend services, seed data and the pytest suite. Musab Khan handles the React frontend, responsive design, UI features and screenshots. Shah Daud handles documentation, diagrams, E2E evidence, presentations and the speaking guide. The commit counts are shown for the v1.0–v1.2 history, plus later v1.3 commits by each member.")

    # 4 — Phase 1
    s = content_slide(prs, "Phase 1 · Days 1–2 · Requirements & planning", "Phase 1 — What the system must do", 5, total, INDIGO)
    cards = [
        ("Topic & scope", "Topic T-08 Online Quiz & Self-Assessment extended to a Chaoxing-style platform — 3 roles, 6 core modules, English UI.", INDIGO),
        ("SRS (D-1)", "81 numbered functional + 24 non-functional requirements, permission matrix, 7 use cases, traceability, glossary and team approval page.", TEAL),
        ("User goals", "Students learn & take exams; teachers author, monitor, release results and host live sessions; admins govern accounts, content and reports.", AMBER),
        ("Feasibility & plan", "Local full-stack deployment, no external services, laptop + phone access, 14-day phase plan, GitHub workflow and demo accounts.", ROSE),
    ]
    for i, (head, body, col) in enumerate(cards):
        x = 0.55 + (i % 2) * 6.16
        y = 1.36 + (i // 2) * 2.05
        rect(s, x, y, 5.9, 1.88, WHITE, LINE, radius=0.07)
        rect(s, x, y, 0.1, 1.88, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.28, y + 0.16, 5.3, 0.3, head, size=14.2, color=INK, bold=True)
        textbox(s, x + 0.28, y + 0.58, 5.35, 1.12, body, size=10.8, color=TEXT, line_spacing=1.18)
    contribution_strip(s, 5.72, [
        "Topic/scope, repo setup, 14-day plan and permission review",
        "Data, question-bank/exam rules and test strategy inputs",
        "Student/teacher/admin journeys, screen list, responsive UX",
        "Drafted D-1 SRS, use cases, traceability, glossary",
    ])
    notes(s, "Phase 1 on Days 1–2 defined what we would build. We selected Topic T-08 and extended it into a learning platform. The main output was D-1 SRS with 81 functional and 24 non-functional requirements, use cases, traceability matrix and team approval. The bottom boxes show what each member contributed in this phase.")

    # 5 — Phase 2
    s = content_slide(prs, "Phase 2 · Days 3–5 · System & database design", "Phase 2 — Architecture, data, API and UX design", 6, total, TEAL)
    add_image(s, DIAGRAMS / "architecture.png", 0.5, 1.34, 6.05, 3.65, "Three-tier architecture: React SPA → Flask REST API → SQLAlchemy → SQLite/MySQL")
    items = [
        ("Architecture", "Presentation (React 18 + Ant Design + Axios) → Business logic (Flask controllers → services → repositories) → Data access (SQLAlchemy ORM, FK enforcement)."),
        ("Database", "17 tables in 3NF: users, courses, enrollments, chapters (+ material fields), questions/options, exams, attempts/answers, live sessions/messages/participant_states, announcements, discussions, audit logs."),
        ("REST contract", "57 paths / 79 operations in OpenAPI 3.0.3 + Swagger UI + Postman (88 requests). Unified {code,message,data} envelope, JWT Bearer auth."),
        ("UX & GitHub plan", "Design system, wireframes, responsive breakpoints (1440 → 390 px), role-aware navigation, repository/branch strategy and day/phase plan."),
    ]
    y = 1.34
    for i, (head, body) in enumerate(items):
        rect(s, 6.78, y, 6.0, 1.0, WHITE, LINE, radius=0.06)
        rect(s, 6.78, y, 0.09, 1.0, [TEAL, AMBER, INDIGO, ROSE][i], shape=MSO_SHAPE.RECTANGLE)
        textbox(s, 7.02, y + 0.09, 5.5, 0.25, head, size=11, color=INK, bold=True)
        textbox(s, 7.02, y + 0.35, 5.6, 0.62, body, size=8.7, color=TEXT, line_spacing=1.08)
        y += 1.09
    contribution_strip(s, 5.85, [
        "Three-tier architecture, REST contract and JWT/RBAC design",
        "17-table 3NF ER model, SQLite/MySQL DDL, seed & PPT metadata design",
        "Design system, wireframes, page map, Axios JWT + LAN host derivation",
        "D-2 report, 5 diagrams, API table review and requirement traceability",
    ])
    notes(s, "Phase 2 on Days 3–5 turned requirements into design. We produced the three-tier architecture, the 17-table normalized database with SQLite and MySQL DDL, the 79-operation API contract, the design system and wireframes, and the GitHub workflow plan. Each member's specific design contributions are shown in the bottom strip.")

    # 6 — Sprint 1
    s = content_slide(prs, "Phase 3A · Days 6–8 · Implementation Sprint 1", "Sprint 1 — Core platform, accounts & learning content", 7, total, AMBER)
    cols = [
        ("Authentication & RBAC", ["Register / login / logout", "bcrypt password hashing", "JWT HS256 + Axios interceptor", "3 roles + ownership checks", "Profile editing, password change", "Blocked accounts rejected"], INDIGO),
        ("Courses & learning content", ["13 courses, 12 published", "Enrollment / leave + progress", "Chapters + notes + links", "Announcements", "Discussions + replies", "Admin course oversight"], TEAL),
        ("Question bank & exams", ["4 question types with options", "Difficulty, explanation, keys", "Usage protection", "Exam builder, schedule, publish/close", "Auto-grade objective questions", "Atomic manual grading + feedback"], AMBER),
    ]
    for i, (head, items_list, col) in enumerate(cols):
        x = 0.55 + i * 4.12
        rect(s, x, 1.34, 3.92, 4.32, WHITE, LINE, radius=0.07)
        rect(s, x, 1.34, 3.92, 0.52, col, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.22, 1.47, 3.45, 0.27, head, size=12.6, color=WHITE, bold=True)
        bullets(s, x + 0.24, 2.04, 3.48, 3.4, items_list, size=10.6, marker_color=col, gap=8)
    contribution_strip(s, 5.85, [
        "Auth endpoints, exam engine, admin/audit, app integration",
        "Models/repositories, course/question/live services, seed, unit tests",
        "React scaffold, landing/auth, dashboards and core management pages",
        "OpenAPI/Postman, docs alignment, E2E foundation and API checks",
    ])
    notes(s, "Sprint 1 on Days 6–8 delivered the foundation: JWT and bcrypt auth with role-based access control, course/chapter/enrollment/content flows, the 4-type question bank, and the complete exam authoring and grading lifecycle. Bottom boxes show each member's share.")

    # 7 — Sprint 2
    s = content_slide(prs, "Phase 3B · Days 9–11 · Implementation Sprint 2", "Sprint 2 — Assessment controls, live state & global search", 8, total, ROSE)
    add_image(s, SHOTS / "28b_exam_attempts_monitor.png", 0.5, 1.34, 6.0, 3.3, "Teacher monitor: in-progress first, 2/7 answered, +5 min extend, Force submit")
    add_image(s, SHOTS / "15d_live_room_controls.png", 6.8, 1.34, 6.0, 3.3, "Real mic / camera / hand controls sync to host People tab within 3 s")
    cards = [
        ("Autosave & attempt-state", "Answers upsert every ~1.1 s; resume returns saved_answers; 6 s poll reacts to teacher changes.", INDIGO),
        ("Teacher controls & release", "Monitor, +5 min extend, force-submit; per-exam results_released masks scores until release.", ROSE),
        ("Live state & moderation", "live_participant_states per session+user; host can mute/disable camera or Mute all.", TEAL),
        ("Role-aware search", "Header search groups courses, exams, live sessions, staff question bank and admin users.", AMBER),
    ]
    for i, (head, body, col) in enumerate(cards):
        x = 0.55 + i * 3.12
        rect(s, x, 4.82, 2.93, 0.92, tint_for(col), RGBColor(0xD5, 0xDE, 0xF5), radius=0.06)
        textbox(s, x + 0.16, 4.9, 2.58, 0.25, head, size=9.9, color=INK, bold=True)
        textbox(s, x + 0.16, 5.17, 2.62, 0.52, body, size=8.2, color=TEXT, line_spacing=1.06)
    contribution_strip(s, 5.86, [
        "Release/build integration, teacher-control review, GitHub/docs support",
        "Autosave/attempt-state/extend/force-submit/release, live state, search, new courses + Alex seed, API tests",
        "Search UI, autosave/timer, monitor/release UI, live mic/camera/hand controls, PPT download UI, LAN client",
        "21 Playwright flows, 62 screenshots, D-3, 10-min/phase/speaking/Viva docs",
    ])
    notes(s, "Sprint 2 on Days 9–11 added teacher-controlled assessment, synchronised live-classroom state and global search. The teacher's attempts page auto-refreshes every six seconds and lists live attempts first with extend and force-submit. Results are withheld by default until released. Live mic, camera and hand flags are stored per session and user. Global search is server-scoped by role, enrolment and ownership.")

    # 8 — Sprint 3
    s = content_slide(prs, "Phase 3C · Content & access expansion", "Sprint 3 — Five complete courses, 56 PPT decks & phone/LAN access", 9, total, TEAL)
    add_image(s, SHOTS / "51_course_materials_ppts.png", 0.5, 1.34, 6.0, 3.12, "Every chapter: notes, links and downloadable PPTX slide deck")
    add_image(s, SHOTS / "52_new_teacher_dashboard.png", 6.8, 1.34, 6.0, 3.12, "New teacher Alex Morgan — CS305 + DB230, 21 students, upcoming live clinic")
    facts = [
        ("5 new complete courses", "SWE301, DL310, CS101, DB230, CYB220 — notes, 7 questions, Midterm & Final each; 56 chapter decks generated."),
        ("New teacher & fresh student", "Alex Morgan (alex.morgan@starclass.edu / Teacher@123) owns CS305 + DB230; new registrations start empty."),
        ("Phone & laptop access", "Flask/Vite bind 0.0.0.0; Axios derives API host; phones on same Wi-Fi open http://<laptop-IP>:5173."),
        ("Presentation pack", "Bright 14-slide 10-min deck, 16-slide phase report, 19-slide D-4, project report PDF, speaking guide + 8 Q&As."),
    ]
    for i, (head, body) in enumerate(facts):
        x = 0.55 + (i % 2) * 6.16
        y = 4.96 + (i // 2) * 0.62
        rect(s, x, y, 5.9, 0.55, WHITE, LINE, radius=0.06)
        textbox(s, x + 0.16, y + 0.07, 1.85, 0.44, head, size=9.4, color=TEAL, bold=True, line_spacing=1.0)
        textbox(s, x + 2.05, y + 0.06, 3.7, 0.47, body, size=8.2, color=TEXT, line_spacing=1.05)
    contribution_strip(s, 6.22, [
        "Release/build integration, GitHub repo/CI/tags, final PDF/ZIP release",
        "Backend model/data for new teacher & PPT metadata, seed and 72-test suite",
        "Chapter PPT download UI, PPT generator, phone/LAN build, 62 screenshots",
        "Bright presentation decks, speaking script, Viva/report documents, PDFs",
    ], h=0.78)
    notes(s, "Sprint 3 expanded the product for the final demo: five complete new courses with notes, questions, exams and 56 real PowerPoint chapter decks; new teacher Alex Morgan with two active courses; and phone/LAN access. Seeded accounts have ongoing data, while new registrations intentionally start with an empty dashboard. We also produced bright presentation decks and the speaking guide.")

    # 9 — Day/phase contribution matrix
    s = content_slide(prs, "Day / phase contribution matrix", "Who did what — across all five phases and 14 days", 10, total, INDIGO)
    cols = ["Phase / Days", "Khattak Naid Khan (Leader)", "Mubashir Ali", "Musab Khan", "Shah Daud"]
    rows = [
        ("Phase 1 · Days 1–2\nRequirements & planning",
         "Topic/scope, repo setup, plan, permission review",
         "Data, question/exam requirements, test strategy",
         "User journeys, screen list, responsive UX",
         "D-1 SRS, use cases, traceability, glossary"),
        ("Phase 2 · Days 3–5\nSystem & DB design",
         "Architecture, API contract, JWT/RBAC design",
         "17-table ER/3NF, SQLite/MySQL DDL, seed design",
         "Design system, wireframes, page map, Axios/LAN",
         "D-2 report, 5 diagrams, API table review"),
        ("Phase 3A · Days 6–8\nCore implementation",
         "Auth endpoints, exam engine, admin/audit, integration",
         "Models/repos, course/question/live/seed, unit tests",
         "React scaffold, auth/landing, dashboards, main pages",
         "OpenAPI/Postman, docs alignment, E2E plan"),
        ("Phase 3B · Days 9–11\nAssessment/live/search/content",
         "Release/build integration, teacher-control review",
         "Autosave/extend/force-submit/release, live state, search, new courses + Alex, API tests",
         "Search, autosave/timer, monitor/release, live UI, PPT downloads, LAN",
         "21 E2E flows, 62 screenshots, D-3, 10-min/phase/speaking/Viva"),
        ("Phase 4 · Days 12–13\nTesting & QA",
         "Test-plan review, bug triage, regression, CI",
         "72 pytest tests, seed/material checks, backend fixes",
         "Responsive/UI QA, fresh-vs-active, PPT/LAN checks",
         "32 functional cases, E2E evidence, bug log, proofread"),
        ("Phase 5 · Day 14\nGitHub, docs & release",
         "GitHub remote/tags/CI, PDF/ZIP release, demo coordination",
         "Reset/seed + material regeneration checks",
         "Final build, 56 PPTX & phone/LAN verification",
         "README, final PDFs/decks, speaking script, Viva rehearsal"),
    ]
    col_x = [0.55, 2.42, 5.15, 7.88, 10.55]
    col_w = [1.78, 2.64, 2.64, 2.58, 2.23]
    hy = 1.38
    rect(s, 0.55, hy, 12.23, 0.42, INDIGO, None, radius=0.06)
    for i, col in enumerate(cols):
        textbox(s, col_x[i] + 0.08, hy + 0.09, col_w[i] - 0.12, 0.26, col, size=8.8, color=WHITE, bold=True)
    y = 1.88
    for r, row in enumerate(rows):
        h = 0.78
        rect(s, 0.55, y, 12.23, h, WHITE if r % 2 == 0 else RGBColor(0xF4, 0xF7, 0xFF), LINE, radius=0.05)
        for i, text in enumerate(row):
            color = INDIGO if i == 0 else TEXT
            bold = i == 0
            textbox(s, col_x[i] + 0.08, y + 0.06, col_w[i] - 0.14, h - 0.08, text, size=7.6 if i > 0 else 7.8,
                    color=color, bold=bold, line_spacing=1.0)
        y += 0.83
    notes(s, "This matrix is the clearest answer to what each member or leader did in the day phases. For each phase and day range, every column lists the exact deliverables of Khattak Naid Khan, Mubashir Ali, Musab Khan and Shah Daud. It is also written in the final report and this deck can be paused here during the viva.")

    # 10 — Phase 4 testing
    s = content_slide(prs, "Phase 4 · Days 12–13 · Testing & QA", "Phase 4 — How we proved it works", 11, total, GREEN)
    cards = [
        ("72 / 72", "pytest tests", "16 unit + 56 API/integration on fresh seeded in-memory DB per test", GREEN),
        ("21 / 21", "Playwright E2E flows", "All roles, withheld→released results, monitor controls, live state sync, search, CSV, guards", INDIGO),
        ("32 / 32", "Functional cases", "Six-field template covering normal and abnormal paths for all roles", TEAL),
        ("12 / 12", "Bugs fixed", "Every defect in D-3 bug log fixed & verified; 0 Critical/Major open", AMBER),
    ]
    for i, (big, label, body, col) in enumerate(cards):
        stat_card(s, 0.55 + i * 3.12, 1.34, 2.93, 1.72, big, label, body, col, tint_for(col))
    rect(s, 0.55, 3.16, 6.05, 2.35, WHITE, LINE, radius=0.07)
    textbox(s, 0.8, 3.3, 5.5, 0.3, "WHAT THE SUITE COVERS", size=10.2, color=GREEN, bold=True)
    bullets(s, 0.8, 3.68, 5.45, 1.72, [
        "Auth, bcrypt, JWT tamper/expiry, RBAC + ownership boundaries",
        "All CRUD modules, validation errors and 409 state conflicts",
        "Exam authoring, autosave/resume/extend/force-submit, release gating",
        "Live mic/camera/hand sync + host moderation + mute-all",
        "Role-scoped search, five new courses, 56 PPT decks, fresh student dashboard",
    ], size=10.2, marker_color=GREEN, gap=8)
    rect(s, 6.78, 3.16, 6.0, 2.35, INDIGO_T, RGBColor(0xC7, 0xD2, 0xFE), radius=0.07)
    textbox(s, 7.03, 3.3, 5.4, 0.3, "EVIDENCE & BUG LOG", size=10.2, color=INDIGO, bold=True)
    bullets(s, 7.03, 3.68, 5.4, 1.72, [
        ("pytest_results.txt", "— 72 passed, every test named"),
        ("e2e_results.json/.txt", "— 21 browser flows, screenshots"),
        ("course_report_export.csv", "— 14 rows exported by admin"),
        ("D-3 Test Report", "— 32 functional cases + 12-bug log"),
        ("Example BUG-011", "— in-progress attempts moved to first row on monitor"),
    ], size=10.2, marker_color=AMBER, gap=8)
    contribution_strip(s, 5.72, [
        "Test-plan review, bug triage, regression, CI workflow",
        "72 pytest tests, seed/material checks, backend fixes",
        "Responsive/UI QA, fresh-vs-active UX, PPT/LAN checks",
        "32 functional cases, E2E evidence, bug log, coverage",
    ], h=0.8)
    notes(s, "Phase 4 was testing on Days 12–13. 72 pytest tests, 21 Playwright E2E flows on real Chrome, 32 functional cases and Swagger/Postman checks all pass. The bug log records 12 real defects found and fixed, for example seed attempts scoring zero, Swagger merging Swagger 2 defaults, and the live-monitor ordering bug found during E2E. Evidence files are included in docs/test-evidence.")

    # 11 — Phase 5 GitHub & docs
    s = content_slide(prs, "Phase 5 · Day 14 · GitHub, docs & release", "Phase 5 — GitHub repository, CI and final deliverables", 12, total, INDIGO)
    add_image(s, SHOTS / "45_swagger_docs.png", 0.5, 1.34, 5.8, 1.85, "Self-hosted Swagger UI \u2014 79 operations across 57 paths")
    rect(s, 6.58, 1.34, 6.2, 1.85, INDIGO, None, radius=0.07)
    rect(s, 6.58, 1.34, 0.12, 1.85, AMBER, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 6.86, 1.46, 5.7, 0.28, "GITHUB REPOSITORY \u2014 github.com/NaidKhan", size=10.2, color=RGBColor(0xC7, 0xD2, 0xFE), bold=True)
    textbox(s, 6.86, 1.76, 5.72, 0.36, "github.com/NaidKhan/StarClass-Smart-Learning-Platform", size=12.8, color=WHITE, bold=True)
    textbox(s, 6.86, 2.16, 5.72, 0.6,
            "origin configured \u00b7 branch main \u00b7 tags v1.0-test \u2192 v1.3-test\nAll commits authored by the four real members \u00b7 CI workflow .github/workflows/ci.yml",
            size=9.2, color=RGBColor(0xE0, 0xE7, 0xFF), line_spacing=1.14)
    textbox(s, 6.86, 2.82, 5.72, 0.26, "Push (after GitHub auth): git push -u origin main --tags  \u00b7  scripts\\push_to_github.bat",
            size=8.6, color=RGBColor(0xFD, 0xE6, 0x8A), bold=True)
    rights = [
        ("Runs locally", "Backend :5050 + Vite :5173 via start_all.bat or two terminals.", GREEN, "1"),
        ("Phone & laptop", "Both servers bind 0.0.0.0; open http://<LAN-IP>:5173 on the same Wi-Fi.", INDIGO, "2"),
        ("CI workflow", "GitHub Actions runs pytest (72 tests), Vite production build and 56-PPT/deliverable check.", TEAL, "3"),
        ("Docs & assets", "D-1..D-4, Project Report, Phase Report, 10-min deck + guide, PDFs, 62 screenshots, 56 PPTs.", AMBER, "4"),
        ("Submission ZIP", "Source + .git + docs + PDFs + slides + evidence + OpenAPI/Postman; excludes node_modules/dist/db.", ROSE, "5"),
    ]
    for i, (head, body, col, num) in enumerate(rights):
        x = 0.55 + i * 2.46
        rect(s, x, 3.62, 2.32, 1.92, WHITE, LINE, radius=0.07)
        rect(s, x, 3.62, 2.32, 0.08, col, shape=MSO_SHAPE.RECTANGLE)
        icon_circle(s, x + 0.16, 3.83, 0.36, tint_for(col), num, col, size=11)
        textbox(s, x + 0.6, 3.87, 1.64, 0.3, head, size=10.6, color=INK, bold=True)
        textbox(s, x + 0.16, 4.32, 2.02, 1.14, body, size=8.5, color=TEXT, line_spacing=1.13)
    contribution_strip(s, 5.74, [
        "GitHub remote/tags/CI, PDF/ZIP release, demo coordination",
        "Fresh seed/reset & material regeneration verification",
        "Final production build, 56 PPTX & phone/LAN verification",
        "README, PDFs/decks, speaking script, Viva rehearsal",
    ], h=0.95)
    notes(s, "Phase 5 on Day 14 prepared the GitHub repository and final release. The repository is at github.com/NaidKhan/StarClass-Smart-Learning-Platform with real member commit authors, tags v1.0 to v1.3, origin configured, and a GitHub Actions workflow running pytest, Vite build and a 56-PPT/deliverable sanity check. All docs, PDFs, slides, screenshots, PPT materials and evidence are packaged in the submission ZIP; the local app runs and is phone/LAN accessible.")

    # 12 — Demo accounts
    s = content_slide(prs, "Demo accounts & what to show", "Ready-to-use logins and what each person sees", 13, total, AMBER)
    rows = [
        ("Admin", "admin@starclass.edu", "Admin@12345", "Amelia Carter — 47 users, 13 courses, reports, 14-row CSV, audit log", INDIGO),
        ("New teacher", "alex.morgan@starclass.edu", "Teacher@123", "Alex Morgan — CS305 + DB230, 21 students, 14 questions, 5 exams, PPTs, live clinic", TEAL),
        ("Teacher", "teacher@starclass.edu", "Teacher@123", "Daniel Chen — CS201, SWE301, CS499 draft, grading queue and exam controls", TEAL),
        ("Student", "student@starclass.edu", "Student@123", "Elena Petrova (SC2026001) — 7 courses, results, attempts, live sessions", AMBER),
        ("Student", "liam.zhang@student.starclass.edu", "Student@123", "Liam Zhang (SC2026002) — active across CS201, CS305, DS210, SWE301, DB230", AMBER),
        ("Student", "sofia.garcia@student.starclass.edu", "Student@123", "Sofia Garcia (SC2026005) — has attempt on withheld CS201 Midterm (locked demo)", AMBER),
        ("Fresh student", "Register new account at /register", "own password", "Empty dashboard: 0 courses, 0 exams, 0 live sessions — clean onboarding", ROSE),
    ]
    for i, (role, email, password, desc, col) in enumerate(rows):
        y = 1.35 + i * 0.77
        rect(s, 0.55, y, 12.23, 0.66, WHITE, LINE, radius=0.06)
        pill(s, 0.72, y + 0.15, 1.45, 0.34, role, tint_for(col), col, size=8.8)
        textbox(s, 2.35, y + 0.1, 3.35, 0.24, email, size=9.8, color=INK, bold=True)
        textbox(s, 2.35, y + 0.35, 3.35, 0.22, f"Password: {password}", size=8.5, color=MUTED)
        textbox(s, 5.85, y + 0.18, 6.7, 0.34, desc, size=9.6, color=TEXT)
    rect(s, 0.55, 6.82, 12.23, 0.2, None)
    notes(s, "These are the demo accounts. Admin sees the whole platform. New teacher Alex Morgan has two ongoing courses with questions, exams, PPT materials and an upcoming live clinic. Daniel teaches CS201, SWE301 and CS499 draft. Elena has 7 enrolled courses and ongoing activity, Liam and Sofia show other histories, and a new registration shows the fresh empty dashboard. Phone access is on the same Wi-Fi at http://<laptop-IP>:5173.")

    # 13 — Challenges
    s = content_slide(prs, "Reflection", "Challenges we faced and how we solved them", 14, total, ROSE)
    rows = [
        ("No paid media / hosting infrastructure", "Everything runs locally: React/Vite + Flask + SQLite; chat/state use 3 s polling instead of paid WebSocket/WebRTC; screen share labelled simulated.", ROSE),
        ("Teacher controls & live-attempt ordering", "Built server autosave + attempt-state poll; E2E exposed in-progress attempts sorted behind completed rows (BUG-011). Fixed monitor sort; added +5 min extend and force-submit.", AMBER),
        ("Security boundaries across 3 roles", "Central JWT + role decorator, ownership checks and scoped search; fixed non-participant admin state toggle (BUG-012); 56 API tests cover 401/403/409.", INDIGO),
        ("Phone + laptop visibility and layout", "Bright high-contrast decks, responsive CSS grids, sidebar-to-drawer, LAN host derivation in Axios client, 0.0.0.0 binding, firewall guide.", TEAL),
        ("Tooling conflicts & GitHub readiness", "Moved API to port 5050 (BUG-009); stripped legacy Swagger fields (BUG-008); rewrote Git history to four real authors, added CI, tags and push guide.", GREEN),
    ]
    for i, (head, body, col) in enumerate(rows):
        y = 1.38 + i * 1.06
        rect(s, 0.55, y, 12.23, 0.94, WHITE, LINE, radius=0.07)
        rect(s, 0.55, y, 0.1, 0.94, col, shape=MSO_SHAPE.RECTANGLE)
        icon_circle(s, 0.82, y + 0.2, 0.52, tint_for(col), str(i + 1), col, size=14)
        textbox(s, 1.55, y + 0.12, 3.25, 0.7, head, size=11.6, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, 5.0, y + 0.12, 7.55, 0.7, body, size=9.8, color=TEXT, line_spacing=1.12, anchor=MSO_ANCHOR.MIDDLE)
    notes(s, "These are the main challenges: building a rich live classroom without external media servers, teacher controls and finding the monitor ordering bug during E2E, enforcing authorization across roles and finding the non-participant admin state bug, keeping the UI responsive and the slides bright, and solving port/Swagger/GitHub tooling issues. Each was fixed and verified.")

    # 14 — Outcome & roadmap
    s = content_slide(prs, "Outcome & roadmap", "Delivered, verified — and what comes next", 15, total, GREEN)
    rect(s, 0.55, 1.34, 6.0, 3.55, WHITE, LINE, radius=0.07)
    textbox(s, 0.82, 1.52, 5.4, 0.3, "WHAT WE DELIVERED", size=10.4, color=GREEN, bold=True)
    bullets(s, 0.82, 1.96, 5.4, 2.75, [
        "Full-stack platform: React 18 SPA + Flask REST API + 17-table 3NF DB",
        "13 courses, 5 complete new courses, 56 downloadable chapter PPTX decks",
        "Teacher-controlled exams (autosave, monitor, extend, force-submit, release)",
        "Synchronised live mic/camera/hand state + host moderation and Mute all",
        "Role-aware global search, responsive laptop + phone LAN access",
        "72 pytest, 21 E2E, 32 functional cases, 12 bugs fixed, 62 screenshots",
        "GitHub repo with 4 real authors, 53+ commits, tags v1.0–v1.3, CI workflow",
    ], size=10.1, marker_color=GREEN, gap=6)
    rect(s, 6.78, 1.34, 6.0, 1.72, INDIGO_T, RGBColor(0xC7, 0xD2, 0xFE), radius=0.07)
    textbox(s, 7.02, 1.48, 5.4, 0.3, "LESSONS LEARNED", size=10.4, color=INDIGO, bold=True)
    bullets(s, 7.02, 1.86, 5.45, 1.12, [
        "Design data model and API contract before coding.",
        "Enforce authorization and result masking on the server, not only in UI.",
        "Automate browser E2E — it caught UI/monitor ordering bugs unit tests missed.",
    ], size=9.8, marker_color=INDIGO, gap=3, line_spacing=1.06)
    rect(s, 6.78, 3.22, 6.0, 1.67, WHITE, LINE, radius=0.07)
    textbox(s, 7.02, 3.38, 5.4, 0.3, "FUTURE ROADMAP", size=10.4, color=AMBER, bold=True)
    bullets(s, 7.02, 3.74, 5.45, 1.05, [
        "WebRTC media streams + real screen sharing (state sync already built).",
        "WebSocket push instead of polling; cloud deployment + CI/CD pipeline.",
        "Full-text search index; file uploads for teachers; mobile PWA; AI hints.",
    ], size=9.8, marker_color=AMBER, gap=3, line_spacing=1.06)
    rect(s, 0.55, 5.1, 12.23, 1.62, TEAL_T, RGBColor(0xA7, 0xE3, 0xD9), radius=0.07)
    textbox(s, 0.82, 5.24, 11.7, 0.28, "PRESENTATION & SUBMISSION PACKAGE", size=10.2, color=TEAL, bold=True)
    textbox(s, 0.82, 5.58, 11.8, 1.0,
            "Bright 14-slide 10-minute deck with speaker notes · Bright 16-slide phase report · 19-slide D-4 deck · Expanded final project report PDF · Speaking script PDF + 8 classmate Q&As · Viva guide (46 Qs) · 62 screenshots · 56 chapter PPTX decks · Swagger UI + Postman · GitHub repository & CI workflow.",
            size=10.5, color=INK, bold=True, line_spacing=1.25)
    notes(s, "To summarise the outcome: a complete, verified full-stack platform with rich demo data, downloadable PPTs, teacher controls, live state sync, search and a GitHub-ready repository. Lessons: design data model and API smartly, secure the server, automate E2E. Future work: WebRTC, WebSockets, cloud deployment and full-text search. All presentation and submission assets are included.")

    # 16 — Closing
    closing_slide(
        prs,
        "Let's build smarter classrooms.\nQuestions?",
        "With sincere thanks to Prof. Tan Ling (谈玲) · StarClass v1.3 · github.com/NaidKhan",
        "Thank you for listening. We are ready for questions on any part of StarClass — architecture, 17-table database, API security, 56 PPT materials, teacher controls, live state sync, testing evidence or GitHub workflow.",
    )

    out = DOCS / "Project_Phase_Report.pptx"
    prs.save(str(out))
    print("Saved", out, "slides:", len(prs.slides))


if __name__ == "__main__":
    build_10min_deck()
    build_phase_report()

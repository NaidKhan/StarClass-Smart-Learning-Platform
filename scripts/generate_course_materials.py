"""Generate downloadable lecture slide decks (PPTX) for every course chapter.

Reads the seeded StarClass database and writes one small 16:9 PowerPoint deck per
chapter into frontend/public/course_materials/. The web app serves them at
/course_materials/<file>.pptx and each chapter card shows a Download PPT button.

Usage (after seeding the database):
    python scripts/generate_course_materials.py
"""
from pathlib import Path
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from starclass import create_app  # noqa: E402
from starclass.models import Course  # noqa: E402

OUT = ROOT / "frontend" / "public" / "course_materials"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "Segoe UI"
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x17, 0x1B, 0x36)
TEXT = RGBColor(0x34, 0x40, 0x54)
MUTED = RGBColor(0x66, 0x70, 0x85)
LIGHT = RGBColor(0xF5, 0xF6, 0xFB)
LINE = RGBColor(0xE4, 0xE7, 0xF1)
NAVY = RGBColor(0x10, 0x0E, 0x2B)

PALETTES = {
    "indigo": (RGBColor(0x5B, 0x4B, 0xFF), RGBColor(0x2A, 0x20, 0x86), RGBColor(0xEE, 0xEC, 0xFF)),
    "violet": (RGBColor(0x7C, 0x3A, 0xED), RGBColor(0x3B, 0x1B, 0x80), RGBColor(0xF1, 0xE9, 0xFF)),
    "teal": (RGBColor(0x0D, 0x94, 0x88), RGBColor(0x0B, 0x45, 0x40), RGBColor(0xE3, 0xF6, 0xF4)),
    "amber": (RGBColor(0xD9, 0x77, 0x06), RGBColor(0x6B, 0x36, 0x05), RGBColor(0xFF, 0xF3, 0xDD)),
    "rose": (RGBColor(0xBE, 0x12, 0x3C), RGBColor(0x5B, 0x0A, 0x1E), RGBColor(0xFF, 0xE9, 0xEE)),
    "blue": (RGBColor(0x25, 0x63, 0xEB), RGBColor(0x14, 0x2F, 0x71), RGBColor(0xE8, 0xF1, 0xFF)),
    "emerald": (RGBColor(0x05, 0x96, 0x69), RGBColor(0x06, 0x43, 0x33), RGBColor(0xE6, 0xF7, 0xF1)),
    "slate": (RGBColor(0x47, 0x55, 0x69), RGBColor(0x1E, 0x29, 0x3B), RGBColor(0xF1, 0xF5, 0xF9)),
}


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
    try:
        shp.adjustments[0] = radius
    except Exception:
        pass
    return shp


def textbox(slide, x, y, w, h, value, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, line_spacing=1.08, font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = str(value).split("\n")
    for i, line in enumerate(lines):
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


def add_bullets(slide, x, y, w, h, items, size=15, color=TEXT, bullet_color=None, gap=12):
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
        p.line_spacing = 1.16
        marker = p.add_run()
        marker.text = "●  "
        marker.font.name = FONT
        marker.font.size = Pt(max(8, size - 4))
        marker.font.color.rgb = bullet_color or RGBColor(0x5B, 0x4B, 0xFF)
        run = p.add_run()
        run.text = item
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return tb


def sentences(content):
    raw = (content or "").strip()
    if not raw:
        return ["Review this week's lecture notes and key terminology."]
    chunks = []
    for part in raw.replace(";", ".").split("."):
        part = part.strip()
        if len(part) > 3:
            chunks.append(part + ".")
    return chunks or [raw]


def new_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def header(slide, accent, kicker, title, page, total, course_code):
    rect(slide, 0, 0, 13.333, 0.1, accent, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.62, 0.38, 9.0, 0.25, kicker.upper(), size=10.5, color=accent, bold=True)
    textbox(slide, 0.62, 0.68, 12.0, 0.6, title, size=25, color=INK, bold=True)
    rect(slide, 0.62, 7.02, 12.1, 0.012, LINE, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.62, 7.12, 8.0, 0.22, f"StarClass · {course_code} lecture slides", size=8.5, color=MUTED)
    textbox(slide, 10.9, 7.12, 1.82, 0.22, f"{page:02d} / {total:02d}", size=8.5, color=MUTED, align=PP_ALIGN.RIGHT)


def build_chapter_deck(course, chapter, index, total_chapters, exams, live_titles):
    accent, dark, tint = PALETTES.get(course.cover_color, PALETTES["indigo"])
    teacher = course.teacher.full_name if course.teacher else "StarClass Faculty"
    prs = new_presentation()
    total_slides = 5

    # 1 — Title slide
    s = blank(prs)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = dark
    rect(s, 9.9, -1.1, 4.6, 4.6, RGBColor(0x2C, 0x27, 0x5C), None, shape=MSO_SHAPE.OVAL)
    rect(s, -1.0, 5.2, 3.6, 3.1, RGBColor(0x1B, 0x17, 0x43), None, shape=MSO_SHAPE.OVAL)
    rect(s, 0.72, 0.65, 0.58, 0.58, accent, None, radius=0.28)
    textbox(s, 0.72, 0.76, 0.58, 0.36, "✦", size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, 1.45, 0.70, 6.0, 0.38, "StarClass.", size=22, color=WHITE, bold=True)
    textbox(s, 1.45, 1.06, 6.5, 0.24, "SMART LEARNING PLATFORM · COURSE MATERIALS", size=8.5,
            color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    rect(s, 0.82, 2.08, 4.6, 0.38, RGBColor(0x2A, 0x26, 0x66), None, radius=0.5)
    textbox(s, 0.82, 2.17, 4.6, 0.24, f"{course.code} · CHAPTER {index + 1} OF {total_chapters}", size=10,
            color=RGBColor(0xDC, 0xD6, 0xFF), bold=True, align=PP_ALIGN.CENTER)
    textbox(s, 0.82, 2.72, 11.6, 1.35, chapter.title, size=37, color=WHITE, bold=True, line_spacing=1.04)
    textbox(s, 0.82, 4.36, 11.2, 0.9, course.title, size=19, color=RGBColor(0xD4, 0xD0, 0xF5), line_spacing=1.15)
    rect(s, 0.82, 5.55, 5.6, 0.012, RGBColor(0x36, 0x32, 0x70), shape=MSO_SHAPE.RECTANGLE)
    textbox(s, 0.82, 5.78, 5.5, 0.6, f"Instructor: {teacher}\n{len(chapter.content or '')} chars of guided lecture notes",
            size=11, color=RGBColor(0xA9, 0xA4, 0xD4), line_spacing=1.35)
    textbox(s, 7.0, 5.78, 5.5, 0.6,
            f"Download · read offline · revise before class\n{OUT.name}/{course.code}_Chapter_{index + 1:02d}_Slides.pptx",
            size=9.5, color=RGBColor(0x9C, 0x96, 0xC8), align=PP_ALIGN.RIGHT, line_spacing=1.35)

    # 2 — Chapter overview
    s = blank(prs)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = LIGHT
    header(s, accent, f"{course.code} · Chapter {index + 1} materials", "Chapter overview & learning notes", 2, total_slides, course.code)
    textbox(s, 0.62, 1.42, 12.0, 0.4, f"Topic: {chapter.title}", size=15, color=accent, bold=True)
    notes = sentences(chapter.content)
    rect(s, 0.62, 2.0, 8.2, 4.55, WHITE, LINE, radius=0.06)
    textbox(s, 0.92, 2.2, 7.6, 0.3, "WHAT THIS CHAPTER COVERS", size=10, color=accent, bold=True)
    add_bullets(s, 0.92, 2.68, 7.55, 3.65, notes[:6], size=17, bullet_color=accent, gap=16)
    rect(s, 9.1, 2.0, 3.62, 4.55, dark, None, radius=0.06)
    textbox(s, 9.38, 2.22, 3.08, 0.3, "QUICK FACTS", size=10, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    facts = [
        ("Course", f"{course.code} — {course.title}"),
        ("Instructor", teacher),
        ("Chapter", f"{index + 1} of {total_chapters}"),
        ("Assessments", f"{len(exams)} exam(s) · {len(live_titles)} live session(s)"),
        ("Materials", "Lecture notes · PPT download · curated links"),
    ]
    y = 2.68
    for label, value in facts:
        textbox(s, 9.38, y, 3.05, 0.22, label.upper(), size=8, color=RGBColor(0x9C, 0x96, 0xC8), bold=True)
        textbox(s, 9.38, y + 0.22, 3.05, 0.48, value, size=10.5, color=WHITE, line_spacing=1.12)
        y += 0.72

    # 3 — How to study / concept breakdown
    s = blank(prs)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = LIGHT
    header(s, accent, "Study guide", "Break it down: key ideas to remember", 3, total_slides, course.code)
    cards = notes[:4]
    for i, item in enumerate(cards):
        col = i % 2
        row = i // 2
        x = 0.62 + col * 6.16
        y = 1.5 + row * 2.6
        rect(s, x, y, 5.9, 2.32, WHITE, LINE, radius=0.07)
        rect(s, x, y, 0.1, 2.32, accent, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.3, y + 0.22, 1.1, 0.3, f"0{i + 1}", size=18, color=accent, bold=True)
        textbox(s, x + 0.3, y + 0.72, 5.3, 1.4, item, size=14.5, color=TEXT, line_spacing=1.22)
    if len(cards) < 4:
        tips = [
            "Define each new term in your own words before class.",
            "Connect this week's idea to the course project or exam topics.",
            "Attempt the practice questions in the Question Bank after revising.",
            "Bring questions to the next live session or discussion board.",
        ]
        for j, tip in enumerate(tips[: 4 - len(cards)]):
            k = len(cards) + j
            col = k % 2
            row = k // 2
            x = 0.62 + col * 6.16
            y = 1.5 + row * 2.6
            rect(s, x, y, 5.9, 2.32, tint, accent, radius=0.07)
            textbox(s, x + 0.3, y + 0.24, 5.3, 0.3, "STUDY TIP", size=10, color=accent, bold=True)
            textbox(s, x + 0.3, y + 0.66, 5.3, 1.4, tip, size=14.5, color=TEXT, line_spacing=1.22)

    # 4 — Assessment & support
    s = blank(prs)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = LIGHT
    header(s, accent, "Assessment & support", "How this chapter connects to your assessments", 4, total_slides, course.code)
    rect(s, 0.62, 1.48, 6.0, 5.1, WHITE, LINE, radius=0.07)
    textbox(s, 0.92, 1.7, 5.4, 0.3, "COURSE ASSESSMENTS", size=10, color=accent, bold=True)
    if exams:
        rows = []
        for title, status, minutes, pass_score, released in exams[:4]:
            note = [f"{minutes} min", f"pass {pass_score}%"]
            if status == "draft":
                note.append("draft")
            elif status == "published":
                note.append("open/upcoming")
            else:
                note.append(status)
            if released is False:
                note.append("results withheld until teacher releases")
            rows.append(f"{title} — {', '.join(note)}")
        add_bullets(s, 0.92, 2.16, 5.35, 4.0, rows, size=12.5, bullet_color=accent, gap=12)
    else:
        textbox(s, 0.92, 2.2, 5.3, 0.6, "Assessment details will be announced by your instructor.", size=13, color=TEXT)
    rect(s, 6.78, 1.48, 5.94, 5.1, dark, None, radius=0.07)
    textbox(s, 7.08, 1.7, 5.3, 0.3, "SUPPORT & NEXT STEPS", size=10, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    support = [
        f"Review the chapter notes and this slide deck after class.",
        f"Complete the question-bank practice for {course.code} and check explanations.",
        f"Ask {teacher} in the discussion board or during a live session.",
    ]
    if chapter.resource_url:
        support.append(f"Curated resource: {chapter.resource_url}")
    if live_titles:
        support.append(f"Live classroom: {live_titles[0]}")
    add_bullets(s, 7.08, 2.2, 5.3, 3.9, support, size=12.8, color=RGBColor(0xE5, 0xE7, 0xF3),
                bullet_color=RGBColor(0xFD, 0xBA, 0x74), gap=13)

    # 5 — Recap / next chapter
    s = blank(prs)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = LIGHT
    header(s, accent, "Recap", "Three things to do before the next class", 5, total_slides, course.code)
    checklist = [
        ("01", "Review", f"Re-read your notes for “{chapter.title}” and rewrite one key idea in your own words."),
        ("02", "Practice", f"Answer the {course.code} question-bank questions and read every explanation."),
        ("03", "Ask", "Post one question in Discussions or bring it to the next live session."),
    ]
    for i, (num, head, body) in enumerate(checklist):
        x = 0.62 + i * 4.12
        rect(s, x, 1.62, 3.9, 3.05, WHITE, LINE, radius=0.07)
        rect(s, x, 1.62, 3.9, 0.12, accent, None, shape=MSO_SHAPE.RECTANGLE)
        textbox(s, x + 0.3, 1.98, 1.0, 0.55, num, size=28, color=accent, bold=True)
        textbox(s, x + 0.3, 2.62, 3.2, 0.36, head, size=18, color=INK, bold=True)
        textbox(s, x + 0.3, 3.08, 3.3, 1.3, body, size=12.5, color=TEXT, line_spacing=1.22)
    rect(s, 0.62, 5.05, 12.1, 1.28, dark, None, radius=0.07)
    textbox(s, 0.92, 5.28, 11.5, 0.3, "NEXT CHAPTER", size=10, color=RGBColor(0xB9, 0xB0, 0xFF), bold=True)
    next_title = (next((c.title for c in sorted(course.chapters, key=lambda c: c.order_index) if c.order_index > chapter.order_index), None)
                  or "You have reached the end of this course's chapter sequence — revise and prepare for assessments.")
    textbox(s, 0.92, 5.62, 11.4, 0.5, next_title, size=15.5, color=WHITE, bold=True, line_spacing=1.05)
    return prs


def main():
    app = create_app()
    generated = 0
    with app.app_context():
        courses = Course.query.order_by(Course.id.asc()).all()
        for course in courses:
            chapters = sorted(course.chapters, key=lambda c: (c.order_index, c.id))
            exams = sorted(course.exams, key=lambda e: e.id)
            exam_rows = [(e.title, e.status, e.duration_minutes, e.pass_score, e.results_released) for e in exams]
            live_titles = [s.title for s in sorted(course.live_sessions, key=lambda s: s.id)]
            for index, chapter in enumerate(chapters):
                deck = build_chapter_deck(course, chapter, index, len(chapters), exam_rows, live_titles)
                filename = f"{course.code}_Chapter_{index + 1:02d}_Slides.pptx"
                deck.save(str(OUT / filename))
                generated += 1
                print(f"saved {filename}")
    print(f"Generated {generated} chapter PPT decks in {OUT}")


if __name__ == "__main__":
    main()

"""Generate the diagrams used in the D-2 design report, SRS and presentation slides.

All diagrams are hand-authored SVG (no external services) and written to docs/diagrams/.
Run: python scripts/generate_diagrams.py
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)
FONT = "Segoe UI, Inter, Arial, sans-serif"
MONO = "Consolas, SFMono-Regular, monospace"


def esc(value):
    return escape(str(value))


def svg_open(w, h, bg="#ffffff"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}">'
        f'<defs>'
        f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#6b7280"/></marker>'
        f'<marker id="arrIndigo" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#4f46e5"/></marker>'
        f'<marker id="arrTeal" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#0f766e"/></marker>'
        f'<marker id="arrAmber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#b45309"/></marker>'
        f'<filter id="shadow" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#11152e" flood-opacity="0.08"/></filter>'
        f'</defs>'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
    )


def rect(x, y, w, h, fill="#ffffff", stroke="#e2e6f0", rx=14, sw=1.5, dash=None, opacity=1, shadow=False, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    f = ' filter="url(#shadow)"' if shadow else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}" '
        f'stroke="{stroke}" stroke-width="{sw}"{d}{f} {extra}/>'
    )


def text(x, y, value, size=14, weight=500, fill="#1f2937", anchor="start", family=FONT, opacity=1, spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
        f'font-family="{family}" opacity="{opacity}"{ls}>{esc(value)}</text>'
    )


def p(x, y, value, size=14, weight=500, fill="#1f2937", anchor="start", family=FONT, opacity=1, spacing=None):
    return text(x, y, value, size, weight, fill, anchor, family, opacity, spacing)


def badge(x, y, label, fill="#eef0ff", fg="#4338ca", w=None, h=22, size=11, stroke="none"):
    w = w or max(34, len(label) * size * 0.62 + 16)
    return (
        rect(x, y, w, h, fill, stroke, rx=h / 2, sw=1)
        + text(x + w / 2, y + h / 2 + size * 0.36, label, size=size, weight=700, fill=fg, anchor="middle")
    )


def line(x1, y1, x2, y2, stroke="#cbd2e1", sw=2, dash=None, marker=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}{m}/>'


def path(d, stroke="#cbd2e1", sw=2, dash=None, marker=None, fill="none", opacity=1):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{m} opacity="{opacity}"/>'


def wrap(value, limit):
    words = value.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= limit:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def multiline(x, y, value, size=13, weight=500, fill="#374151", limit=40, lh=None, anchor="start"):
    lh = lh or size * 1.45
    out = []
    for i, row in enumerate(wrap(value, limit)):
        out.append(text(x, y + i * lh, row, size=size, weight=weight, fill=fill, anchor=anchor))
    return "".join(out)


# ============================================================================
# 1. THREE-TIER ARCHITECTURE
# ============================================================================
def architecture():
    w, h = 1400, 820
    s = [svg_open(w, h, "#f6f7fc")]
    s.append(text(48, 54, "StarClass — Three-Tier Architecture", size=30, weight=800, fill="#11152e"))
    s.append(text(48, 84, "Presentation (React 18 SPA)  ⇄  Business Logic (Flask REST API)  ⇄  Data Access (SQLAlchemy ORM + relational database)", size=14.5, fill="#5b647a"))

    # Layer cards
    s.append(rect(40, 118, 350, 600, "#ffffff", "#e3e6f2", rx=22, shadow=True))
    s.append(rect(40, 118, 350, 62, "url(#gradIndigo)", "none", rx=22))
    s.append(rect(40, 160, 350, 20, "url(#gradIndigo)", "none", rx=0))
    s.append(text(62, 145, "PRESENTATION LAYER", size=13, weight=800, fill="#ffffff", spacing="1.4"))
    s.append(text(62, 166, "React 18 SPA · Vite 5 · Ant Design 5", size=12.5, fill="#e5e2ff"))

    s.append(rect(470, 118, 510, 600, "#ffffff", "#e3e6f2", rx=22, shadow=True))
    s.append(rect(470, 118, 510, 62, "url(#gradTeal)", "none", rx=22))
    s.append(rect(470, 160, 510, 20, "url(#gradTeal)", "none", rx=0))
    s.append(text(492, 145, "BUSINESS LOGIC LAYER", size=13, weight=800, fill="#ffffff", spacing="1.4"))
    s.append(text(492, 166, "Flask 3.1 REST API · layered packages", size=12.5, fill="#d5f5f1"))

    s.append(rect(1050, 118, 310, 600, "#ffffff", "#e3e6f2", rx=22, shadow=True))
    s.append(rect(1050, 118, 310, 62, "url(#gradAmber)", "none", rx=22))
    s.append(rect(1050, 160, 310, 20, "url(#gradAmber)", "none", rx=0))
    s.append(text(1072, 145, "DATA ACCESS LAYER", size=13, weight=800, fill="#ffffff", spacing="1.4"))
    s.append(text(1072, 166, "SQLAlchemy ORM · relational DB", size=12.5, fill="#fff1d6"))

    # --- Presentation internals
    for i, (label, color) in enumerate([("Student", "#eef0ff"), ("Teacher", "#e0f6f3"), ("Admin", "#fff2da")]):
        x = 62 + i * 104
        s.append(rect(x, 204, 92, 34, color, "none", rx=17))
        s.append(text(x + 46, 226, label, size=12.5, weight=700, fill="#2b3350", anchor="middle"))
    s.append(rect(60, 256, 310, 344, "#fbfcff", "#dfe3ef", rx=14))
    s.append(rect(60, 256, 310, 34, "#f0f2fa", "#dfe3ef", rx=14))
    s.append(rect(60, 276, 310, 14, "#f0f2fa", "none", rx=0))
    for i, c in enumerate(["#fb7185", "#fbbf24", "#34d399"]):
        s.append(f'<circle cx="{78 + i * 16}" cy="273" r="4.5" fill="{c}"/>')
    s.append(text(140, 278, "app.starclass.local", size=11, fill="#7b849b", family=MONO))
    s.append(text(80, 322, "React 18 + Vite", size=18, weight=800, fill="#11152e"))
    items = [
        ("React Router 6", "role-protected routes · focused exam / live layouts"),
        ("Ant Design 5 + Recharts", "theme tokens · analytics charts on dashboards"),
        ("Axios client", "JWT interceptor · 401 handling · envelope unwrap"),
        ("Global header search", "role-scoped courses · exams · live · staff bank"),
        ("UX states", "loading · friendly errors · empty states · responsive"),
    ]
    for i, (head, desc) in enumerate(items):
        y = 342 + i * 45
        s.append(rect(80, y, 270, 36, "#ffffff", "#e6e9f4", rx=9))
        s.append(f'<circle cx="96" cy="{y + 18}" r="4" fill="#5b4bff"/>')
        s.append(text(108, y + 16, head, size=12, weight=700, fill="#1f2937"))
        s.append(text(108, y + 29, desc, size=10.5, fill="#667085"))
    s.append(badge(60, 624, "No server-side template rendering", "#eef0ff", "#4338ca", size=10.5))
    s.append(text(60, 684, "Deliverable: static SPA bundle", size=12, fill="#667085"))
    s.append(text(60, 702, "consuming only /api REST endpoints.", size=12, fill="#667085"))

    # --- API internals
    layers = [
        ("Security middleware", "JWT HS256 verification · RBAC decorators · CORS · input validation", "#eef0ff", "#cfc8ff", "#4338ca"),
        ("Controllers (Flask blueprints)", "auth · courses · questions · exams · live · admin · public (+ /api/search)", "#f5f3ff", "#ded8ff", "#5b21b6"),
        ("Services (business logic)", "auth · course · question · exam (autosave, monitor, release) · live (state + moderation) · search · dashboard · admin", "#e7f7f4", "#bfe7e0", "#0f766e"),
        ("Repositories (data access)", "SQLAlchemy queries · pagination · usage counts · analytics aggregates", "#eff6ff", "#c7dcfb", "#1d4ed8"),
    ]
    y = 204
    for i, (head, desc, fill, stroke, fg) in enumerate(layers):
        hgt = 72 if i == 2 else 60
        s.append(rect(494, y, 462, hgt, fill, stroke, rx=12))
        s.append(text(512, y + 24, f"{i + 1}. {head}", size=13.5, weight=800, fill=fg))
        s.append(multiline(512, y + 43, desc, size=11.5, fill="#374151", limit=68, lh=15))
        if i < 3:
            s.append(line(725, y + hgt, 725, y + hgt + 16, "#94a3b8", 2, marker="arr"))
        y += hgt + 16
    s.append(rect(494, 546, 462, 68, "#fbfcff", "#dfe3ef", rx=12, dash="5 4"))
    s.append(text(512, 569, "Cross-cutting concerns", size=13, weight=800, fill="#334155"))
    s.append(text(512, 586, "unified envelope {code, message, data} · global error handlers", size=11, fill="#475467"))
    s.append(text(512, 601, "audit logging · Swagger UI (/api/docs) · request pagination", size=11, fill="#475467"))
    s.append(rect(494, 624, 462, 62, "#f8fafc", "#e2e8f0", rx=12))
    s.append(text(512, 647, "Request flow", size=12, weight=800, fill="#334155"))
    s.append(text(512, 667, "HTTP → middleware → controller → service → repository → ORM → DB", size=11, fill="#475467", family=MONO))
    s.append(badge(494, 692, "79 documented REST operations · 57 paths", "#e0f6f3", "#0f766e", w=300, h=20, size=10.5))

    # --- DB internals
    s.append(f'<ellipse cx="1205" cy="214" rx="70" ry="22" fill="#fff5e5" stroke="#e9b968" stroke-width="2"/>')
    s.append(f'<path d="M1135 214 v46 c0 12 31 22 70 22 s70 -10 70 -22 v-46" fill="#fff8ec" stroke="#e9b968" stroke-width="2"/>')
    s.append(text(1205, 220, "SQLite", size=19, weight=800, fill="#92400e", anchor="middle"))
    s.append(text(1205, 266, "MySQL DDL included", size=10.5, fill="#b45309", anchor="middle"))
    s.append(badge(1098, 290, "17 related tables · 3NF · FKs enforced", "#fff2da", "#92400e", w=214, h=21, size=10.5))
    groups = [
        ("Identity", ["users"], 44),
        ("Learning", ["courses · enrollments · chapters", "announcements · discussions · replies"], 57),
        ("Assessment", ["questions · question_options · exams", "exam_questions · exam_attempts", "attempt_answers"], 70),
        ("Live classroom", ["live_sessions · live_messages", "live_participant_states"], 46),
        ("Governance", ["audit_logs"], 44),
    ]
    y = 326
    for head, body_lines, hgt in groups:
        s.append(rect(1070, y, 270, hgt, "#fffdf8", "#f0e1c4", rx=11))
        s.append(text(1084, y + 19, head, size=12, weight=800, fill="#92400e"))
        for j, row in enumerate(body_lines):
            s.append(text(1084, y + 35 + j * 13.5, row, size=10.2, fill="#6b4a1f"))
        y += hgt + 7
    s.append(text(1070, 650, "ON DELETE: CASCADE for owned content,", size=11, fill="#667085"))
    s.append(text(1070, 666, "RESTRICT for teachers, SET NULL for auditors.", size=11, fill="#667085"))
    s.append(text(1070, 688, "All foreign keys declared in schema.sql.", size=11, fill="#667085", weight=600))

    # --- Arrows between layers
    s.append(line(398, 350, 462, 350, "#4f46e5", 3, marker="arrIndigo"))
    s.append(line(462, 420, 398, 420, "#0f766e", 3, marker="arrTeal"))
    s.append(text(430, 332, "HTTPS · REST / JSON", size=11.5, weight=700, fill="#4338ca", anchor="middle"))
    s.append(text(430, 450, "CORS · Bearer JWT", size=11.5, weight=700, fill="#0f766e", anchor="middle"))
    s.append(line(988, 350, 1042, 350, "#b45309", 3, marker="arrAmber"))
    s.append(line(1042, 420, 988, 420, "#475569", 2.5, marker="arr"))
    s.append(text(1016, 332, "ORM / SQL", size=11.5, weight=700, fill="#92400e", anchor="middle"))
    s.append(text(1016, 450, "rows / scalars", size=11, weight=600, fill="#475569", anchor="middle"))

    # Bottom strip
    s.append(rect(40, 742, 1320, 50, "#12102e", "none", rx=16))
    s.append(text(700, 773, "Build order: Database → Backend API → Frontend    ·    69 pytest tests + 21 Playwright E2E    ·    JWT + bcrypt · autosave · live state · global search    ·    Swagger UI /api/docs", size=12.3, weight=600, fill="#e8e5ff", anchor="middle"))
    s.append(f'<defs>'
             f'<linearGradient id="gradIndigo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4f46e5"/><stop offset="1" stop-color="#7c5cff"/></linearGradient>'
             f'<linearGradient id="gradTeal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0f3d5e"/><stop offset="1" stop-color="#0d9488"/></linearGradient>'
             f'<linearGradient id="gradAmber" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b45309"/><stop offset="1" stop-color="#f59e0b"/></linearGradient>'
             f'</defs>')
    s.append("</svg>")
    (OUT / "architecture.svg").write_text("".join(s), encoding="utf-8")


# ============================================================================
# 2. USE CASE DIAGRAM
# ============================================================================
def actor(cx, top, label, color="#4f46e5"):
    head_y = top + 18
    parts = [
        f'<circle cx="{cx}" cy="{head_y}" r="16" fill="#fff" stroke="{color}" stroke-width="3"/>',
        line(cx, head_y + 16, cx, head_y + 62, color, 3),
        line(cx - 25, head_y + 34, cx + 25, head_y + 34, color, 3),
        line(cx, head_y + 62, cx - 22, head_y + 98, color, 3),
        line(cx, head_y + 62, cx + 22, head_y + 98, color, 3),
        text(cx, top + 128, label, size=17, weight=800, fill="#11152e", anchor="middle"),
    ]
    return "".join(parts)


def usecase(cx, cy, label, fill, stroke, fg="#11152e", w=268, h=50):
    # label may contain "\n" for explicit breaks
    lines = label.split("\n")
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2}" ry="{h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    start_y = cy - (len(lines) - 1) * 8 + 4
    for i, row in enumerate(lines):
        out.append(text(cx, start_y + i * 17, row, size=12.5, weight=700, fill=fg, anchor="middle"))
    return "".join(out)


def usecase_diagram():
    w, h = 1440, 980
    s = [svg_open(w, h, "#ffffff")]
    s.append(text(48, 52, "StarClass — Use Case Diagram", size=30, weight=800, fill="#11152e"))
    s.append(text(48, 80, "Three actors and 16 goals inside the system boundary — release 1.1 includes timed exams with autosave/teacher controls, live A/V/hand state and global search", size=13.2, fill="#5b647a"))
    # System boundary
    s.append(rect(300, 105, 840, 745, "#fafaff", "#c7c2ff", rx=26, sw=2))
    s.append(text(720, 138, "StarClass Learning Platform", size=15, weight=800, fill="#4b3be0", anchor="middle", spacing="0.6"))

    student_color, teacher_color, admin_color = "#5b4bff", "#0d9488", "#d97706"
    # Student use cases (left column center x=490)
    left = [
        (182, "Register / Log in"),
        (266, "Browse & enroll in courses"),
        (350, "View chapters & announcements"),
        (438, "Take timed exam"),
        (526, "View results & feedback"),
        (614, "Join live, chat & set A/V state"),
        (702, "Post in discussions"),
    ]
    for cy, label in left:
        s.append(usecase(490, cy, label, "#eef0ff", "#b9b1ff"))
    # Teacher use cases (right column center x=940)
    right = [
        (182, "Manage courses & chapters"),
        (260, "Manage question bank"),
        (338, "Create, publish & release exams"),
        (416, "Monitor live attempts, extend, force-submit & grade"),
        (494, "Host live session, answer Q&A & moderate A/V"),
        (572, "Post announcements & moderate"),
        (650, "View class analytics"),
    ]
    for cy, label in right:
        s.append(usecase(940, cy, label, "#e5f7f4", "#9edbd3"))
    # Admin use cases (middle-lower right column)
    admin_cases = [
        (736, "Manage users, roles & blocks"),
        (806, "Oversee courses, exams & sessions"),
    ]
    for cy, label in admin_cases:
        s.append(usecase(940, cy, label, "#fff4df", "#efc079"))

    # Extend ellipse in the gap
    s.append(usecase(715, 438, "Auto-submit\non timeout", "#fff8ea", "#e5a93c", w=150, h=54))
    s.append(path("M 624 438 C 650 438, 652 438, 640 438", "#b45309", 2, dash="6 4", marker="arrAmber"))
    # redo extend arrow properly from Take timed exam right edge (624) to ellipse left edge (640)
    s.append(path("M 624 438 L 636 438", "#b45309", 2, dash="6 4"))
    s.append(text(632, 424, "«extend»", size=10.5, weight=700, fill="#b45309", anchor="middle"))
    s.append(text(632, 462, "timeout", size=10, fill="#b45309", anchor="middle"))

    # Actors
    s.append(actor(130, 320, "Student", student_color))
    s.append(actor(130, 520, "Teacher", teacher_color))
    s.append(actor(1320, 560, "Administrator", admin_color))

    # Connections: Student -> own goals
    for cy, _label in left[:4]:
        s.append(line(182, 420, 356, cy, "#94a3b8", 1.6))
    for cy, _label in left[4:]:
        s.append(line(182, 448, 356, cy, "#cbd5e1", 1.4, dash="4 4"))
    # Teacher -> goals (right column)
    teacher_goals = right + [admin_cases[1]]
    for cy, _label in right:
        s.append(line(178, 614, 806, cy, "#94a3b8", 1.6))
    s.append(line(178, 628, 806, admin_cases[1][0], "#cbd5e1", 1.4, dash="4 4"))
    # Administrator -> admin goals
    s.append(line(1270, 638, 1074, admin_cases[0][0], "#94a3b8", 1.6))
    s.append(line(1270, 660, 1074, admin_cases[1][0], "#94a3b8", 1.6))

    # Include note box
    s.append(rect(40, 878, 1360, 86, "#f6f7fc", "#e2e6f2", rx=16))
    s.append(text(64, 906, "Relationships", size=13, weight=800, fill="#11152e"))
    s.append(text(64, 927, "«include»  Every protected use case includes JWT verification + role-based access control; every workspace header includes role-scoped global search (/api/search).", size=12.5, fill="#475467"))
    s.append(text(64, 948, "«extend»  Auto-submit on timeout, teacher deadline extension, force-submit and host mute-all extend their base goal only in the stated state.  Dashed actor links are secondary goals.", size=12.5, fill="#475467"))
    s.append("</svg>")
    (OUT / "use-case.svg").write_text("".join(s), encoding="utf-8")


# ============================================================================
# 3. ER DIAGRAM
# ============================================================================
def er_diagram():
    w, h = 1680, 980
    s = [svg_open(w, h, "#ffffff")]
    s.append(text(44, 46, "StarClass — Entity Relationship Diagram (3NF, 17 tables)", size=28, weight=800, fill="#11152e"))
    s.append(text(44, 72, "PK = primary key · FK = foreign key · UQ = unique constraint · 1 : N relationships enforced by database foreign keys", size=13, fill="#5b647a"))

    XS = [40, 310, 580, 850, 1120, 1390]
    BW = 240
    R1, R2, R3 = 100, 390, 680
    H1, H2, H3 = 198, 198, 220
    colors = {
        "identity": ("#4f46e5", "#eef0ff"),
        "learning": ("#0f766e", "#e5f7f4"),
        "assessment": ("#b45309", "#fff4df"),
        "live": ("#be123c", "#ffe9ee"),
        "system": ("#475569", "#f1f5f9"),
    }
    entities = {
        "users": (XS[0], R1, H1, "identity", "UQ", "id", ["email  UQ", "password_hash", "full_name", "role", "status", "student_no  UQ", "avatar_color"]),
        "courses": (XS[1], R1, H1, "learning", None, "id", ["code  UQ", "FK teacher_id", "title", "category", "status", "cover_color", "updated_at"]),
        "enrollments": (XS[2], R1, H1, "learning", "UQ*", "id", ["FK course_id", "FK student_id", "enrolled_at", "UNIQUE(course_id,", "        student_id)"]),
        "chapters": (XS[3], R1, H1, "learning", None, "id", ["FK course_id", "title", "content", "resource_url", "order_index"]),
        "announcements": (XS[4], R1, H1, "learning", None, "id", ["FK course_id", "FK author_id", "title", "content", "created_at"]),
        "discussions": (XS[5], R1, H1, "learning", None, "id", ["FK course_id", "FK author_id", "title", "content", "created_at"]),
        "audit_logs": (XS[0], R2, H2, "system", None, "id", ["FK user_id (SET NULL)", "action", "entity_type", "entity_id", "detail", "created_at"]),
        "questions": (XS[1], R2, H2, "assessment", None, "id", ["FK course_id", "FK teacher_id", "type", "difficulty", "stem", "correct_answer", "explanation"]),
        "question_options": (XS[2], R2, H2, "assessment", "UQ*", "id", ["FK question_id", "option_key", "option_text", "is_correct", "UNIQUE(question_id,", "        option_key)"]),
        "exams": (XS[3], R2, H2, "assessment", None, "id", ["FK course_id", "FK teacher_id", "title", "start_at / end_at", "duration_minutes", "pass_score", "status"]),
        "exam_questions": (XS[4], R2, H2, "assessment", "UQ*", "id", ["FK exam_id", "FK question_id", "points", "order_index", "UNIQUE(exam_id,", "        question_id)"]),
        "live_sessions": (XS[5], R2, H2, "live", None, "id", ["FK course_id", "FK teacher_id", "title", "meeting_code  UQ", "start_at / end_at", "status"]),
        "exam_attempts": (XS[2], R3, H3, "assessment", "UQ*", "id", ["FK exam_id", "FK student_id", "FK graded_by", "status", "objective_score", "subjective_score", "score", "expires_at"]),
        "attempt_answers": (XS[3], R3, H3, "assessment", "UQ*", "id", ["FK attempt_id", "FK question_id", "answer_text", "is_correct", "points_awarded", "graded", "teacher_feedback"]),
        "discussion_replies": (XS[4], R3, H3, "learning", None, "id", ["FK discussion_id", "FK author_id", "content", "created_at"]),
        "live_messages": (XS[5], R3, H3, "live", None, "id", ["FK session_id", "FK user_id", "message_type", "content", "created_at"]),
        "live_participant_states": (XS[0], R3, H3, "live", "UQ*", "id", ["FK session_id", "FK user_id", "is_muted", "is_video_on", "hand_raised", "updated_at"]),
    }

    def box_bottom(name):
        x, y, hh, *_ = entities[name]
        return (x + BW / 2, y + hh)

    def box_top(name):
        x, y, hh, *_ = entities[name]
        return (x + BW / 2, y)

    def box_left(name):
        x, y, hh, *_ = entities[name]
        return (x, y + hh / 2)

    def box_right(name):
        x, y, hh, *_ = entities[name]
        return (x + BW, y + hh / 2)

    def rel(d, lx1, ly1, lx2, ly2, color="#94a3b8"):
        out = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" opacity="0.75"/>']
        out.append(f'<circle cx="{lx1}" cy="{ly1}" r="3.5" fill="{color}"/>')
        out.append(f'<circle cx="{lx2}" cy="{ly2}" r="3.5" fill="{color}"/>')
        out.append(text(lx1, ly1 - 7, "1", size=11, weight=800, fill=color, anchor="middle"))
        out.append(text(lx2, ly2 - 7, "N", size=11, weight=800, fill=color, anchor="middle"))
        return "".join(out)

    lines = []
    # users -> courses (1:N horizontal)
    lines.append(rel("M 280 199 L 310 199", 286, 190, 304, 190))
    # courses -> enrollments
    lines.append(rel("M 550 199 L 580 199", 556, 190, 574, 190))
    # users -> enrollments (bottom to top)
    lines.append(rel("M 160 298 L 160 330 L 700 330 L 700 390", 166, 314, 706, 378, "#a5b4fc"))
    # courses -> chapters / announcements / discussions / row2 tables
    lines.append(rel("M 430 298 L 430 342 L 970 342 L 970 390", 436, 330, 976, 378, "#5eead4"))
    lines.append(rel("M 550 250 L 560 250 L 560 362 L 1240 362 L 1240 390", 566, 352, 1246, 380, "#5eead4"))
    # separate lines for discussions (via even higher lane) is hard; draw from courses right side outside row1? use one combined note; instead draw dedicated from courses bottom to discussions via y=320? Row1 boxes block horizontal; use lane y=320 (above row1 bottom 298? boxes end at 298, so lane y=320 is below row1, clear!)
    lines.append(rel("M 470 298 L 470 318 L 1510 318 L 1510 390", 476, 310, 1516, 378, "#5eead4"))
    lines.append(rel("M 490 298 L 490 326 L 700 326 L 700 390", 496, 320, 694, 378, "#5eead4"))  # courses -> live_sessions? wrong target; keep for courses -> exams (x=970) handled
    # courses -> questions (x=430, row2 top 390) vertical short
    lines.append(rel("M 430 298 L 430 390", 418, 312, 418, 380, "#5eead4"))
    lines.append(rel("M 850 250 L 1320 250 L 1320 372 L 700 372 L 700 390", 1336, 372, 706, 386, "#5eead4"))
    # courses -> live_sessions (center 1510) from right side lane 330; already discussions line uses 318; add one more lane 332
    lines.append(rel("M 520 298 L 520 334 L 1510 334 L 1510 390", 526, 332, 1504, 366, "#5eead4"))
    # row2 adjacent: questions -> question_options; exams -> exam_questions
    lines.append(rel("M 550 480 L 580 480", 556, 470, 574, 470))
    lines.append(rel("M 1090 480 L 1120 480", 1096, 470, 1114, 470))
    # questions -> exam_questions (lane 628)
    lines.append(rel("M 430 588 L 430 628 L 1240 628 L 1240 588", 418, 600, 1246, 606, "#fbbf24"))
    # exams -> exam_attempts (lane 652)
    lines.append(rel("M 970 588 L 970 652 L 700 652 L 700 680", 962, 600, 712, 670, "#fbbf24"))
    # exam_attempts -> attempt_answers
    lines.append(rel("M 820 790 L 850 790", 826, 780, 844, 780, "#fbbf24"))
    # live_sessions -> live_messages
    lines.append(rel("M 1510 588 L 1510 680", 1522, 600, 1522, 668, "#fb7185"))
    # discussions -> discussion_replies (outer right)
    lines.append(rel("M 1630 199 L 1656 199 L 1656 790 L 1360 790", 1644, 190, 1372, 782, "#5eead4"))
    # live_sessions -> live_participant_states (lane 608 between row 2 and row 3, then down the left edge)
    lines.append(rel("M 1510 588 L 1510 608 L 20 608 L 20 790 L 40 790", 1522, 600, 32, 780, "#fb7185"))
    # users -> audit_logs (outer left)
    lines.append(rel("M 40 199 L 20 199 L 20 790 L 40 790", 32, 190, 32, 780, "#94a3b8"))
    s.extend(lines)

    # Draw entity boxes on top
    for name, (x, y, hh, group, uq, pk, attrs) in entities.items():
        head_color, tint = colors[group]
        s.append(rect(x, y, BW, hh, "#ffffff", "#dfe4ef", rx=12, sw=1.5, shadow=True))
        s.append(f'<path d="M {x + 12} {y} h {BW - 24} a 12 12 0 0 1 12 12 v 30 h -{BW} v -30 a 12 12 0 0 1 12 -12 z" fill="{head_color}"/>')
        s.append(text(x + 12, y + 27, name, size=10.5 if len(name) > 20 else (12 if len(name) > 17 else 13.5), weight=800, fill="#ffffff", family=MONO))
        if uq:
            s.append(text(x + BW - 10, y + 27, uq, size=10.5, weight=800, fill="#ffffff", anchor="end"))
        row_y = y + 44
        # PK row
        s.append(badge(x + 8, row_y, "PK", "#fff3d6", "#92400e", w=28, h=17, size=9.5))
        s.append(text(x + 43, row_y + 13, pk, size=11.5, weight=800, fill="#11152e", family=MONO))
        row_y += 20
        for attr in attrs:
            if attr.startswith("FK "):
                payload = attr[3:]
                s.append(badge(x + 8, row_y, "FK", "#e3edff", "#1d4ed8", w=28, h=17, size=9.5))
                # name + optional note
                if "(" in payload:
                    base, note = payload.split(" ", 1)
                    s.append(text(x + 43, row_y + 13, base, size=11, fill="#1f2937", family=MONO))
                    s.append(text(x + 8, row_y + 30, note, size=9.5, fill="#64748b", family=MONO))
                    row_y += 13
                else:
                    s.append(text(x + 43, row_y + 13, payload, size=11, fill="#1f2937", family=MONO))
            elif attr.startswith("UNIQUE") or attr.strip().startswith("student_id)") or attr.strip().startswith("option_key)") or attr.strip().startswith("question_id)"):
                s.append(text(x + 10, row_y + 12, attr.rstrip(), size=9.5, fill="#64748b", family=MONO))
            else:
                s.append(text(x + 43, row_y + 13, attr, size=11, fill="#1f2937", family=MONO))
            row_y += 19

    # Legend box instead of empty cell row3 x=40? Row3 x=40 occupied audit; legend in middle bottom? put legend at x=40,y=930? Hmm no space. Put legend inside canvas bottom strip.
    s.append(rect(40, 922, 1600, 0, "none", "none"))
    s.append(rect(40, 912, 1600, 46, "#f6f7fc", "#e2e6f2", rx=12))
    s.append(text(60, 940, "Colour groups:  Identity  ·  Learning  ·  Assessment  ·  Live classroom  ·  System/Audit      |      Every FK is physically declared in schema.sql (PRAGMA foreign_keys=ON).  User-referencing FKs not drawn as separate lines: author_id, student_id, graded_by, user_id.", size=11.5, fill="#475467"))
    s.append("</svg>")
    (OUT / "er-diagram.svg").write_text("".join(s), encoding="utf-8")


# ============================================================================
# 4. USER FLOW (SWIMLANES)
# ============================================================================
def user_flow():
    w, h = 1600, 880
    s = [svg_open(w, h, "#ffffff")]
    s.append(text(44, 50, "StarClass — User Flow Across the Three Workspaces", size=28, weight=800, fill="#11152e"))
    s.append(text(44, 76, "End-to-end journey: register → learn → assess → improve, with teacher and admin touchpoints", size=13.5, fill="#5b647a"))

    lanes = [
        ("Student", 110, 230, "#eef0ff", "#5b4bff"),
        ("Teacher", 360, 230, "#e5f7f4", "#0d9488"),
        ("Administrator", 610, 210, "#fff4df", "#d97706"),
    ]
    for name, y, hh, tint, color in lanes:
        s.append(rect(36, y, 1528, hh, tint, "#e3e6f2", rx=20, sw=1.2))
        s.append(rect(36, y, 128, hh, color, "none", rx=20))
        s.append(rect(120, y, 44, hh, color, "none", rx=0))
        s.append(text(100, y + hh / 2 - 2, name, size=15, weight=800, fill="#ffffff", anchor="middle"))
        s.append(text(100, y + hh / 2 + 18, "workspace", size=10.5, fill="#ffffff", opacity=0.85, anchor="middle"))

    def step(x, y, w, h, title, sub, border, tint="#ffffff", title_color="#11152e"):
        return (
            rect(x, y, w, h, tint, border, rx=14, sw=1.8, shadow=True)
            + text(x + w / 2, y + 26, title, size=13, weight=800, fill=title_color, anchor="middle")
            + text(x + w / 2, y + 46, sub, size=10.5, fill="#667085", anchor="middle")
        )

    def flow_arrow(x1, y1, x2, y2, color="#64748b", dash=None, label=None):
        out = [line(x1, y1, x2, y2, color, 2.2, dash=dash, marker="arr")]
        if label:
            out.append(text((x1 + x2) / 2, min(y1, y2) - 8, label, size=10.5, weight=700, fill=color, anchor="middle"))
        return "".join(out)

    # Student steps
    sy = 150
    student_steps = [
        (190, "Visit StarClass", "landing page"),
        (390, "Register / Log in", "JWT + bcrypt"),
        (590, "Browse catalog", "search & filters"),
        (790, "Enroll & learn", "chapters / announcements"),
        (990, "Take timed exam", "auto-save + countdown"),
        (1190, "Review result", "score, answers, feedback"),
        (1390, "Live class & chat", "chat / Q&A / raise hand"),
    ]
    for i, (x, title, sub) in enumerate(student_steps):
        s.append(step(x, sy, 170, 66, title, sub, "#b9b1ff"))
        if i < len(student_steps) - 1:
            s.append(flow_arrow(x + 170, sy + 33, student_steps[i + 1][0] - 8, sy + 33, "#6366f1"))

    # Teacher steps
    ty = 400
    teacher_steps = [
        (190, "Teacher dashboard", "pending grading & sessions"),
        (410, "Create course", "chapters + announcements"),
        (630, "Build question bank", "4 question types"),
        (850, "Create & publish exam", "builder + schedule"),
        (1070, "Grade short answers", "points + feedback"),
        (1290, "Host live session", "start / end + Q&A"),
    ]
    for i, (x, title, sub) in enumerate(teacher_steps):
        s.append(step(x, ty, 190, 66, title, sub, "#9edbd3"))
        if i < len(teacher_steps) - 1:
            s.append(flow_arrow(x + 190, ty + 33, teacher_steps[i + 1][0] - 8, ty + 33, "#0d9488"))

    # Admin steps
    ay = 660
    admin_steps = [
        (190, "Admin dashboard", "live platform stats & charts"),
        (450, "Manage users", "create / edit / block / delete"),
        (710, "Oversee content", "all courses, exams & live sessions"),
        (970, "Reports & audit", "course performance + CSV export"),
        (1230, "Monitor activity", "traceable audit log"),
    ]
    for i, (x, title, sub) in enumerate(admin_steps):
        wdt = 220 if i < 4 else 190
        s.append(step(x, ay, wdt, 66, title, sub, "#efc079"))
        if i < len(admin_steps) - 1:
            next_x = admin_steps[i + 1][0]
            s.append(flow_arrow(x + wdt, ay + 33, next_x - 8, ay + 33, "#d97706"))
    # Teacher -> student cross arrows
    s.append(path("M 945 392 L 945 372 L 1075 372 L 1075 224", "#0d9488", 2, dash="6 4", marker="arr"))
    s.append(text(1010, 366, "publishes exam", size=10.5, weight=700, fill="#0f766e", anchor="middle"))
    s.append(path("M 1075 238 L 1075 384", "#6366f1", 2, dash="6 4", marker="arr"))
    s.append(text(1118, 310, "submits attempt → grading queue", size=10.5, weight=700, fill="#4338ca", anchor="start"))
    s.append(path("M 1165 392 L 1165 250", "#0d9488", 2, dash="6 4", marker="arr"))
    s.append(text(1180, 300, "grades → student result", size=10.5, weight=700, fill="#0f766e"))
    s.append(path("M 1385 392 L 1385 246", "#0d9488", 2, dash="6 4", marker="arr"))
    s.append(text(1345, 320, "starts live → students join", size=10.5, weight=700, fill="#0f766e", anchor="end"))
    # Admin governance dashed arrow down
    s.append(path("M 560 650 L 560 484", "#d97706", 2, dash="6 4", marker="arrAmber"))
    s.append(text(568, 558, "user & content governance", size=10.5, weight=700, fill="#b45309"))

    s.append(rect(36, 832, 1528, 34, "#12102e", "none", rx=12))
    s.append(text(800, 854, "Every protected page and API call requires a valid JWT; the sidebar and available actions adapt to the signed-in role.", size=12, weight=600, fill="#e8e5ff", anchor="middle"))
    s.append("</svg>")
    (OUT / "user-flow.svg").write_text("".join(s), encoding="utf-8")


# ============================================================================
# 5. WIREFRAMES (6 screens)
# ============================================================================
def wireframes():
    w, h = 1640, 1220
    s = [svg_open(w, h, "#ffffff")]
    s.append(text(44, 48, "StarClass — UI Wireframes (6 key screens)", size=28, weight=800, fill="#11152e"))
    s.append(text(44, 74, "Low-fidelity layout sketches showing navigation, forms, lists, detail views and user flow between screens", size=13.5, fill="#5b647a"))

    panel_w, panel_h = 500, 535
    xs = [40, 570, 1100]
    ys = [100, 660]

    def panel(x, y, num, title, desc):
        out = [rect(x, y, panel_w, panel_h, "#ffffff", "#e2e6f2", rx=18, sw=1.5, shadow=True)]
        out.append(badge(x + 18, y + 16, f"{num}", "#5b4bff", "#ffffff", w=30, h=22, size=11))
        out.append(text(x + 58, y + 32, title, size=15.5, weight=800, fill="#11152e"))
        out.append(text(x + 18, y + 54, desc, size=11.5, fill="#667085"))
        # inner viewport
        out.append(rect(x + 18, y + 68, panel_w - 36, panel_h - 86, "#f8f9fd", "#d9ddea", rx=12))
        return "".join(out)

    def l(x, y, ww, hh, fill="#ffffff", stroke="#d5d9e6", rx=6, sw=1.2, dash=None, **extra):
        return rect(x, y, ww, hh, fill, stroke, rx=rx, sw=sw, dash=dash, **extra)

    def tl(x, y, value, size=10, weight=600, fill="#475467", anchor="start", **extra):
        return text(x, y, value, size=size, weight=weight, fill=fill, anchor=anchor, **extra)

    # 1. Login
    x, y = xs[0], ys[0]
    s.append(panel(x, y, 1, "Login / Register", "Split layout: brand story + accessible form and demo accounts"))
    bx, by = x + 18, y + 68
    s.append(l(bx, by, 178, panel_h - 86, "#2f2591", "#2f2591", rx=12))
    s.append(text(bx + 16, by + 30, "StarClass.", size=16, weight=800, fill="#ffffff"))
    s.append(tl(bx + 16, by + 52, "Pick up where you", 11, 700, "#ffffff"))
    s.append(tl(bx + 16, by + 68, "left off.", 11, 700, "#ffffff"))
    for i in range(3):
        s.append(l(bx + 16, by + 96 + i * 50, 144, 36, "#453bb3", "#5b52c7", rx=8))
    s.append(tl(bx + 28, by + 118, "Live class · 28 joined", 9, 600, "#e4e0ff"))
    s.append(tl(bx + 28, by + 150, "Student · Teacher · Admin", 9, 600, "#e4e0ff"))
    rx = bx + 198
    s.append(tl(rx, by + 28, "SIGN IN TO STARCLASS", 9, 800, "#5b4bff"))
    s.append(tl(rx, by + 52, "Welcome back", 18, 800, "#11152e"))
    s.append(tl(rx + 10, by + 78, "Email address", 9, 600, "#475467"))
    s.append(l(rx, by + 84, 248, 32))
    s.append(tl(rx + 10, by + 104, "student@starclass.edu", 9, 500, "#667085"))
    s.append(tl(rx + 10, by + 130, "Password", 9, 600, "#475467"))
    s.append(l(rx, by + 136, 248, 32))
    s.append(tl(rx + 10, by + 156, "••••••••••••", 10, 600, "#475467"))
    s.append(l(rx, by + 180, 248, 34, "#5b4bff", "#5b4bff", rx=8))
    s.append(tl(rx + 124, by + 201, "Sign in  →", 11, 800, "#ffffff", anchor="middle"))
    s.append(l(rx, by + 232, 248, 104, "#ffffff", "#d5d9e6", rx=10, dash="4 4"))
    s.append(tl(rx + 12, by + 250, "Try a demo account", 9.5, 800, "#11152e"))
    for i, (role, col) in enumerate([("Student", "#5b4bff"), ("Teacher", "#0d9488"), ("Admin", "#d97706")]):
        s.append(l(rx + 10, by + 260 + i * 24, 228, 20, "#f8f9fd", "#e5e8f2", rx=5))
        s.append(f'<circle cx="{rx + 22}" cy="{by + 270 + i * 24}" r="5" fill="{col}"/>')
        s.append(tl(rx + 34, by + 273 + i * 24, f"{role} demo · one click fill", 8.5, 600, "#475467"))
    s.append(tl(rx + 124, by + 392, "New? Create an account", 9, 600, "#5b4bff", anchor="middle"))

    # 2. Student Dashboard
    x, y = xs[1], ys[0]
    s.append(panel(x, y, 2, "Student Dashboard", "Sidebar + welcome banner + stat cards + course progress + live/results"))
    bx, by = x + 18, y + 68
    s.append(l(bx, by, 92, panel_h - 86, "#ffffff", "#d5d9e6", rx=10))
    s.append(tl(bx + 10, by + 24, "StarClass.", 11, 800, "#11152e"))
    s.append(tl(bx + 10, by + 40, "STUDENT", 7.5, 800, "#98a2b3"))
    for i, name in enumerate(["Dashboard", "Catalog", "My Courses", "Exams", "Results", "Live", "Alerts"]):
        if i == 0:
            s.append(l(bx + 8, by + 56, 76, 22, "#5b4bff", "#5b4bff", rx=6))
            s.append(tl(bx + 16, by + 71, name, 8.5, 700, "#ffffff"))
        else:
            s.append(tl(bx + 16, by + 56 + i * 24 + 15, name, 8.5, 600, "#667085"))
    mx = bx + 104
    s.append(l(mx, by, 344, panel_h - 86, "#ffffff", "#dfe3ef", rx=10))
    s.append(tl(mx + 12, by + 18, "STUDENT WORKSPACE", 7.5, 800, "#98a2b3"))
    s.append(tl(mx + 12, by + 32, "Dashboard", 11, 800, "#11152e"))
    s.append(l(mx + 12, by + 44, 320, 70, "#5b4bff", "#5b4bff", rx=10))
    s.append(tl(mx + 26, by + 66, "Good afternoon, Elena! 👋", 13, 800, "#ffffff"))
    s.append(tl(mx + 26, by + 84, "3 exams waiting · 2 live sessions now", 8.5, 500, "#e6e2ff"))
    s.append(l(mx + 26, by + 92, 74, 16, "#ffffff", "#ffffff", rx=5))
    s.append(tl(mx + 63, by + 103, "Browse courses", 7.5, 700, "#4338ca", anchor="middle"))
    for i in range(4):
        s.append(l(mx + 12 + i * 81, by + 124, 74, 46, "#ffffff", "#e2e6f0", rx=8))
        s.append(tl(mx + 22 + i * 81, by + 142, ["4", "3", "3", "87.5%"][i], 13, 800, "#11152e"))
        s.append(tl(mx + 22 + i * 81, by + 158, ["Courses", "Pending", "Done", "Average"][i], 7.5, 600, "#667085"))
    s.append(l(mx + 12, by + 182, 206, 206, "#fbfbff", "#e2e6f0", rx=10))
    s.append(tl(mx + 22, by + 200, "Continue learning", 9.5, 800, "#11152e"))
    for i in range(2):
        s.append(l(mx + 22 + i * 94, by + 212, 86, 78, "#ffffff", "#e2e6f0", rx=7))
        s.append(l(mx + 22 + i * 94, by + 212, 86, 24, "#5b4bff" if i == 0 else "#0d9488", "#5b4bff" if i == 0 else "#0d9488", rx=7))
        s.append(tl(mx + 28 + i * 94, by + 250, "CS201" if i == 0 else "DS210", 8, 800, "#11152e"))
        s.append(tl(mx + 28 + i * 94, by + 262, "Progress 50%" if i == 0 else "Progress 100%", 7.5, 500, "#667085"))
        s.append(l(mx + 28 + i * 94, by + 272, 72, 5, "#e8eaf5", "#e8eaf5", rx=3))
        s.append(l(mx + 28 + i * 94, by + 272, 36 if i == 0 else 72, 5, "#5b4bff", "#5b4bff", rx=3))
    s.append(l(mx + 228, by + 182, 104, 100, "#fbfbff", "#e2e6f0", rx=10))
    s.append(tl(mx + 236, by + 200, "Live & upcoming", 8.5, 800, "#11152e"))
    s.append(l(mx + 236, by + 210, 88, 30, "#fff0f3", "#f7c7d0", rx=6))
    s.append(l(mx + 236, by + 246, 88, 30, "#fff8e8", "#f1dfbb", rx=6))
    s.append(l(mx + 228, by + 290, 104, 98, "#fbfbff", "#e2e6f0", rx=10))
    s.append(tl(mx + 236, by + 308, "Recent results", 8.5, 800, "#11152e"))
    s.append(l(mx + 236, by + 318, 88, 26, "#e9f9f1", "#c5ebd6", rx=6))
    s.append(l(mx + 236, by + 350, 88, 26, "#fff4e0", "#f1dfbb", rx=6))
    s.append(l(mx + 12, by + 398, 320, 46, "#fbfbff", "#e2e6f0", rx=10))
    s.append(tl(mx + 22, by + 418, "Open & upcoming exams", 9.5, 800, "#11152e"))
    s.append(tl(mx + 22, by + 432, "Exam row · date badge · status pill · Start exam button", 7.5, 500, "#667085"))

    # 3. Course Detail
    x, y = xs[2], ys[0]
    s.append(panel(x, y, 3, "Course Detail", "Course hero + tabs (overview, chapters, announcements, exams, live, discussions)"))
    bx, by = x + 18, y + 68
    s.append(tl(bx, by + 14, "← My Courses  /  CS201", 8.5, 600, "#667085"))
    s.append(l(bx, by + 24, 464, 86, "#ffffff", "#e2e6f0", rx=10))
    s.append(l(bx + 10, by + 34, 104, 66, "#4f46e5", "#4f46e5", rx=8))
    s.append(tl(bx + 20, by + 90, "CS201", 12, 800, "#ffffff"))
    s.append(badge(bx + 128, by + 36, "Computer Science", "#f1f3f8", "#475467", w=92, h=17, size=7.5))
    s.append(tl(bx + 128, by + 72, "Data Structures & Algorithms", 14, 800, "#11152e"))
    s.append(tl(bx + 128, by + 88, "6 chapters · 2 exams · 2 live sessions · 40 students", 8, 500, "#667085"))
    s.append(l(bx + 382, by + 40, 72, 22, "#e7f8ef", "#c5ebd6", rx=7))
    s.append(tl(bx + 418, by + 55, "Enrolled ✓", 8, 700, "#12805c", anchor="middle"))
    s.append(l(bx + 382, by + 68, 72, 24, "#5b4bff", "#5b4bff", rx=7))
    s.append(tl(bx + 418, by + 84, "Continue →", 8, 700, "#ffffff", anchor="middle"))
    s.append(l(bx, by + 120, 464, 32, "#ffffff", "#e2e6f0", rx=9))
    for i, name in enumerate(["Overview", "Chapters (6)", "Announcements (3)", "Exams (2)", "Live (2)", "Discussions"]):
        tx = bx + 10 + i * 76
        if i == 0:
            s.append(l(tx, by + 125, 66, 22, "#eeecff", "#eeecff", rx=6))
            s.append(tl(tx + 33, by + 140, name, 7.5, 700, "#4f46e5", anchor="middle"))
        else:
            s.append(tl(tx + 34, by + 140, name, 7.2, 600, "#667085", anchor="middle"))
    s.append(l(bx, by + 162, 292, 210, "#ffffff", "#e2e6f0", rx=10))
    s.append(tl(bx + 14, by + 184, "About this course", 11, 800, "#11152e"))
    for i in range(4):
        s.append(l(bx + 14, by + 196 + i * 13, 262 - (i % 2) * 32, 6, "#e8eaf3", "#e8eaf3", rx=3))
    for i in range(4):
        s.append(f'<circle cx="{bx + 20}" cy="{by + 276 + i * 22}" r="4.5" fill="#16a34a"/>')
        s.append(l(bx + 32, by + 272 + i * 22, 210 - (i % 2) * 30, 7, "#e4e7f1", "#e4e7f1", rx=3))
    s.append(l(bx + 304, by + 162, 160, 104, "#ffffff", "#e2e6f0", rx=10))
    s.append(tl(bx + 318, by + 184, "Your instructor", 10, 800, "#11152e"))
    s.append(f'<circle cx="{bx + 330}" cy="{by + 208}" r="15" fill="#0f766e"/>')
    s.append(tl(bx + 352, by + 206, "Daniel Chen", 9, 700, "#11152e"))
    s.append(tl(bx + 352, by + 218, "Computer Science", 7.5, 500, "#667085"))
    s.append(l(bx + 318, by + 234, 132, 6, "#e8eaf3", "#e8eaf3", rx=3))
    s.append(l(bx + 318, by + 246, 100, 6, "#e8eaf3", "#e8eaf3", rx=3))
    s.append(l(bx + 304, by + 276, 160, 96, "#f4f2ff", "#ddd8ff", rx=10))
    s.append(tl(bx + 318, by + 296, "Ready for the next step?", 9, 800, "#3f3a8a"))
    s.append(l(bx + 318, by + 310, 132, 20, "#5b4bff", "#5b4bff", rx=6))
    s.append(tl(bx + 384, by + 324, "Go to exams", 8, 700, "#ffffff", anchor="middle"))
    s.append(l(bx, by + 384, 464, 56, "#ffffff", "#e2e6f0", rx=10))
    s.append(tl(bx + 14, by + 404, "Course syllabus", 10, 800, "#11152e"))
    s.append(tl(bx + 14, by + 424, "01  Complexity Analysis   ·   02  Arrays, Linked Lists & Stacks   ·   03  Queues & Hash Tables", 7.5, 500, "#667085"))

    # 4. Exam Delivery
    x, y = xs[0], ys[1]
    s.append(panel(x, y, 4, "Exam Delivery (Timed)", "Focused full-screen layout: timer, one question at a time, navigator, submit modal"))
    bx, by = x + 18, y + 68
    s.append(l(bx, by, 464, 34, "#ffffff", "#dfe3ef", rx=8))
    s.append(f'<circle cx="{bx + 20}" cy="{by + 17}" r="8" fill="#5b4bff"/>')
    s.append(tl(bx + 36, by + 21, "Midterm Exam: Data Structures & Algorithms", 9, 800, "#11152e"))
    s.append(l(bx + 330, by + 6, 60, 22, "#eeecff", "#d6d0ff", rx=7))
    s.append(tl(bx + 360, by + 21, "59:58", 9, 800, "#4338ca", anchor="middle"))
    s.append(l(bx + 396, by + 6, 58, 22, "#5b4bff", "#5b4bff", rx=7))
    s.append(tl(bx + 425, by + 21, "Submit", 8, 700, "#ffffff", anchor="middle"))
    s.append(l(bx, by + 46, 302, 250, "#ffffff", "#e2e6f0", rx=12))
    s.append(tl(bx + 16, by + 68, "QUESTION 1 OF 7", 8, 700, "#667085"))
    s.append(badge(bx + 186, by + 54, "Single Choice", "#eeecff", "#4338ca", w=64, h=17, size=7.5))
    s.append(badge(bx + 254, by + 54, "5 pts", "#e7f8ef", "#12805c", w=38, h=17, size=7.5))
    s.append(l(bx + 16, by + 84, 266, 18, "#f1f2f8", "#f1f2f8", rx=5))
    s.append(tl(bx + 24, by + 97, "What is the worst-case time complexity of binary search?", 9.5, 700, "#11152e"))
    for i, label in enumerate(["A", "B", "C", "D"]):
        yy = by + 116 + i * 42
        s.append(l(bx + 16, yy, 270, 34, "#f7f5ff" if i == 0 else "#ffffff", "#5b4bff" if i == 0 else "#e2e6f0", rx=9, sw=1.5 if i == 0 else 1.1))
        s.append(f'<circle cx="{bx + 34}" cy="{yy + 17}" r="10" fill="{"#5b4bff" if i == 0 else "#f1f3f8"}"/>')
        s.append(tl(bx + 34, yy + 21, label, 8.5, 800, "#ffffff" if i == 0 else "#667085", anchor="middle"))
        s.append(tl(bx + 52, yy + 21, ["O(log n)", "O(n)", "O(n log n)", "O(1)"][i], 9, 600, "#1f2937"))
        if i == 0:
            s.append(f'<circle cx="{bx + 272}" cy="{yy + 17}" r="7" fill="#5b4bff"/><path d="M {bx + 268} {yy + 17} l 3 3 l 5 -6" stroke="#ffffff" stroke-width="1.8" fill="none"/>')
    s.append(l(bx + 314, by + 46, 150, 250, "#ffffff", "#e2e6f0", rx=12))
    s.append(f'<circle cx="{bx + 368}" cy="{by + 96}" r="32" fill="none" stroke="#e8eaf5" stroke-width="7"/>')
    s.append(f'<circle cx="{bx + 368}" cy="{by + 96}" r="32" fill="none" stroke="#5b4bff" stroke-width="7" stroke-dasharray="190 202" transform="rotate(-90 {bx + 368} {by + 96})"/>')
    s.append(tl(bx + 368, by + 101, "59:58", 10, 800, "#11152e", anchor="middle"))
    s.append(tl(bx + 328, by + 148, "Question navigator", 8, 800, "#11152e"))
    for i in range(7):
        gx = bx + 326 + (i % 4) * 29
        gy = by + 158 + (i // 4) * 29
        s.append(l(gx, gy, 23, 23, "#5b4bff" if i == 0 else ("#eeecff" if i < 5 else "#ffffff"), "#5b4bff" if i == 0 else "#d8d3ff", rx=6))
        s.append(tl(gx + 11.5, gy + 15, str(i + 1), 7.5, 800, "#ffffff" if i == 0 else "#4338ca", anchor="middle"))
    s.append(l(bx + 322, by + 228, 134, 34, "#fff8ea", "#f1dfbb", rx=7))
    s.append(tl(bx + 330, by + 248, "Focus mode: 0 tab switches", 6.8, 600, "#9a5b13"))
    s.append(l(bx, by + 306, 302, 30))
    s.append(l(bx + 238, by + 306, 64, 30, "#5b4bff", "#5b4bff", rx=8))
    s.append(tl(bx + 270, by + 325, "Next →", 8, 700, "#ffffff", anchor="middle"))
    s.append(tl(bx + 14, by + 326, "✓ Answer saved on this device", 8, 600, "#12805c"))
    s.append(l(bx, by + 346, 464, 42, "#ffffff", "#e2e6f0", rx=8))
    s.append(tl(bx + 14, by + 366, "Submit your exam?  →  7 answered · 0 unanswered · 0 flagged", 8.5, 700, "#11152e"))
    s.append(l(bx + 372, by + 356, 80, 22, "#5b4bff", "#5b4bff", rx=6))
    s.append(tl(bx + 412, by + 371, "Submit now", 7.5, 700, "#ffffff", anchor="middle"))

    # 5. Live Classroom
    x, y = xs[1], ys[1]
    s.append(panel(x, y, 5, "Live Classroom", "Dark stage with presenter + screen share, host controls and live chat / Q&A panel"))
    bx, by = x + 18, y + 68
    s.append(l(bx, by, 464, 410, "#0f1329", "#1c2342", rx=12))
    s.append(l(bx, by, 464, 30, "#0b0f22", "#1c2342", rx=12))
    s.append(tl(bx + 12, by + 19, "★ StarClass", 9, 800, "#ffffff"))
    s.append(tl(bx + 88, by + 19, "Live Workshop: Recursion & Binary Trees", 8, 700, "#e5e7eb"))
    s.append(badge(bx + 356, by + 7, "● LIVE", "#3b1626", "#fda4af", w=46, h=16, size=7))
    s.append(badge(bx + 408, by + 7, "SC-7K2M9Q", "#1e2547", "#c7d2fe", w=48, h=16, size=6.5))
    s.append(l(bx + 10, by + 40, 290, 276, "#4f46e5", "#6d5cff", rx=12))
    s.append(l(bx + 10, by + 40, 290, 276, "#6d4dff", "#6d5cff", rx=12, opacity=0.75))
    s.append(badge(bx + 24, by + 56, "● LIVE ON AIR", "#4b1d33", "#fecdd3", w=70, h=16, size=6.5))
    s.append(tl(bx + 24, by + 96, "CS201 · LIVE CLASS", 7, 800, "#e0dcff", spacing="0.8"))
    s.append(tl(bx + 24, by + 124, "Live Workshop:", 16, 800, "#ffffff"))
    s.append(tl(bx + 24, by + 144, "Recursion & Binary Trees", 16, 800, "#ffffff"))
    s.append(l(bx + 24, by + 160, 172, 6, "#b9aeff", "#b9aeff", rx=3))
    s.append(l(bx + 24, by + 172, 140, 6, "#a99dff", "#a99dff", rx=3))
    for i in range(3):
        s.append(l(bx + 24, by + 190 + i * 22, 112 - i * 12, 15, "#3d2fb3", "#5b4bd6", rx=5))
    s.append(l(bx + 208, by + 118, 78, 126, "#1c1947", "#6d5cff", rx=10, opacity=0.92))
    s.append(f'<circle cx="{bx + 247}" cy="{by + 154}" r="22" fill="#3b2fb3" stroke="#a5b4fc" stroke-width="2"/>')
    s.append(tl(bx + 247, by + 158, "DC", 10, 800, "#ffffff", anchor="middle"))
    s.append(tl(bx + 247, by + 194, "Daniel Chen", 7.5, 700, "#ffffff", anchor="middle"))
    s.append(tl(bx + 247, by + 206, "Host · Presenting", 6.5, 500, "#c7d2fe", anchor="middle"))
    for i in range(8):
        s.append(l(bx + 222 + i * 6, by + 228 - (i % 3) * 5, 3, 8 + (i % 4) * 3, "#6ee7b7", "#6ee7b7", rx=1.5))
    for i in range(4):
        s.append(l(bx + 16 + i * 38, by + 286, 32, 22, "#1b2140", "#364067", rx=11))
    s.append(l(bx + 204, by + 286, 88, 22, "#4a3414", "#b8892f", rx=11))
    s.append(tl(bx + 248, by + 300, "✋ Raise hand", 7, 700, "#fde68a", anchor="middle"))
    # right panel white
    px = bx + 310
    s.append(l(px, by + 40, 144, 276, "#ffffff", "#dfe3ef", rx=12))
    s.append(tl(px + 12, by + 60, "Chat 3   Q&A 7   People 14", 7.5, 700, "#4f46e5"))
    for i, (name, col) in enumerate([("Daniel Chen", "#4f46e5"), ("Aisha Khan", "#be123c"), ("Noah Williams", "#0f766e")]):
        yy = by + 78 + i * 56
        s.append(f'<circle cx="{px + 18}" cy="{yy + 10}" r="9" fill="{col}"/>')
        s.append(tl(px + 32, yy + 7, name, 6.5, 700, "#11152e"))
        s.append(l(px + 32, yy + 12, 98, 30, "#f4f5fa", "#e8eaf3", rx=7))
        s.append(l(px + 38, yy + 19, 82, 4, "#cbd2e1", "#cbd2e1", rx=2))
        s.append(l(px + 38, yy + 27, 62, 4, "#cbd2e1", "#cbd2e1", rx=2))
    s.append(l(px + 8, by + 286, 128, 22, "#ffffff", "#dfe3ef", rx=7))
    s.append(l(px + 98, by + 286, 38, 22, "#5b4bff", "#5b4bff", rx=7))
    s.append(l(bx + 10, by + 326, 444, 72, "#161c38", "#28325b", rx=10))
    s.append(tl(bx + 22, by + 346, "Live Workshop: Recursion & Binary Trees", 8.5, 700, "#ffffff"))
    s.append(tl(bx + 22, by + 360, "CS201 · Hosted by Daniel Chen · 40 invited", 7, 500, "#94a3b8"))
    s.append(l(bx + 350, by + 340, 90, 24, "#252e55", "#3a466f", rx=7))
    s.append(tl(bx + 395, by + 356, "End session", 7, 700, "#fca5a5", anchor="middle"))

    # 6. Teacher Grading / Builder
    x, y = xs[2], ys[1]
    s.append(panel(x, y, 6, "Teacher — Question Bank & Grading", "Data tables and drawers: reusable questions, exam builder, manual short-answer grading"))
    bx, by = x + 18, y + 68
    s.append(tl(bx, by + 14, "QUESTION BANK", 8, 800, "#5b4bff"))
    s.append(tl(bx, by + 32, "Question Bank", 14, 800, "#11152e"))
    s.append(l(bx + 360, by + 12, 104, 24, "#5b4bff", "#5b4bff", rx=7))
    s.append(tl(bx + 412, by + 28, "+ New question", 7.5, 700, "#ffffff", anchor="middle"))
    s.append(l(bx, by + 48, 464, 26, "#ffffff", "#e2e6f0", rx=7))
    s.append(tl(bx + 12, by + 65, "Search question text…", 7.5, 500, "#98a2b3"))
    s.append(tl(bx + 254, by + 65, "All courses ▾     All types ▾     All levels ▾", 7.5, 600, "#475467"))
    s.append(l(bx, by + 82, 290, 162, "#ffffff", "#e2e6f0", rx=10))
    for i in range(4):
        yy = by + 92 + i * 36
        s.append(f'<rect x="{bx + 10}" y="{yy}" width="22" height="22" rx="6" fill="#eeecff"/>')
        s.append(tl(bx + 21, yy + 15, "?", 8, 800, "#4f46e5", anchor="middle"))
        s.append(l(bx + 40, yy + 3, 196, 6, "#cfd5e3", "#cfd5e3", rx=3))
        s.append(l(bx + 40, yy + 13, 130, 5, "#e6e9f2", "#e6e9f2", rx=2.5))
        s.append(badge(bx + 236, yy + 3, ["Single", "Multiple", "True/False", "Short"][i], "#f1f3f8", "#475467", w=44, h=14, size=6.2))
    s.append(l(bx + 298, by + 82, 166, 162, "#ffffff", "#e2e6f0", rx=10))
    s.append(tl(bx + 310, by + 100, "Edit question drawer", 8.5, 800, "#11152e"))
    s.append(tl(bx + 310, by + 116, "Course / Type / Difficulty", 7, 500, "#667085"))
    s.append(l(bx + 310, by + 124, 142, 18, "#f8f9fd", "#dfe3ef", rx=5))
    s.append(tl(bx + 310, by + 154, "Question stem", 7, 600, "#667085"))
    s.append(l(bx + 310, by + 160, 142, 26, "#f8f9fd", "#dfe3ef", rx=5))
    for i in range(3):
        s.append(l(bx + 310, by + 192 + i * 17, 14, 14, "#16a34a" if i == 0 else "#ffffff", "#16a34a" if i == 0 else "#cfd5e3", rx=4))
        s.append(l(bx + 330, by + 196 + i * 17, 118, 6, "#dfe3ee", "#dfe3ee", rx=3))
    s.append(l(bx, by + 254, 464, 156, "#ffffff", "#e2e6f0", rx=10))
    s.append(tl(bx + 14, by + 274, "Grading drawer · Review attempt · Elena Petrova", 9.5, 800, "#11152e"))
    s.append(badge(bx + 398, by + 262, "Pending review", "#fff3dd", "#b45309", w=64, h=16, size=6.5))
    for i in range(4):
        s.append(l(bx + 14 + i * 110, by + 284, 102, 32, "#f8f9fd", "#e6e9f2", rx=7))
        s.append(tl(bx + 24 + i * 110, by + 298, ["Score", "Objective", "Short answers", "Tab switches"][i], 6.4, 600, "#667085"))
        s.append(tl(bx + 24 + i * 110, by + 310, ["35 / 45", "35", "Awaiting", "0"][i], 8, 800, "#11152e"))
    s.append(l(bx + 14, by + 324, 290, 42, "#fffdf8", "#f0dfbd", rx=8))
    s.append(tl(bx + 24, by + 340, "Short answer · Student response", 7.2, 700, "#475467"))
    s.append(l(bx + 24, by + 346, 244, 5, "#cfd5e3", "#cfd5e3", rx=2.5))
    s.append(l(bx + 24, by + 355, 190, 5, "#dfe3ee", "#dfe3ee", rx=2.5))
    s.append(l(bx + 312, by + 324, 138, 19, "#ffffff", "#cfd5e3", rx=5))
    s.append(tl(bx + 322, by + 337, "Points: 9 / 10", 7, 700, "#11152e"))
    s.append(l(bx + 312, by + 348, 138, 28, "#ffffff", "#cfd5e3", rx=5))
    s.append(tl(bx + 322, by + 361, "Feedback for student…", 6.8, 500, "#98a2b3"))
    s.append(l(bx + 366, by + 384, 84, 18, "#5b4bff", "#5b4bff", rx=6))
    s.append(tl(bx + 408, by + 396, "Save grades", 6.8, 700, "#ffffff", anchor="middle"))

    s.append(text(820, 1204, "Screen flow: Login → Dashboard → Catalog / Course Detail → Exam Delivery → Result review → Live Classroom · Teacher & Admin workspaces mirror the same navigation shell.", size=12, fill="#667085", anchor="middle"))
    s.append("</svg>")
    (OUT / "wireframes.svg").write_text("".join(s), encoding="utf-8")


if __name__ == "__main__":
    architecture()
    usecase_diagram()
    er_diagram()
    user_flow()
    wireframes()
    print("SVG diagrams written to", OUT)

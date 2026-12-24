"""Build the two print-ready StarClass final project reports (PDF + Markdown).

Outputs:
  docs/pdf/Final_Project_Report_No_Code.pdf
  docs/pdf/Final_Project_Report_With_Code_Appendix.pdf
  docs/Final_Project_Report_With_Code_Appendix.md
  D:\\software project\\Project_Reports\\StarClass_Project_Report_*.pdf + sources

The body text comes from docs/Final_Project_Report_No_Code.md. The second report
reuses the exact same body and appends an automated Appendix B with core source files.
"""
from pathlib import Path
import html as html_lib
import re
import shutil

import fitz  # PyMuPDF
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PDF_DIR = DOCS / "pdf"
OUT_DIR = ROOT.parent / "Project_Reports"

BASE_MD = DOCS / "Final_Project_Report_No_Code.md"
WITH_MD = DOCS / "Final_Project_Report_With_Code_Appendix.md"
PDF_NO_CODE = PDF_DIR / "Final_Project_Report_No_Code.pdf"
PDF_WITH_CODE = PDF_DIR / "Final_Project_Report_With_Code_Appendix.pdf"

TEAM = [
    ("Khattak Naid Khan", "Team Leader", "202353080141", "assets/team/khattak_naid_khan.png"),
    ("Mubashir Ali", "Backend, Database & QA", "202353080133", "assets/team/mubashir_ali.png"),
    ("Musab Khan", "Frontend & UX", "202353080123", "assets/team/musab_khan.png"),
    ("Shah Daud", "Documentation & QA", "202353080169", "assets/team/shah_daud.png"),
]

# Core source files printed in Appendix B (complete files; the rest of the source is in the ZIP/GitHub)
CODE_FILES = [
    ("database/schema.sql", "sql"),
    ("backend/starclass/security.py", "python"),
    ("backend/starclass/grading.py", "python"),
    ("backend/starclass/services/auth_service.py", "python"),
    ("backend/starclass/services/exam_service.py", "python"),
    ("backend/starclass/services/live_service.py", "python"),
    ("backend/starclass/services/search_service.py", "python"),
    ("backend/starclass/controllers/exams_controller.py", "python"),
    ("frontend/src/api/client.js", "javascript"),
    ("frontend/src/context/AuthContext.jsx", "jsx"),
    ("frontend/src/App.jsx", "jsx"),
    ("frontend/src/components/GlobalSearch.jsx", "jsx"),
    ("frontend/src/pages/TakeExamPage.jsx", "jsx"),
]

BASE_CSS = r"""
@page { size: A4; margin: 16mm 15mm 18mm 15mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', 'Inter', Arial, sans-serif; color: #263244; font-size: 10.1pt; line-height: 1.58; margin: 0; }
h1, h2, h3, h4 { font-family: 'Segoe UI', 'Inter', Arial, sans-serif; color: #171b36; line-height: 1.25; }
h2 { font-size: 17pt; margin: 0 0 12px; padding: 0 0 7px; border-bottom: 2px solid #dcd8ff; color: #2f2591; break-before: page; break-after: avoid; }
h2#abstract { break-before: auto; }
h3 { font-size: 12.6pt; margin: 16px 0 6px; color: #1c2550; break-after: avoid; }
h4 { font-size: 11pt; margin: 12px 0 5px; color: #24304a; break-after: avoid; }
p { margin: 5px 0 9px; }
a { color: #4338ca; text-decoration: none; }
strong { color: #111827; }
ul, ol { margin: 5px 0 10px; padding-left: 20px; }
li { margin-bottom: 3px; }
code { font-family: 'Consolas', 'SFMono-Regular', monospace; font-size: 8.8pt; background: #f3f4fa; color: #3f3a8f; padding: 1px 4px; border-radius: 4px; }
pre { background: #f8fafc; color: #1e293b; padding: 9px 11px; border: 1px solid #dbe4f0; border-radius: 7px; white-space: pre-wrap; word-break: break-word; font-size: 8.2pt; line-height: 1.42; break-inside: avoid; margin: 8px 0 12px; }
pre code { background: transparent; color: inherit; padding: 0; font-size: 8.2pt; }
table { width: 100%; border-collapse: collapse; margin: 7px 0 13px; font-size: 8.1pt; line-height: 1.38; }
thead { display: table-header-group; }
th { background: #efedff; color: #2f2591; text-align: left; padding: 5px 6px; border: 1px solid #d9d5f5; font-weight: 700; font-size: 8pt; }
td { padding: 4px 6px; border: 1px solid #e3e6f0; vertical-align: top; word-break: normal; overflow-wrap: break-word; }
.code-summary { font-size: 7.9pt; }
.code-summary td:nth-child(2) code { word-break: normal; overflow-wrap: anywhere; white-space: normal; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #fafaff; }
img { max-width: 100%; height: auto; }
em { color: #475467; }
hr { border: none; border-top: 1px solid #e6e9f2; margin: 16px 0; }
/* Cover */
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; background: linear-gradient(155deg, #ffffff 0%, #f2f5ff 48%, #e6ecff 100%); border: 1px solid #d8e2f8; border-radius: 16px; padding: 0; page-break-after: always; position: relative; overflow: hidden; }
.cover-bar { height: 10px; display: flex; }
.cover-bar span:nth-child(1) { flex: 5; background: #4338ca; }
.cover-bar span:nth-child(2) { flex: 1.2; background: #d97706; }
.cover-bar span:nth-child(3) { flex: 1.4; background: #0f766e; }
.cover-inner { padding: 16mm 16mm 12mm; display: flex; flex-direction: column; height: 100%; justify-content: space-between; }
.cover-top { display: flex; justify-content: space-between; align-items: flex-start; }
.brand { display: flex; align-items: center; gap: 10px; font-size: 21pt; font-weight: 800; color: #171b36; letter-spacing: -0.02em; }
.brand .mark { width: 36px; height: 36px; border-radius: 10px; background: #4338ca; color: #fff; display: inline-flex; align-items: center; justify-content: center; font-size: 19pt; }
.brand-sub { font-size: 8pt; letter-spacing: .14em; color: #4338ca; font-weight: 700; margin-top: 3px; }
.edition { text-align: right; font-size: 8pt; font-weight: 700; letter-spacing: .06em; color: #0f766e; background: #e6fffa; border: 1px solid #a7e3d9; border-radius: 999px; padding: 5px 12px; max-width: 76mm; line-height: 1.35; }
.cover-main { padding-top: 3mm; }
.kicker { display: inline-block; background: #e0e7ff; color: #3730a3; border-radius: 999px; padding: 4px 12px; font-size: 8pt; font-weight: 700; letter-spacing: .06em; margin-bottom: 9px; }
.cover h1 { font-size: 35pt; line-height: 1.05; margin: 0 0 4px; color: #111827; letter-spacing: -0.03em; border: none; padding: 0; }
.cover h1 span { font-size: 23pt; color: #4338ca; font-weight: 700; }
.cover .report-label { font-size: 15pt; font-weight: 700; color: #0f766e; margin: 4px 0 8px; }
.cover .lead { font-size: 10.4pt; color: #374151; line-height: 1.5; max-width: 154mm; margin: 0 0 10px; }
.cover-team { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 10px; margin: 8px 0 10px; }
.cover-member { display: flex; align-items: center; gap: 9px; background: #fff; border: 1px solid #dce5f5; border-radius: 10px; padding: 6px 9px; }
.cover-member img { width: 14mm; height: 14mm; border-radius: 50%; object-fit: cover; border: 2px solid #4338ca; }
.cover-member b { display: block; font-size: 9.8pt; color: #111827; }
.cover-member small { display: block; font-size: 8pt; color: #4b5563; line-height: 1.35; }
.cover-meta { display: grid; grid-template-columns: 1.15fr 1fr; gap: 6px 14px; background: rgba(255,255,255,.75); border: 1px solid #d8e2f8; border-radius: 10px; padding: 9px 12px; font-size: 8.4pt; color: #374151; line-height: 1.45; }
.cover-meta b { display: block; font-size: 7pt; text-transform: uppercase; letter-spacing: .07em; color: #4338ca; margin-bottom: 1px; }
.cover-foot { border-top: 1px solid #d8e2f8; padding-top: 7px; display: flex; justify-content: space-between; gap: 10px; font-size: 7.8pt; color: #6b7280; }
/* TOC */
.toc { border: 1px solid #e0e5f7; background: #fbfcff; border-radius: 10px; padding: 10px 14px; margin-top: 4px; }
.toc-row { display: flex; align-items: baseline; gap: 6px; padding: 3px 0; font-size: 10pt; color: #25304a; border-bottom: 1px dotted #e3e8f4; }
.toc-row:last-child { border-bottom: none; }
.toc-row .toc-title { font-weight: 600; }
.toc-row .toc-dots { flex: 1; border-bottom: 1px dotted #c3cbe0; transform: translateY(-3px); }
.toc-row .toc-page { min-width: 18px; text-align: right; color: #4338ca; font-weight: 700; font-variant-numeric: tabular-nums; }
/* Figures */
.fig { margin: 10px auto 13px; text-align: center; width: 100%; break-inside: avoid; }
.fig img { max-width: 96%; max-height: 112mm; border: 1px solid #d7e0ef; border-radius: 7px; padding: 2px; background: #fff; }
.fig figcaption { font-size: 8.4pt; color: #4b5563; margin-top: 4px; line-height: 1.4; text-align: center; }
.fig-row { display: flex; gap: 10px; align-items: flex-start; break-inside: avoid; margin: 8px 0 12px; }
.fig-row .fig { flex: 1; margin: 0; }
.fig-row .fig img { max-height: 84mm; max-width: 100%; }
.prof-fig img { width: 46mm; height: 46mm; border-radius: 50%; border: 3px solid #6d28d9; padding: 0; }
/* Team cards */
.team-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin: 10px 0 15px; }
.team-card { display: flex; gap: 9px; align-items: flex-start; border: 1px solid #dce5f5; border-radius: 10px; padding: 9px 10px; background: #f8faff; break-inside: avoid; font-size: 8.8pt; line-height: 1.42; }
.team-card img { width: 18mm; height: 18mm; border-radius: 50%; object-fit: cover; border: 2px solid #4338ca; flex: none; }
.team-card b { font-size: 9.6pt; color: #111827; }
.team-card span { display: block; color: #475467; margin-top: 2px; }
/* Source code appendix */
.file-title { font-size: 12.4pt; color: #1e1b4b; margin: 0 0 3px; padding: 0 0 4px; border-bottom: 1px solid #dbe4f5; break-before: page; break-after: avoid; }
.file-title:first-of-type { break-before: auto; }
.file-meta { font-size: 8.2pt; color: #64748b; margin: 0 0 5px; }
.highlight { margin: 0 0 6px; }
.highlight pre { font-family: 'Consolas', 'SFMono-Regular', monospace; font-size: 7.05pt; line-height: 1.32; background: #f8fafc; border: 1px solid #dbe4f0; border-radius: 6px; padding: 7px 8px; white-space: pre-wrap; word-break: break-word; overflow-wrap: anywhere; margin: 0 0 8px; }
.highlight pre code { background: transparent; padding: 0; font-size: 7.05pt; }
.code-summary { font-size: 7.9pt; }
"""

PYGMENTS_CSS = ""  # filled from Pygments friendly style

COVER_HTML = """
<div class="cover">
  <div class="cover-bar"><span></span><span></span><span></span></div>
  <div class="cover-inner">
    <div class="cover-top">
      <div>
        <div class="brand"><span class="mark">✦</span> StarClass.</div>
        <div class="brand-sub">SMART LEARNING PLATFORM · VERSION 1.3</div>
      </div>
      <div class="edition">{edition}</div>
    </div>
    <div class="cover-main">
      <div class="kicker">SOFTWARE PROJECT DEVELOPMENT TRAINING · TOPIC T-08 EXTENDED</div>
      <h1>StarClass<br><span>Smart Learning Platform</span></h1>
      <div class="report-label">Final Project Report</div>
      <p class="lead">A complete, role-based learning platform with courses, downloadable chapter slides, teacher-controlled timed exams, a synchronised live classroom, role-aware search and full administration.</p>
      <div class="cover-team">{team_cards}</div>
      <div class="cover-meta">
        <div><b>Course</b>Software Project Development Training · 32 academic hours · 16 sessions</div>
        <div><b>Course Instructor</b>Prof. Tan Ling (谈玲) · School of Computer Science and Software · NUIST</div>
        <div><b>Topic</b>T-08 Online Quiz &amp; Self-Assessment Tool — extended to StarClass</div>
        <div><b>GitHub / Date</b>github.com/NaidKhan/StarClass-Smart-Learning-Platform · December 24, 2026</div>
      </div>
    </div>
    <div class="cover-foot">
      <span>React 18 · Ant Design · Flask REST API · SQLAlchemy · SQLite 3NF · JWT + bcrypt</span>
      <span>English · Print-ready A4</span>
    </div>
  </div>
</div>
"""


def make_cover(edition):
    cards = "\n".join(
        f'<div class="cover-member"><img src="{img}" alt="{name}"><div><b>{name}</b>'
        f'<small>{role} · {sid}</small></div></div>'
        for name, role, sid, img in TEAM
    )
    return COVER_HTML.format(edition=edition, team_cards=cards)


def body_and_headings(md_text):
    lines = md_text.splitlines()
    idx = 0
    if lines and lines[0].startswith("# "):
        idx = 1
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
        if idx < len(lines) and lines[idx].startswith("## "):
            idx += 1
    body_md = "\n".join(lines[idx:])
    headings = [ln[3:].strip() for ln in body_md.splitlines() if ln.startswith("## ") and not ln.startswith("### ")]
    return body_md, headings


def toc_html(headings, page_map):
    items = []
    for h in headings:
        if h.strip().lower() == "table of contents":
            continue
        page = page_map.get(h, "")
        items.append(
            f'<div class="toc-row"><span class="toc-title">{html_lib.escape(h)}</span>'
            f'<span class="toc-dots"></span><span class="toc-page">{page}</span></div>'
        )
    return '<div class="toc">' + "\n".join(items) + "</div>"


def make_html(md_text, edition, page_map):
    body_md, headings = body_and_headings(md_text)
    body_html = markdown.markdown(
        body_md,
        extensions=["tables", "fenced_code", "codehilite", "toc", "sane_lists", "attr_list", "md_in_html"],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "highlight", "linenums": False}},
    )
    toc = toc_html(headings, page_map)
    if '<div id="toc-placeholder"></div>' in body_html:
        body_html = body_html.replace('<div id="toc-placeholder"></div>', toc, 1)
    else:
        body_html = re.sub(r'<div id="toc-placeholder">\s*</div>', toc, body_html, count=1)
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>StarClass Final Project Report</title>
<style>{BASE_CSS}\n{PYGMENTS_CSS}</style></head>
<body>{make_cover(edition)}{body_html}</body></html>"""


def heading_page_map(pdf_path, headings):
    doc = fitz.open(pdf_path)
    pages = [re.sub(r"\s+", " ", p.get_text()) for p in doc]
    toc_idx = next((i for i, t in enumerate(pages) if "Table of Contents" in t), None)
    large_lines = {}
    for i, page in enumerate(doc):
        if i == toc_idx:
            continue
        d = page.get_text("dict")
        for b in d.get("blocks", []):
            if b.get("type") != 0:
                continue
            for line in b.get("lines", []):
                spans = line.get("spans", [])
                if not spans:
                    continue
                size = max(s.get("size", 0) for s in spans)
                text = re.sub(r"\s+", " ", "".join(s.get("text", "") for s in spans)).strip()
                if size >= 13.8 and text:
                    large_lines.setdefault(text, i + 1)
    mapping = {}
    for h in headings:
        key = re.sub(r"\s+", " ", h.strip())
        if key == "Table of Contents":
            mapping[h] = (toc_idx + 1) if toc_idx is not None else ""
            continue
        if key in large_lines:
            mapping[h] = large_lines[key]
            continue
        # fallback: prefix / full-text search skipping cover and TOC page
        found = None
        pref = key[:30]
        for k, pg in large_lines.items():
            if k.startswith(pref) or pref.startswith(k[:30]):
                found = pg
                break
        if not found:
            for i, text in enumerate(pages):
                if i == 0 or i == toc_idx:
                    continue
                if key in text:
                    found = i + 1
                    break
        mapping[h] = found or ""
    doc.close()
    return mapping


def build_with_code_md():
    base = BASE_MD.read_text(encoding="utf-8").rstrip()
    parts = [base, "", "## Appendix B: Core Source Code", ""]
    parts.append(
        "The complete source code — every backend module, every frontend page, styles, tests, scripts and database scripts — "
        "is included in the submitted ZIP archive and in the GitHub repository. "
        "This appendix prints the core files that best explain how StarClass works: the database schema, security and grading helpers, "
        "the main exam and live services, the exam controller, and the most important frontend modules. "
        "Each listing is a complete file copied from the final project, not a shortened excerpt."
    )
    parts.append("")
    parts.append('<table class="code-summary"><thead><tr><th>Listing</th><th>File</th><th>Lines</th><th>Purpose</th></tr></thead><tbody>')
    purposes = {
        "database/schema.sql": "Complete 17-table SQLite schema with indexes and constraints",
        "backend/starclass/security.py": "bcrypt hashing, JWT issuing/validation and role decorator",
        "backend/starclass/grading.py": "Answer normalisation and objective grading rules",
        "backend/starclass/services/auth_service.py": "Registration, login, profile and password service",
        "backend/starclass/services/exam_service.py": "Exam authoring, delivery, autosave, monitor, extend, force-submit, release and grading",
        "backend/starclass/services/live_service.py": "Live sessions, chat, participant state sync and host moderation",
        "backend/starclass/services/search_service.py": "Role-scoped global search queries",
        "backend/starclass/controllers/exams_controller.py": "REST endpoints for exam and attempt actions",
        "frontend/src/api/client.js": "Axios client, JWT header and LAN API host detection",
        "frontend/src/context/AuthContext.jsx": "Login session persistence and role-aware auth context",
        "frontend/src/App.jsx": "Application routes and protected route mapping",
        "frontend/src/components/GlobalSearch.jsx": "Header search UI with grouped results",
        "frontend/src/pages/TakeExamPage.jsx": "Timed exam page with local/server autosave and state polling",
    }
    for idx, (rel, lang) in enumerate(CODE_FILES, 1):
        p = ROOT / rel
        n = len(p.read_text(encoding="utf-8", errors="ignore").splitlines())
        parts.append(f'<tr><td>B.{idx}</td><td><code>{html_lib.escape(rel)}</code></td><td>{n}</td><td>{html_lib.escape(purposes.get(rel, ""))}</td></tr>')
    parts.append("</tbody></table>")
    parts.append("")
    for idx, (rel, lang) in enumerate(CODE_FILES, 1):
        p = ROOT / rel
        code = p.read_text(encoding="utf-8").rstrip("\n")
        n = len(code.splitlines())
        fence = "````" if "```" in code else "```"
        parts.append(f'<h3 class="file-title">B.{idx} {html_lib.escape(rel)}</h3>')
        parts.append(f'<p class="file-meta">File: <code>{html_lib.escape(rel)}</code> · {n} lines · complete listing</p>')
        parts.append("")
        parts.append(f"{fence}{lang}\n{code}\n{fence}")
        parts.append("")
    WITH_MD.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")
    return WITH_MD.read_text(encoding="utf-8")


def render_pdf(html_text, out_path, footer_label, browser_ctx):
    tmp_html = DOCS / "_build_final_report.html"
    tmp_html.write_text(html_text, encoding="utf-8")
    page = browser_ctx.new_page()
    page.goto(tmp_html.as_uri(), wait_until="load")
    page.wait_for_timeout(700)
    footer = (
        '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:7px;color:#7b8794;width:100%;'
        'padding:0 15mm;display:flex;justify-content:space-between;align-items:center;">'
        f'<span>{html_lib.escape(footer_label)}</span>'
        '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
    )
    page.pdf(
        path=str(out_path),
        format="A4",
        print_background=True,
        display_header_footer=True,
        header_template="<div></div>",
        footer_template=footer,
        margin={"top": "14mm", "bottom": "17mm", "left": "14mm", "right": "14mm"},
    )
    page.close()
    tmp_html.unlink(missing_ok=True)


def build_report(md_text, out_pdf, footer_label, edition, browser_ctx):
    _, headings = body_and_headings(md_text)
    first_pass = out_pdf.with_name(out_pdf.stem + "_pass1.pdf")
    render_pdf(make_html(md_text, edition, {}), first_pass, footer_label, browser_ctx)
    page_map = heading_page_map(first_pass, headings)
    first_pass.unlink(missing_ok=True)
    render_pdf(make_html(md_text, edition, page_map), out_pdf, footer_label, browser_ctx)
    doc = fitz.open(out_pdf)
    pages = doc.page_count
    doc.close()
    print(f"Built {out_pdf.name}: {pages} pages ({out_pdf.stat().st_size / 1024:.0f} KB)")
    return page_map


def main():
    global PYGMENTS_CSS
    from pygments.formatters import HtmlFormatter
    PYGMENTS_CSS = HtmlFormatter(style="friendly").get_style_defs(".highlight")

    PDF_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base_md = BASE_MD.read_text(encoding="utf-8")
    with_md = build_with_code_md()

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        ctx = browser.new_context(viewport={"width": 1240, "height": 1754})
        build_report(
            base_md,
            PDF_NO_CODE,
            "StarClass Final Project Report · Presentation Edition (No Code) · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan",
            "PRESENTATION EDITION · NO CODE<br>Clean report for printing and presentation",
            ctx,
        )
        build_report(
            with_md,
            PDF_WITH_CODE,
            "StarClass Final Project Report · Complete Edition with Source Code Appendix · Team Leader Khattak Naid Khan (202353080141)",
            "COMPLETE EDITION · WITH CODE APPENDIX<br>Same report + core source code listings",
            ctx,
        )
        browser.close()

    # easy-to-find copies for printing
    shutil.copy2(PDF_NO_CODE, OUT_DIR / "StarClass_Project_Report_Presentation_Edition_No_Code.pdf")
    shutil.copy2(PDF_WITH_CODE, OUT_DIR / "StarClass_Project_Report_Complete_Edition_With_Code_Appendix.pdf")
    shutil.copy2(BASE_MD, OUT_DIR / "StarClass_Project_Report_No_Code.md")
    shutil.copy2(WITH_MD, OUT_DIR / "StarClass_Project_Report_With_Code_Appendix.md")
    print("Copied PDFs and Markdown sources to", OUT_DIR)


if __name__ == "__main__":
    main()

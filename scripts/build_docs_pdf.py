"""Render the D-1/D-2/D-3 markdown reports (and Viva guide) to styled PDF files using Chrome."""
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "pdf"
OUT.mkdir(parents=True, exist_ok=True)

DOCS_TO_BUILD = [
    ("D-1_SRS.md", "D-1_SRS.pdf", "D-1 · Software Requirements Specification", "Requirements baseline — 81 functional + 24 non-functional requirements, use cases, data dictionary & glossary"),
    ("D-2_System_Design.md", "D-2_System_Design.pdf", "D-2 · System Design & Development Report", "Three-tier architecture, 17-table ER diagram, 3NF data dictionary, REST API contract (79 operations), wireframes & security design"),
    ("D-3_Test_Report.md", "D-3_Test_Report.pdf", "D-3 · Test Report", "Test plan, 32 functional cases, 72 pytest + 21 E2E results, 12-bug log & code-freeze checklist"),
    ("VIVA_QA.md", "Viva_QA_Guide.pdf", "Viva & Defense Q&A Guide", "45 questions and model answers covering every part of the project, including release 1.2 additions"),
    ("10min_Speaking_Script_and_QA.md", "10min_Speaking_Script_and_QA.pdf", "10-Minute Representation Guide", "Exact slide-by-slide speaking script, demo logins, phone/laptop LAN access and 8 classmate questions with answers"),
]

CSS = """
@page { size: A4; margin: 17mm 14mm 18mm 14mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', 'Inter', Arial, sans-serif; color: #344054; font-size: 10.2pt; line-height: 1.56; margin: 0; }
h1, h2, h3, h4 { font-family: 'Segoe UI', 'Inter', Arial, sans-serif; color: #171b36; line-height: 1.22; letter-spacing: -0.02em; }
h2 { font-size: 17pt; margin: 24px 0 10px; padding-bottom: 6px; border-bottom: 2px solid #e6e3ff; color: #2f2591; break-after: avoid; }
h3 { font-size: 12.8pt; margin: 18px 0 7px; color: #11152e; break-after: avoid; }
h4 { font-size: 11.4pt; margin: 14px 0 6px; color: #171b36; break-after: avoid; }
p { margin: 6px 0 9px; }
a { color: #4b3be0; text-decoration: none; }
strong { color: #171b36; }
ul, ol { margin: 6px 0 10px; padding-left: 20px; }
li { margin-bottom: 3px; }
code { font-family: 'Consolas', 'SFMono-Regular', monospace; font-size: 8.8pt; background: #f3f4fa; color: #3f3a8f; padding: 1px 4px; border-radius: 4px; }
pre { background: #12102e; color: #e8e5ff; padding: 11px 13px; border-radius: 9px; overflow-x: auto; white-space: pre-wrap; word-break: break-word; font-size: 8.3pt; line-height: 1.45; break-inside: avoid; margin: 8px 0 12px; }
pre code { background: transparent; color: inherit; padding: 0; font-size: 8.3pt; }
table { width: 100%; border-collapse: collapse; margin: 8px 0 14px; font-size: 8.2pt; line-height: 1.38; }
thead { display: table-header-group; }
th { background: #efedff; color: #2f2591; text-align: left; padding: 6px 7px; border: 1px solid #d9d5f5; font-weight: 700; font-size: 8pt; }
td { padding: 5px 7px; border: 1px solid #e3e6f0; vertical-align: top; word-break: break-word; }
td:first-child, th:first-child, td:last-child, th:last-child { white-space: nowrap; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #fafaff; }
img { max-width: 100%; height: auto; display: block; margin: 10px auto 4px; border: 1px solid #e3e6f0; border-radius: 8px; }
em { color: #667085; }
blockquote { margin: 10px 0; padding: 10px 14px; background: #f4f2ff; border-left: 4px solid #5b4bff; border-radius: 0 8px 8px 0; font-size: 9.8pt; }
hr { border: none; border-top: 1px solid #e6e9f2; margin: 18px 0; }
/* Cover */
.cover { height: 252mm; display: flex; flex-direction: column; justify-content: space-between; background: linear-gradient(155deg, #12102e 0%, #2a2086 58%, #4b39d9 100%); color: #fff; border-radius: 18px; padding: 28mm 20mm 18mm; page-break-after: always; position: relative; overflow: hidden; }
.cover .brand { display: flex; align-items: center; gap: 11px; font-size: 21pt; font-weight: 800; letter-spacing: -0.03em; }
.cover .brand .mark { width: 38px; height: 38px; border-radius: 11px; background: #7c6cff; display: inline-flex; align-items: center; justify-content: center; font-size: 20pt; }
.cover .kicker { display: inline-block; background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.2); border-radius: 999px; padding: 6px 14px; font-size: 8.5pt; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #dcd6ff; margin-bottom: 14px; }
.cover h1 { color: #fff; font-size: 31pt; line-height: 1.1; margin: 0 0 12px; letter-spacing: -0.035em; border: none; padding: 0; }
.cover .subtitle { color: rgba(255,255,255,.82); font-size: 12pt; line-height: 1.55; max-width: 130mm; margin: 0 0 8px; }
.cover .meta { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 18px; background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.14); border-radius: 12px; padding: 14px 16px; font-size: 9pt; color: rgba(255,255,255,.86); margin-top: 12mm; }
.cover .meta b { color: #fff; display: block; font-size: 7.6pt; text-transform: uppercase; letter-spacing: .07em; margin-bottom: 1px; }
.cover .foot { color: rgba(255,255,255,.55); font-size: 8.3pt; border-top: 1px solid rgba(255,255,255,.15); padding-top: 12px; display: flex; justify-content: space-between; }
.cover .stars { font-size: 11pt; color: #ffc857; letter-spacing: 2px; margin-bottom: 9px; }
/* TOC */
.toc { background: #fafaff; border: 1px solid #e6e3ff; border-radius: 10px; padding: 12px 16px; margin: 0 0 14px; font-size: 8.8pt; break-after: page; }
.toc::before { content: 'Contents'; display: block; font-size: 14pt; font-weight: 800; color: #2f2591; margin-bottom: 6px; }
.toc ul { list-style: none; padding-left: 12px; margin: 2px 0; columns: 2; column-gap: 18px; }
.toc > ul { padding-left: 0; }
.toc li { margin-bottom: 2px; break-inside: avoid; }
.toc a { color: #344054; }
.toc a:hover { color: #4b3be0; }
.page-break { page-break-after: always; }
"""


def build_html(md_path, doc_title, doc_subtitle):
    raw = md_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    # Remove the first H1 and optional H2 from body (they are placed on the cover).
    body_start = 0
    if lines and lines[0].startswith("# "):
        body_start = 1
        if len(lines) > 1 and lines[1].startswith("## "):
            body_start = 2
    body_md = "[TOC]\n\n" + "\n".join(lines[body_start:])
    body_html = markdown.markdown(body_md, extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"])
    toc_match = re.search(r'<div class="toc">.*?</div>', body_html, flags=re.S)
    toc_html = ""
    if toc_match:
        toc_html = toc_match.group(0)
        body_html = body_html.replace(toc_html, "", 1)
    cover = f"""
    <div class="cover">
      <div>
        <div class="brand"><span class="mark">✦</span> StarClass.</div>
        <div style="font-size:8pt;letter-spacing:.15em;color:rgba(255,255,255,.55);margin-top:5px;font-weight:700;">SMART LEARNING PLATFORM</div>
      </div>
      <div>
        <div class="stars">★ ★ ★ ★ ★</div>
        <span class="kicker">Software Project Development Training · Final Deliverable</span>
        <h1>{doc_title}</h1>
        <p class="subtitle">{doc_subtitle}</p>
        <div class="meta">
          <div><b>Course</b>Software Project Development Training (32 hours · 16 sessions)</div>
          <div><b>Topic</b>T-08 Online Quiz &amp; Self-Assessment — extended to a Chaoxing-style platform</div>
          <div><b>Team</b>StudentID1 — Member A (Backend, DB, Testing) · StudentID2 — Member B (Frontend, UX, Docs)</div>
          <div><b>Version / Date</b>v1.2 · December 23, 2026</div>
        </div>
      </div>
      <div class="foot"><span>React 18 · Ant Design · Flask REST API · SQLAlchemy · SQLite 3NF · JWT + bcrypt</span><span>English</span></div>
    </div>
    """
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>{doc_title}</title><style>{CSS}</style></head>
    <body>{cover}{toc_html}{body_html}</body></html>"""
    return html


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context()
        for md_name, pdf_name, title, subtitle in DOCS_TO_BUILD:
            md_path = DOCS / md_name
            if not md_path.exists():
                print("skip missing", md_name)
                continue
            html = build_html(md_path, title, subtitle)
            tmp_html = DOCS / f"_build_{md_path.stem}.html"
            tmp_html.write_text(html, encoding="utf-8")
            page = context.new_page()
            page.goto(tmp_html.as_uri(), wait_until="load")
            page.wait_for_timeout(500)
            page.pdf(
                path=str(OUT / pdf_name),
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template='<div></div>',
                footer_template='<div style="font-family:Segoe UI,Arial,sans-serif;font-size:7.5px;color:#98a2b3;width:100%;padding:0 14mm;display:flex;justify-content:space-between;"><span>StarClass v1.2 · Software Project Development Training · D-1 / D-2 / D-3 / Viva / 10-min Guide</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>',
                margin={"top": "14mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
            )
            page.close()
            tmp_html.unlink(missing_ok=True)
            pdf_path = OUT / pdf_name
            print(f"PDF built: {pdf_name} ({pdf_path.stat().st_size // 1024} KB)")
        browser.close()


if __name__ == "__main__":
    main()

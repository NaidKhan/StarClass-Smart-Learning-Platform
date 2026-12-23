"""Render the StarClass markdown deliverables to styled PDF files using Chrome.

Builds the D-1/D-2/D-3 reports, Viva guide, 10-minute speaking guide, expanded
Project Report and GitHub Repository Guide into docs/pdf/.
"""
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "pdf"
OUT.mkdir(parents=True, exist_ok=True)

TEAM_LINE = ("Team Leader <b>Khattak Naid Khan</b> (202353080141) · Mubashir Ali (202353080133) · "
             "Musab Khan (202353080123) · Shah Daud (202353080169)")
REPO = "github.com/NaidKhan/StarClass-Smart-Learning-Platform"
PROFILE = "github.com/NaidKhan"

DOCS_TO_BUILD = [
    ("D-1_SRS.md", "D-1_SRS.pdf", "D-1 — Software Requirements Specification",
     "Requirements baseline (v1.3) — 81 functional + 24 non-functional requirements, team roles & day/phase contributions, use cases, data dictionary & glossary"),
    ("D-2_System_Design.md", "D-2_System_Design.pdf", "D-2 — System Design & Development Report",
     "Three-tier architecture, 17-table ER diagram, 3NF data dictionary, REST API contract (79 operations), security design, wireframes, team roles & GitHub workflow (v1.3)"),
    ("D-3_Test_Report.md", "D-3_Test_Report.pdf", "D-3 — Test Report",
     "Test plan, four-member QA contributions & day/phase matrix, 32 functional cases, 72 pytest + 21 E2E results, 12-bug log & v1.3 freeze checklist"),
    ("VIVA_QA.md", "Viva_QA_Guide.pdf", "Viva & Defense Q&A Guide",
     "46 questions and model answers covering every part of the project, including four-member contributions, GitHub workflow and release 1.2–1.3 additions"),
    ("10min_Speaking_Script_and_QA.md", "10min_Speaking_Script_and_QA.pdf", "10-Minute Representation Guide",
     "Exact slide-by-slide script for the bright 13-slide deck, demo logins, phone/LAN access, team day/phase contributions and 8 classmate questions with answers"),
    ("Project_Report.md", "Project_Report.pdf", "Final Project Report (v1.3)",
     "Expanded final report — team identities, day/phase contributions, architecture, 17-table database, security, GitHub/CI workflow, testing evidence, demo accounts and declarations"),
    ("GitHub_Repository_Guide.md", "GitHub_Repository_Guide.pdf", "GitHub Repository Guide",
     "Repository link github.com/NaidKhan/StarClass-Smart-Learning-Platform, real author mapping, push commands, teacher checklist and contribution evidence"),
]

WIDE_DOCS = {"Project_Report.md", "GitHub_Repository_Guide.md"}
WRAP_FIRST_DOCS = {"D-2_System_Design.md"}  # FK/data-dictionary tables have long first-column names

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
td:first-child, th:first-child { white-space: nowrap; }
body.wrap-first td:first-child, body.wrap-first th:first-child { white-space: normal; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #fafaff; }
img { max-width: 100%; height: auto; display: block; margin: 10px auto 4px; border: 1px solid #e3e6f0; border-radius: 8px; }
em { color: #667085; }
blockquote { margin: 10px 0; padding: 10px 14px; background: #f4f2ff; border-left: 4px solid #5b4bff; border-radius: 0 8px 8px 0; font-size: 9.8pt; }
hr { border: none; border-top: 1px solid #e6e9f2; margin: 18px 0; }
/* Cover */
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; background: linear-gradient(155deg, #12102e 0%, #2a2086 58%, #4b39d9 100%); color: #fff; border-radius: 18px; padding: 22mm 18mm 14mm; page-break-after: always; position: relative; overflow: hidden; }
.cover .brand { display: flex; align-items: center; gap: 11px; font-size: 21pt; font-weight: 800; letter-spacing: -0.03em; }
.cover .brand .mark { width: 38px; height: 38px; border-radius: 11px; background: #7c6cff; display: inline-flex; align-items: center; justify-content: center; font-size: 20pt; }
.cover .kicker { display: inline-block; background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.2); border-radius: 999px; padding: 5px 13px; font-size: 8.2pt; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #dcd6ff; margin-bottom: 12px; }
.cover h1 { color: #fff; font-size: 28pt; line-height: 1.1; margin: 0 0 10px; letter-spacing: -0.035em; border: none; padding: 0; }
.cover .subtitle { color: rgba(255,255,255,.84); font-size: 11pt; line-height: 1.5; max-width: 142mm; margin: 0 0 6px; }
.cover .meta { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 16px; background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.14); border-radius: 12px; padding: 12px 15px; font-size: 8.4pt; line-height: 1.42; color: rgba(255,255,255,.88); margin-top: 7mm; }
.cover .meta b { color: #fff; display: block; font-size: 7.2pt; text-transform: uppercase; letter-spacing: .07em; margin-bottom: 1px; }
.cover .meta .wide { grid-column: 1 / -1; }
.cover .foot { color: rgba(255,255,255,.58); font-size: 8pt; border-top: 1px solid rgba(255,255,255,.15); padding-top: 10px; display: flex; justify-content: space-between; gap: 12px; }
.cover .stars { font-size: 11pt; color: #ffc857; letter-spacing: 2px; margin-bottom: 8px; }
/* TOC */
.toc { background: #fafaff; border: 1px solid #e6e3ff; border-radius: 10px; padding: 12px 16px; margin: 0 0 14px; font-size: 8.8pt; break-after: page; }
.toc::before { content: 'Contents'; display: block; font-size: 14pt; font-weight: 800; color: #2f2591; margin-bottom: 6px; }
.toc ul { list-style: none; padding-left: 12px; margin: 2px 0; columns: 2; column-gap: 18px; }
.toc > ul { padding-left: 0; columns: 1; }
.toc li { margin-bottom: 2px; break-inside: avoid; }
.toc a { color: #344054; }
.toc a:hover { color: #4b3be0; }
.page-break { page-break-after: always; }
/* Wide-table docs (Project Report, GitHub guide): let every column wrap naturally */
body.wide-table table { font-size: 7.8pt; line-height: 1.36; table-layout: auto; }
body.wide-table td, body.wide-table th { white-space: normal; word-break: break-word; overflow-wrap: anywhere; }
body.wide-table td:first-child, body.wide-table th:first-child, body.wide-table td:last-child, body.wide-table th:last-child { white-space: normal; }
"""


def build_html(md_path, doc_title, doc_subtitle, wide=False):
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
        <div class="stars">✦ ✦ ✦ ✦ ✦</div>
        <span class="kicker">Software Project Development Training · Final Deliverable</span>
        <h1>{doc_title}</h1>
        <p class="subtitle">{doc_subtitle}</p>
        <div class="meta">
          <div><b>Course</b>Software Project Development Training (32 hours · 16 sessions)</div>
          <div><b>Topic</b>T-08 Online Quiz &amp; Self-Assessment — extended to a Chaoxing-style platform</div>
          <div class="wide"><b>Team</b>{TEAM_LINE}</div>
          <div><b>GitHub repository</b>{REPO}</div>
          <div><b>Profile / Version</b>github.com/NaidKhan · v1.3 · December 23, 2026</div>
        </div>
      </div>
      <div class="foot"><span>React 18 · Ant Design · Flask REST API · SQLAlchemy · SQLite 3NF · JWT + bcrypt</span><span>English</span></div>
    </div>
    """
    body_cls = ' class="wide-table"' if wide else (' class="wrap-first"' if md_path.name in WRAP_FIRST_DOCS else "")
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>{doc_title}</title><style>{CSS}</style></head>
    <body{body_cls}>{cover}{toc_html}{body_html}</body></html>"""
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
            html = build_html(md_path, title, subtitle, wide=md_name in WIDE_DOCS)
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
                footer_template='<div style="font-family:Segoe UI,Arial,sans-serif;font-size:7px;color:#98a2b3;width:100%;padding:0 14mm;display:flex;justify-content:space-between;"><span>StarClass v1.3 · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan · Software Project Development Training</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>',
                margin={"top": "14mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
            )
            page.close()
            tmp_html.unlink(missing_ok=True)
            pdf_path = OUT / pdf_name
            print(f"PDF built: {pdf_name} ({pdf_path.stat().st_size // 1024} KB)")
        browser.close()


if __name__ == "__main__":
    main()

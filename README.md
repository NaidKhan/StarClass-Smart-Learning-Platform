# StarClass — Smart Learning Platform

> A Chaoxing-inspired, full-stack learning platform for **courses, question banks, teacher-controlled timed exams and live virtual classrooms with synchronised mic / camera / hand state** — plus a **role-aware global search**, with dedicated, secure workspaces for **students, teachers and administrators**.

**Software Project Development Training · Topic T-08 (Online Quiz & Self-Assessment) extended into a complete learning platform**

![Landing page](docs/screenshots/01_landing_hero.png)


### Team — Software Project Development Training

| Role | Name | Student ID | Main contribution | GitHub |
|---|---|---|---|---|
| **Team Leader** | **Khattak Naid Khan** | **202353080141** | Architecture, backend core auth/security/exam/admin, release engineering, GitHub repo/CI and integration | [github.com/NaidKhan](https://github.com/NaidKhan) |
| Team Member | **Mubashir Ali** | **202353080133** | 17-table 3NF database & DDL, backend services, seed data, 56 PPT material metadata, 72-test pytest suite | — |
| Team Member | **Musab Khan** | **202353080123** | React/Ant Design frontend, 24 pages, dashboards, exam/live/search UI, PPT downloads, phone/LAN access, screenshots | — |
| Team Member | **Shah Daud** | **202353080169** | SRS/Design/Test/Viva/Project reports, diagrams, 21 E2E flows, presentation decks, speaking script & classmate Q&A | — |

**GitHub repository:** [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) · **Profile:** [github.com/NaidKhan](https://github.com/NaidKhan) · **Default branch:** `main` · **Tags:** `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`

---

## Table of contents
1. [Why StarClass](#1-why-starclass)
2. [Feature highlights](#2-feature-highlights)
3. [Screenshots](#3-screenshots)
4. [Tech stack](#4-tech-stack)
5. [Project structure](#5-project-structure)
6. [Quick start](#6-quick-start)
7. [Demo accounts](#7-demo-accounts)
8. [Configuration](#8-configuration)
9. [Database & seed data](#9-database--seed-data)
10. [API documentation](#10-api-documentation)
11. [Testing](#11-testing)
12. [Deliverables & documentation index](#12-deliverables--documentation-index)
13. [Demo script & viva prep](#13-demo-script--viva-prep)
14. [Known limitations & future work](#14-known-limitations--future-work)
15. [Before you submit (important)](#15-before-you-submit-important)
16. [Academic integrity & citations](#16-academic-integrity--citations)

---

## 1. Why StarClass

University courses combine four activities that are usually scattered across different tools: course materials, self-assessment, formal examinations and live classes. StarClass brings them together in one role-based web platform modelled on **Chaoxing (超星学习通)**, with an English-language interface designed for an international campus:

- **Students** discover and enroll in courses, study chapters, join discussions, take timed exams with server autosave, review results once released and join live classes with chat, Q&A and real microphone/camera/hand-raise toggles (synchronised with the host).
- **Teachers** (6 accounts incl. new teacher Alex Morgan) create courses and chapters with downloadable PPT materials, build a reusable question bank, assemble and schedule exams, watch live attempt progress, extend deadlines, force-submit from autosaved answers, manually grade short answers with feedback, release or withhold results, and host live sessions with participant moderation and Mute all.
- **Administrators** manage all accounts, oversee every course/exam/live session/question, moderate live rooms, release results, search across all content and the user directory, export performance reports and review a complete audit trail.

The project follows the complete software engineering lifecycle required by the course: requirements (D-1), design (D-2), development (D-5), testing (D-3) and presentation (D-4).

---

## 2. Feature highlights

### Core modules (full CRUD)
| Module | Capabilities |
|---|---|
| **Courses & learning content** | **12 published courses + 1 draft across 7 subjects** (85 questions, 56 chapters), including five complete new courses (**SWE301 Software Engineering, DL310 Deep Learning, CS101 Introduction to Computer Science, DB230 Database Systems, CYB220 Cybersecurity Fundamentals**) each with 5 chapters/materials, a downloadable **5-slide PPTX deck per chapter**, announcements, discussions, 7 questions, a Midterm and a Final; catalog search/category filter/pagination; enrollment & leave; chapters with notes + optional resource link + PPT download; announcements; discussions + replies; role-aware course tabs; admin teacher assignment |
| **Question bank** | 85 seeded questions; single choice, multiple choice, true/false, short answer; 2–6 dynamic options; difficulty; explanation; answer key; search + filters (course/type/difficulty); usage protection (used questions cannot be deleted or change type) |
| **Examinations (teacher-controlled)** | Draft → published → closed lifecycle; builder (add/reorder/remove questions, set points); schedule window + duration + pass score; shuffle; hide/reveal answers; one attempt per student; timed delivery with server-adjusted countdown, **local + server autosave (debounced upsert into `attempt_answers`)**, flagging, navigator, tab-switch tracking and auto-submit; **teacher live monitor** (6 s auto-refresh, in-progress attempts listed first with `answered/total`, last activity & deadline), **+5 min extend**, **force-submit from autosaved answers**, attempt-state polling (6 s) so students react to extensions/force-submit; automatic objective grading; atomic manual short-answer grading with feedback; **release / withhold results** per exam (new exams default withheld; students see a locked submission-status page until release); detailed result review and analytics |
| **Course materials (PPTX)** | Every one of the **56 chapters** across 13 courses has a generated 5-slide 16:9 PowerPoint deck in `frontend/public/course_materials/`; chapter cards show a green **Download PPTX** button served by the web tier at `/course_materials/<file>.pptx`, usable on laptop and phone. Notes and curated links remain alongside. |
| **Live sessions** | Schedule with unique `SC-XXXXXX` meeting code; waiting room countdown; host start/end controls; dark live stage with presenter card; near real-time chat/Q&A polling (2.2 s messages, 3 s session state); host-only official answers; **real microphone / camera / hand-raise toggles persisted in `live_participant_states`**, live self-state chips, People-tab badges (Muted, Camera off, Hand raised) and **host moderation** (mute/unmute, enable/disable camera, **Mute all** students); read-only history after the session ends; screen sharing remains clearly labelled **simulated** |
| **Global role-aware search** | Header search on every authenticated page (`GET /api/search?q=…`, min 2 chars, 260 ms debounce) returning grouped clickable results — courses, exams, live sessions, question bank (staff only) and users (admin only) — strictly scoped to the caller's role, ownership and enrolment; draft courses never leak to students |
| **Administration** | User management (create any role, edit, block/unblock, reset password, delete); self-protection & last-admin protection; teacher-with-courses delete guard; reports with charts, top students, CSV export; paginated audit log |
| **Auth & profile** | Registration (student or teacher), login/logout, JWT (HS256, 24 h), bcrypt hashing, profile editing, avatar colour picker, password change, blocked-account enforcement |

### Role-specific dashboards
- **Student:** enrolled courses with exam progress, open & upcoming exams, live/upcoming sessions, recent results, announcements, summary stats.
- **Teacher:** course/student/question/exam counts, pending grading, enrollments chart, course performance table, grading queue, recent submissions, live sessions.
- **Admin:** users by role donut, enrollments-by-course chart, average-score-by-course chart, pending grading, newest accounts, recent audit activity.

### Extra / bonus features
- **Role-aware global search** across courses, exams, live sessions, the question bank and the user directory (scoped by role, debounced, grouped dropdown with click-through navigation).
- **Five new complete courses** with materials, **56 downloadable chapter PPT decks**, question banks, Midterm and Final exams, announcements and discussions — plus teachers **Rachel Green** and **Alex Morgan** (Alex teaches CS305 + DB230).
- **Laptop + phone access on the same Wi-Fi** — Flask and Vite bind `0.0.0.0`; the SPA derives the API host from the page URL; open `http://<laptop-IP>:5173` on any phone/laptop.
- **Teacher-controlled assessment** with genuine server autosave, live attempt monitoring, deadline extension, force-submit and per-exam result release/withhold with a locked student view.
- **Functional live-classroom controls** — microphone, camera and raise-hand persist per participant and sync to every browser within 3 seconds; hosts moderate individuals or mute the whole class. (Screen sharing is the only simulated control.)
- **Responsive UI** down to mobile widths (390 px screenshots included) and polished at 1280/1440 px.
- **Near real-time classroom** using cursor-based polling with duplicate-safe merging (verified across two browsers).
- **Analytics/charts** with Recharts on teacher, admin and reports pages.
- **CSV export** of the 13-course performance table from the Reports page.
- **Self-hosted Swagger UI** at `/api/docs/` (no CDN) + raw OpenAPI 3.0.3 contract (57 paths, 79 operations) + Postman collection (88 requests, 7 folders).
- **Seed script** with **47 accounts** (40 students, **6 teachers**, 1 admin), 13 courses (12 published + 1 draft), 85 questions, 29 exams, 14 live sessions, 56 chapters with PPT decks, 49 seeded attempts and 219 enrollments (dates relative to seeding time).

---

## 3. Screenshots

All **62 screenshots** were captured from the running application on a fresh seed (`docs/screenshots/`). A selection:

| | |
|---|---|
| Landing page (live stats from API) | Login with one-click demo accounts |
| ![Landing](docs/screenshots/01_landing_hero.png) | ![Login](docs/screenshots/02_login.png) |
| Student dashboard (7 enrolled courses) | Course catalog (12 published courses incl. five new) |
| ![Student dashboard](docs/screenshots/04_student_dashboard.png) | ![Catalog](docs/screenshots/05_course_catalog.png) |
| Chapter PPT materials — download per chapter | New teacher Alex Morgan dashboard (CS305 + DB230) |
| ![Course materials](docs/screenshots/51_course_materials_ppts.png) | ![New teacher](docs/screenshots/52_new_teacher_dashboard.png) |
| Fresh registered student — clean empty dashboard | Timed exam delivery (countdown, flag, navigator) |
| ![Fresh student](docs/screenshots/53_fresh_student_empty.png) | ![Exam](docs/screenshots/12_exam_taking.png) |
| Withheld result — locked until teacher release | Live classroom — mic / camera / hand controls |
| ![Withheld result](docs/screenshots/50_result_withheld.png) | ![Live controls](docs/screenshots/15d_live_room_controls.png) |
| Host People tab — badges, moderation & Mute all | Teacher attempts monitor — in-progress first, +5 min, Force submit |
| ![Host moderation](docs/screenshots/31b_live_room_host_people.png) | ![Attempts monitor](docs/screenshots/28b_exam_attempts_monitor.png) |
| Global search — student (role-scoped groups) | Global search — admin (adds user directory) |
| ![Search student](docs/screenshots/48_global_search_student.png) | ![Search admin](docs/screenshots/49b_global_search_admin.png) |
| Admin dashboard (47 users, 6 teachers, 13 courses) | Reports, top students & CSV export |
| ![Admin dashboard](docs/screenshots/40_admin_dashboard.png) | ![Reports](docs/screenshots/43_admin_reports.png) |
| Swagger UI — 79 operations | Mobile landing |
| ![Swagger](docs/screenshots/45_swagger_docs.png) | ![Mobile](docs/screenshots/46_mobile_landing.png) |

**New in release 1.2:** `06c_course_detail_chapters_ppt.png`, `51_course_materials_ppts.png`, `52_new_teacher_dashboard.png`, `53_fresh_student_empty.png`, `53b_fresh_student_empty_full.png` (course PPT materials, new teacher Alex Morgan and the clean fresh-student onboarding state).

Full gallery index (all files in `docs/screenshots/`):

| Area | Files |
|---|---|
| Public & auth | `01_landing_hero.png`, `01b_landing_full.png`, `02_login.png`, `03_register.png` |
| Student | `04_student_dashboard.png`, `04b_student_dashboard_full.png`, `05_course_catalog.png`, `06_course_detail.png`, `06b_course_detail_exams.png`, `06c_course_detail_chapters_ppt.png`, `07_my_courses.png`, `08_exam_center.png`, `09_my_results.png`, `10_result_graded.png`, `10b_result_graded_full.png`, `11_result_pending.png`, `12_exam_taking.png`, `13_exam_submit_modal.png`, `14_live_sessions.png`, `15_live_room_student.png`, `15b_live_room_qa.png`, `15c_live_room_people.png`, `15d_live_room_controls.png`, `16_notifications_student.png`, `17_profile.png`, `18_forbidden_403.png`, `19_not_found_404.png`, `48_global_search_student.png`, `50_result_withheld.png`, `51_course_materials_ppts.png`, `53_fresh_student_empty.png`, `53b_fresh_student_empty_full.png` |
| Teacher | `20_teacher_dashboard.png`, `20b_teacher_dashboard_full.png`, `21_teacher_courses.png`, `22_course_modal.png`, `23_manage_course.png`, `23b_manage_course_announcements.png`, `24_question_bank.png`, `25_question_drawer.png`, `26_teacher_exams.png`, `27_exam_builder.png`, `28_exam_attempts.png`, `28b_exam_attempts_monitor.png`, `29_grade_drawer.png`, `30_manage_live.png`, `31_live_room_host.png`, `31b_live_room_host_people.png`, `32_live_room_waiting_host.png`, `49_global_search_teacher.png`, `52_new_teacher_dashboard.png` |
| Admin | `40_admin_dashboard.png`, `40b_admin_dashboard_full.png`, `41_admin_users.png`, `42_admin_user_modal.png`, `43_admin_reports.png`, `43b_admin_reports_full.png`, `44_admin_courses.png`, `49b_global_search_admin.png` |
| Docs & mobile | `45_swagger_docs.png`, `46_mobile_landing.png`, `47_mobile_dashboard.png` |

---

## 4. Tech stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18.3, Vite 5.4, React Router 6.28, Ant Design 5.22 + icons, Axios 1.7, Recharts 2.15, dayjs 1.11 (self-contained bundle, no CDN) |
| **Backend** | Python 3.11, Flask 3.1.3, Flask-CORS 6.0.5, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.1, bcrypt 5.1, PyJWT 2.15, Flasgger 0.9.7.1 (self-hosted Swagger UI), python-dotenv |
| **Database** | SQLite (default; foreign keys enforced with `PRAGMA foreign_keys=ON`) + MySQL 8 / InnoDB reference DDL — **17 tables** (incl. `live_participant_states`; `exams.results_released`) |
| **Testing** | pytest 9.0 (**72 tests**: 16 unit + 56 API/integration), Playwright 1.65 with system Chrome (**21 E2E flows**), Swagger/Postman |
| **Tools** | Git, npm, pip, OpenAPI 3.0.3, Postman collection, PowerShell/Batch scripts |

---

## 5. Project structure

```
starclass/
├── README.md                       # D-5: setup, features, evidence guide
├── backend/
│   ├── requirements.txt
│   ├── run.py                      # API entry point (default port 5050)
│   ├── pytest.ini
│   ├── .env.example
│   ├── instance/starclass.db       # generated SQLite DB (not committed / seeded on first run)
│   ├── starclass/
│   │   ├── __init__.py             # app factory, CORS, FK pragma, blueprints, error handlers
│   │   ├── config.py               # environment-driven config
│   │   ├── models.py               # 17 SQLAlchemy models (3NF; incl. Exam.results_released, LiveParticipantState & Chapter PPT fields)
│   │   ├── security.py             # bcrypt + JWT + login_required(*roles)
│   │   ├── grading.py              # pure answer normalisation & objective grading
│   │   ├── serializers.py          # role-aware JSON serializers
│   │   ├── errors.py / responses.py / utils.py
│   │   ├── docs.py / openapi.yaml  # Swagger UI + OpenAPI 3.0.3 (57 paths, 79 operations)
│   │   ├── seed.py                 # 47 users (6 teachers incl. Alex Morgan), 13 courses, 85 questions, 29 exams, 14 live sessions, 56 chapters with PPT files
│   │   ├── controllers/            # auth, courses, questions, exams, live, admin, public (incl. /api/search & new controls)
│   │   ├── services/               # auth, course, question, exam (autosave/monitor/release), live (state+moderation), search, dashboard, admin, public
│   │   └── repositories/           # SQLAlchemy data access + pagination
│   └── tests/                      # 10 pytest files, 72 tests (16 unit + 56 API/integration)
├── frontend/
│   ├── package.json / package-lock.json / vite.config.js (binds 0.0.0.0) / index.html
│   ├── .env.example
│   ├── public/favicon.svg
│   ├── public/course_materials/   # 56 generated chapter PPTX decks served at /course_materials/
│   └── src/
│       ├── main.jsx / App.jsx
│       ├── api/client.js           # Axios instance + JWT & 401 interceptors
│       ├── context/AuthContext.jsx
│       ├── components/             # AppLayout, GlobalSearch, AuthShell, QuestionAnswerInput, etc.
│       ├── pages/                  # 24 page modules (landing, auth, dashboards, courses, exams, live, admin…)
│       ├── utils/                  # format helpers, AntD feedback bridge
│       └── styles/                 # base, landing, shell, academics, exam, live CSS
├── database/
│   ├── schema.sql                  # SQLite DDL for all 17 tables + indexes (exams.results_released, live_participant_states)
│   └── schema_mysql.sql            # MySQL 8 / InnoDB reference DDL (17 tables)
├── docs/
│   ├── D-1_SRS.md                  # Software Requirements Specification
│   ├── D-2_System_Design.md        # Architecture, ER, data dictionary, API table, wireframes
│   ├── D-3_Test_Report.md          # Test plan, 32 functional cases, 72 pytest + 21 E2E results, 12-bug log
│   ├── D-4_Presentation.md         # Slide outline + 10-minute live demo script
│   ├── D-4_Presentation.pptx       # 19 slides (16:9) with speaker notes
│   ├── 10min_Representation.pptx   # Bright 14-slide 10-minute class deck (v1.3)
│   ├── Project_Phase_Report.pptx   # Bright 16-slide Phase 1 → Phase 5 report (v1.3)
│   ├── 10min_Speaking_Script_and_QA.md # Speaker script + team split + 8 classmate Q&As
│   ├── Project_Report.md           # Expanded final report (team, phases, GitHub, evidence)
│   ├── Final_Project_Report_No_Code.md # Print-ready final report (clean, no code; 45 pages PDF)
│   ├── Final_Project_Report_With_Code_Appendix.md # Same report + Appendix B core source code (103 pages PDF)
│   ├── GitHub_Repository_Guide.md  # GitHub repo link, push commands & teacher checklist
│   ├── VIVA_QA.md                  # 46 defense questions & answers (incl. GitHub)
│   ├── pdf/                        # PDFs: D-1, D-2, D-3, Viva, 10-min guide/slides, phase report, Project Reports, GitHub guide
│   ├── diagrams/                   # architecture, use-case, 17-table ER, user-flow, wireframes (SVG + PNG)
│   ├── screenshots/                # 62 PNG screenshots from the running app
│   ├── api/                        # Postman collection + environment
│   └── test-evidence/              # pytest_results.txt, e2e_results.json/.txt, CSV export, git_contribution_summary.txt
├── scripts/
│   ├── start_all.bat / start_backend.bat / start_frontend.bat / push_to_github.bat
│   ├── reset_demo_data.bat / verify.bat
│   ├── generate_openapi.py / insert_api_table.py / generate_diagrams.py
│   ├── generate_postman.py / generate_pptx.py / generate_course_materials.py
│   ├── generate_extra_ppts.py / build_docs_pdf.py / build_final_reports.py / export_git_evidence.py
│   ├── capture_screenshots.py / e2e_evidence.py
├── .github/workflows/ci.yml       # CI: pytest + Vite build + deliverables/56-PPT check
└── .gitignore
```

---

## 6. Quick start

### Prerequisites
- **Python 3.11+** with pip
- **Node.js 18+** (tested on Node 20.18.1) and npm
- **Google Chrome** or **Microsoft Edge** (for optional Playwright E2E evidence; the app itself works in any modern browser)
- Windows 10/11 (scripts are `.bat`); manual commands work on macOS/Linux too.

### One-command start (Windows)
Double-click **`scripts\start_all.bat`** (or run it from a terminal). It:
1. seeds the database on first run (`scripts\reset_demo_data.bat` if `backend\instance\starclass.db` is missing),
2. starts the Flask API on **http://127.0.0.1:5050**,
3. installs frontend dependencies if `node_modules` is missing and starts the React dev server on **http://127.0.0.1:5173** (bound to **0.0.0.0** so phones/other laptops on the same Wi-Fi can connect),
4. opens the browser.

### Open on a phone or another laptop (same Wi-Fi)
1. Keep the backend (5050) and frontend (5173) running on the laptop.
2. Run `ipconfig` in Command Prompt and note **Wireless LAN adapter Wi-Fi → IPv4 Address** (demo laptop: `10.0.158.187`).
3. On the phone/laptop browser open **`http://<YOUR-IP>:5173`** — e.g. **http://10.0.158.187:5173**.
4. Both servers bind `0.0.0.0`, CORS allows private LAN origins, and `client.js` derives the API URL from the page host (`http://<YOUR-IP>:5050/api`) — no rebuild is needed when the IP changes.
5. If the page is blocked, allow Python and Node through Windows Firewall, or run as Administrator: `netsh advfirewall firewall add rule name="StarClass Demo" dir=in action=allow protocol=TCP localport=5050,5173`. The UI is responsive down to 390 px.

**Before your defense**, run `scripts\reset_demo_data.bat` (or `scripts\start_all.bat --fresh`) to refresh exam/live dates relative to the current time.

> On the original development machine a portable Node 20 runtime is kept in `tools/node` (ignored by Git and excluded from the submission zip) so the batch scripts work even when Node is not on `PATH`. On a new machine, install Node 18+ and the scripts will use it automatically.

### Manual start (any OS)
```bash
# 1. Backend
cd backend
python -m pip install -r requirements.txt
python -m starclass.seed --reset        # optional: fresh demo data
python run.py                           # http://127.0.0.1:5050

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev                             # http://127.0.0.1:5173
# production-style preview:
npm run build && npm run preview        # also serves http://127.0.0.1:5173
```
If your frontend runs on a different port or host, copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_BASE_URL`, and add the origin to `CORS_ORIGINS` for the backend (see `backend/.env.example`).

### What runs where

| Service | URL |
|---|---|
| Web application (this laptop) | http://127.0.0.1:5173 |
| Web application (phone / classmates, same Wi-Fi) | `http://<YOUR-LAPTOP-IP>:5173` (e.g. http://10.0.158.187:5173) |
| REST API from other devices | `http://<YOUR-LAPTOP-IP>:5050/api` (auto-derived by the SPA) |
| REST API | http://127.0.0.1:5050/api |
| Swagger UI (OpenAPI 3.0.3) | http://127.0.0.1:5050/api/docs/ |
| Raw OpenAPI YAML / JSON | http://127.0.0.1:5050/api/openapi.yaml · `/api/openapi.json` |
| Health check | http://127.0.0.1:5050/api/health |

---

## 7. Demo accounts

All accounts are created by the seed script. The login page has **one-click demo buttons** that pre-fill these credentials (Student, Teacher, **New Teacher · Alex**, Administrator).

| Role | Email | Password | Notes |
|---|---|---|---|
| **Administrator** | `admin@starclass.edu` | `Admin@12345` | Amelia Carter — full admin console, 47 accounts / 13 courses / reports / audit |
| **New Teacher (1.2)** | `alex.morgan@starclass.edu` | `Teacher@123` | **Alex Morgan** — **CS305 Full-Stack Web Development** + **DB230 Database Systems**; 21 students, 14 questions, 5 exams, 2 live sessions (upcoming clinic), chapter PPT decks |
| **Teacher** | `teacher@starclass.edu` | `Teacher@123` | Daniel Chen — CS201 Data Structures, **SWE301 Software Engineering**, CS499 (draft) |
| Teacher (other) | `mei.lin@starclass.edu` | `Teacher@123` | Mei Lin — DS210, AI220, **DL310 Deep Learning** |
| Teacher (other) | `james.wilson@starclass.edu` | `Teacher@123` | James Wilson — MA110 |
| Teacher (other) | `sophia.bennett@starclass.edu` | `Teacher@123` | Sophia Bennett — LANG101, BUS150 |
| Teacher (other) | `rachel.green@starclass.edu` | `Teacher@123` | Rachel Green — **CS101 Introduction to Computer Science**, **CYB220 Cybersecurity Fundamentals** |
| **Student (active)** | `student@starclass.edu` | `Student@123` | Elena Petrova (`SC2026001`) — enrolled in **7 courses** (CS201, DS210, MA110, LANG101, SWE301, DL310, CS101); graded/pending results, open exams, live sessions |
| Student (other) | `liam.zhang@student.starclass.edu` | `Student@123` | Liam Zhang (`SC2026002`) — active across CS201, CS305, DS210, SWE301, DB230 etc. |
| Student (other) | `aisha.khan@student.starclass.edu` | `Student@123` | Aisha Khan (`SC2026003`) — CS305, DS210, DB230, SWE301 etc. |
| Student (other) | `arjun.patel@student.starclass.edu` | `Student@123` | Arjun Patel (`SC2026006`) — CS305, SWE301, DB230 etc. |
| Student (other) | `sofia.garcia@student.starclass.edu` | `Student@123` | Sofia Garcia (`SC2026005`) — has a seeded **graded attempt on the withheld CS201 Midterm** (locked result demo) |
| Student (other) | `grace.kim@student.starclass.edu` | `Student@123` | Grace Kim (`SC2026013`) — CS305, SWE301, DB230 etc. |
| … | 40 students total (`SC2026001`–`SC2026040`) | `Student@123` | Demo roster for dashboards and rosters |
| **Fresh student** | Register at `/register` | choose ≥ 8 chars | New account starts with an **empty dashboard** (0 courses, 0 exams, 0 live sessions) — clean onboarding; use any email such as `fresh@student.starclass.edu` |

> For the hidden-answer-key scenario, `omar.hassan@student.starclass.edu / Student@123` is enrolled in BUS150 with no attempt yet, and `sophia.bennett@starclass.edu / Teacher@123` teaches it. No seeded in-progress attempt is required: start CS201 Midterm as any student without a seeded attempt (e.g. `chloe.martin@student.starclass.edu`) to see live monitoring, or start it in the UI as Elena. For a fresh empty student view simply register; for ongoing activity use Elena or another seeded student.

**Seed data at a glance:** **47 users (40 students, 6 teachers, 1 admin)**, 13 courses (12 published + 1 draft CS499; five new complete courses; Daniel owns 3, Alex 2, Mei 3, James 1, Sophia 2, Rachel 2), 85 questions (Daniel 17, Alex 14, Mei 21, Rachel 14, Sophia 12, James 7), 29 exams (28 published/closed + 1 draft SWE301 project defence; every published course has a Midterm and a Final), 49 seeded attempts (graded/pending; CS201 Midterm results withheld so students see locked status), 14 live sessions (3 live now, 10 scheduled, 1 ended), **56 chapters each with a generated 5-slide PPTX deck**, 219 enrollments, 23 announcements, 18 discussions with replies, audit logs.

---

## 8. Configuration

| Variable | Where | Default | Purpose |
|---|---|---|---|
| `SECRET_KEY` | backend env | dev value | Flask signing key |
| `JWT_SECRET_KEY` | backend env | dev value | JWT HS256 signing secret (use ≥ 32 random chars in production) |
| `JWT_EXPIRES_HOURS` | backend env | `24` | Token lifetime |
| `DATABASE_URL` | backend env | `sqlite:///instance/starclass.db` | SQLAlchemy database URL (MySQL DSN example in `.env.example`) |
| `CORS_ORIGINS` | backend env | localhost/127.0.0.1 + private LAN regex on 5173/4173 | Allowed frontend origins (comma-separated; LAN devices on same Wi-Fi allowed by default) |
| `HOST` | backend env | `0.0.0.0` | API listen address; `127.0.0.1` restricts to this laptop |
| `BCRYPT_ROUNDS` | backend env | `10` | bcrypt cost factor (tests use 4) |
| `PORT` | backend env | `5050` | Flask API port |
| `VITE_API_BASE_URL` | `frontend/.env` | *(unset)* | Optional override; when unset Axios derives `http://<current-page-hostname>:5050/api` so laptop and phone share one build |

Copy `backend/.env.example` → `backend/.env` and `frontend/.env.example` → `frontend/.env` to override. **Never commit `.env`** or real secrets.

---

## 9. Database & seed data

- **Schema:** **17 tables** in 3NF; see `database/schema.sql` (SQLite) and `database/schema_mysql.sql` (MySQL 8 / InnoDB). Release 1.1 added `live_participant_states` (per-session mic/camera/hand flags) and `exams.results_released`; release 1.2 adds `chapters.material_file` / `material_title` for downloadable lecture decks. Detailed data dictionary in `docs/D-2_System_Design.md`.
- **Course PPT materials:** every one of the 56 chapters has a 5-slide 16:9 PPTX in `frontend/public/course_materials/` (served at `/course_materials/<file>.pptx` and copied into `frontend/dist` on build). Regenerate with `python scripts/generate_course_materials.py` after seeding.
- **Foreign keys:** enabled per SQLite connection via SQLAlchemy `connect` event listener (`PRAGMA foreign_keys=ON`). `ON DELETE` actions: CASCADE for owned content, RESTRICT for teacher-owned content, SET NULL for audit/grader references.
- **Seed / reset:**
  ```bash
  cd backend
  python -m starclass.seed            # seed only if the database is empty
  python -m starclass.seed --reset    # drop all tables, recreate and reseed fresh demo dates
  ```
  `run.py` automatically seeds when the database is empty. Resetting refreshes all exam/live dates relative to "now" so the live demo is always active.
- **Useful SQLite commands:**
  ```bash
  sqlite3 backend/instance/starclass.db ".tables"
  sqlite3 backend/instance/starclass.db "PRAGMA foreign_key_check;"
  ```
- **MySQL option:** create the schema with `mysql -u root -p < database/schema_mysql.sql`, install `PyMySQL` (already in `requirements.txt`? install with `pip install PyMySQL`), and set `DATABASE_URL=mysql+pymysql://user:pass@127.0.0.1:3306/starclass?charset=utf8mb4`. The application data layer is ORM-based and uses standard SQL; the seed script can populate MySQL if desired.

---

## 10. API documentation

- **Interactive Swagger UI:** `http://127.0.0.1:5050/api/docs/` — self-hosted Flasgger assets, **57 paths / 79 operations** (OpenAPI v1.2.0), grouped by Public, Auth, Courses (incl. chapter PPT material fields), Questions, Exams (incl. autosave, attempt-state, release-results, extend, force-submit), Live Sessions (incl. me/state, participant moderation, mute-all), Admin and Dashboard.
- **OpenAPI contract:** `backend/starclass/openapi.yaml` (OpenAPI 3.0.3), also served at `/api/openapi.yaml` and `/api/openapi.json`.
- **Postman collection:** `docs/api/StarClass.postman_collection.json` (7 folders, **88 requests** with test assertions) + `StarClass.postman_environment.json`. Run the five "Login" requests first; they save tokens into collection variables automatically. The flow covers student autosave/submit/locked result, teacher extend/release, a second student force-submit, live state sync + Mute all, global search for each role, and admin CRUD.
- **Conventions:**
  - Base URL: `http://127.0.0.1:5050/api`
  - Protected requests: `Authorization: Bearer <JWT>`
  - Success envelope: `{ "code": 0, "message": "...", "data": ... }`
  - Error envelope: `{ "code": 40001, "message": "...", "data": null }`
  - Status codes: 200, 201, 400, 401 (40102 = expired token), 403 (40302 = blocked account), 404, 405, 409, 500
  - Pagination: `?page=1&per_page=12` (max 100) → `{items, total, page, per_page, pages}`
- **Manual verification with curl:**
  ```bash
  curl http://127.0.0.1:5050/api/health
  curl -X POST http://127.0.0.1:5050/api/auth/login -H "Content-Type: application/json" ^
       -d "{\"email\":\"student@starclass.edu\",\"password\":\"Student@123\"}"
  curl http://127.0.0.1:5050/api/public/overview
  # after login, try the new global search and role-aware docs:
  curl "http://127.0.0.1:5050/api/search?q=Agile" -H "Authorization: Bearer <student-jwt>"
  ```

---

## 11. Testing

### Run the automated suite
```bash
cd backend
python -m pytest -o addopts="" -v        # 72 tests: 16 unit + 56 API/integration
```
Expected (verified 2026-12-23): **72 passed** in ~76 s. Raw evidence: `docs/test-evidence/pytest_results.txt`.

```bash
# Frontend production build (copies 56 course PPTX files into dist/course_materials)
cd frontend
npm run build

# End-to-end UI evidence (requires backend 5050 + frontend 5173 + fresh seed + Python playwright + Chrome)
cd backend && python -m starclass.seed --reset
python run.py        # terminal 1
cd frontend && npm run preview   # terminal 2
cd .. && python scripts/e2e_evidence.py   # 21 Playwright flows
```
Expected: **21/21 passed**. Evidence: `docs/test-evidence/e2e_results.json` and `.txt`.

| Test suite | Count | Result | Evidence |
|---|---|---|---|
| Unit tests (`test_unit_grading.py`, `test_unit_security.py`) | 16 | 16/16 Pass | `docs/test-evidence/pytest_results.txt` |
| API/integration tests (`test_api_*.py`, 8 files) | 56 | 56/56 Pass | `docs/test-evidence/pytest_results.txt` |
| Playwright E2E UI flows (`scripts/e2e_evidence.py`) | 21 | 21/21 Pass | `docs/test-evidence/e2e_results.json` |
| Functional cases (D-3) | 32 | 32/32 Pass | `docs/D-3_Test_Report.md` |
| Bugs found & fixed | 12 | 12/12 Fixed & Verified | D-3 §5 bug log |
| **Automated checks total (pytest + Playwright)** | **93** | **93/93 Pass** | **D-3 Test Report** |

> Release 1.2 adds 3 pytest tests on top of the 69 from 1.1: all 56 chapter PPTX material files + safe material API validation, new teacher Alex Morgan's ongoing CS305+DB230 activity, and fresh-registered student empty dashboard vs Elena's 7-course activity. E2E-04 also verifies every CS201 chapter exposes a `/course_materials/*.pptx` link.

---

## 12. Deliverables & documentation index

| Deliverable | File(s) | Notes |
|---|---|---|
| **D-1 SRS** | [`docs/D-1_SRS.md`](docs/D-1_SRS.md) · [`docs/pdf/D-1_SRS.pdf`](docs/pdf/D-1_SRS.pdf) | Overview, team roles + day/phase contribution table, permission matrix, 81 functional + 24 non-functional requirements, use cases, data dictionary summary, traceability, glossary and four-member approval table (v1.3) |
| **D-2 Design & Development Report** | [`docs/D-2_System_Design.md`](docs/D-2_System_Design.md) · [`docs/pdf/D-2_System_Design.pdf`](docs/pdf/D-2_System_Design.pdf) | Team roles/day-phase table + GitHub workflow, three-tier architecture, tech stack, 17-table ER diagram, 3NF justification, full data dictionary, API contract (57 paths / 79 ops), security design, frontend architecture, LAN/phone design, wireframes & user flow (v1.3) |
| **D-3 Test Report** | [`docs/D-3_Test_Report.md`](docs/D-3_Test_Report.md) · [`docs/pdf/D-3_Test_Report.pdf`](docs/pdf/D-3_Test_Report.pdf) | Test plan, four-member QA contributions and day/phase table, 32 functional cases, 72 pytest results, 21 E2E results, 12-bug log, regression & freeze checklist (tag `v1.3-test`), Git contribution evidence |
| **D-4 Presentation** | [`docs/D-4_Presentation.pptx`](docs/D-4_Presentation.pptx) · [`docs/D-4_Presentation.md`](docs/D-4_Presentation.md) | Detailed 19-slide (16:9) deck with speaker notes + 10-minute live demo script, four real member contributions, day/phase table, GitHub workflow, contingency notes (v1.3) |
| **10-minute class representation (bright, v1.3)** | [`docs/10min_Representation.pptx`](docs/10min_Representation.pptx) · [`docs/pdf/10min_Representation_Slides.pdf`](docs/pdf/10min_Representation_Slides.pdf) · [`docs/pdf/10min_Speaking_Script_and_QA.pdf`](docs/pdf/10min_Speaking_Script_and_QA.pdf) · [`docs/10min_Speaking_Script_and_QA.md`](docs/10min_Speaking_Script_and_QA.md) | **Bright, high-contrast 14-slide deck** for projector visibility, timed 0:00–10:00 with speaker notes, team names/IDs and GitHub; PDF guide gives exact words, suggested speaking split, demo logins, LAN steps and **8 classmate questions with answers** |
| **Phase-by-phase / day-phase report (bright, v1.3)** | [`docs/Project_Phase_Report.pptx`](docs/Project_Phase_Report.pptx) · [`docs/pdf/Project_Phase_Report.pdf`](docs/pdf/Project_Phase_Report.pdf) | **Bright 16-slide deck**: team roles, Phase 1 requirements → Phase 2 design → Phase 3 implementation sprints → Phase 4 testing → Phase 5 GitHub/deployment, day/phase contribution matrix, demo accounts and lessons learned |
| **NEW v1.3 — Final expanded report** | [`docs/Project_Report.md`](docs/Project_Report.md) · [`docs/pdf/Project_Report.pdf`](docs/pdf/Project_Report.pdf) | Long-form report: team identities, day/phase contributions of all four members, product & architecture, database/API/security, GitHub/CI workflow, test evidence, materials/presentations, demo accounts and roadmap |
| **Final print report — Presentation Edition (no code)** | [`docs/Final_Project_Report_No_Code.md`](docs/Final_Project_Report_No_Code.md) · [`docs/pdf/Final_Project_Report_No_Code.pdf`](docs/pdf/Final_Project_Report_No_Code.pdf) | **45-page print-ready report** in simple, human English: cover with team photos, abstract, professor acknowledgement, team roles & day/phase matrix, requirements, design, implementation, testing, GitHub compliance checklist, screenshots, rubric mapping, references, declaration and demo appendix |
| **Final print report — Complete Edition (with code appendix)** | [`docs/Final_Project_Report_With_Code_Appendix.md`](docs/Final_Project_Report_With_Code_Appendix.md) · [`docs/pdf/Final_Project_Report_With_Code_Appendix.pdf`](docs/pdf/Final_Project_Report_With_Code_Appendix.pdf) | **Same report + Appendix B: 13 core source files** (SQL schema, security, grading, auth/exam/live/search services, exam controller, API client, auth context, App routes, GlobalSearch and TakeExamPage) — 103 pages |
| **NEW v1.3 — GitHub repo & CI** | [`docs/GitHub_Repository_Guide.md`](docs/GitHub_Repository_Guide.md) · [`.github/workflows/ci.yml`](.github/workflows/ci.yml) · [`scripts/push_to_github.bat`](scripts/push_to_github.bat) · [`docs/test-evidence/git_contribution_summary.txt`](docs/test-evidence/git_contribution_summary.txt) | Repository `github.com/NaidKhan/StarClass-Smart-Learning-Platform`, real authors, 53+ history commits + v1.3, tags v1.0–v1.3, GitHub Actions (pytest + Vite build + 56 PPT sanity check), push script and evidence |
| **D-5 Source & README** | this `README.md`, `backend/`, `frontend/`, `database/schema.sql` | Setup, LAN/phone access, accounts, features, API, tests, evidence |
| **Extras** | [`docs/VIVA_QA.md`](docs/VIVA_QA.md) · [`docs/api/`](docs/api) · [`docs/diagrams/`](docs/diagrams) · [`docs/screenshots/`](docs/screenshots) · [`docs/test-evidence/`](docs/test-evidence) · `frontend/public/course_materials/` | **46 viva Q&As** (incl. GitHub), Postman (88 requests), diagrams (SVG+PNG), 62 screenshots, 56 chapter PPT decks, Git contribution log, CSV export |

### Diagrams
| Diagram | SVG | PNG |
|---|---|---|
| Three-tier architecture (incl. search, autosave/monitor/release, live state) | `docs/diagrams/architecture.svg` | `architecture.png` |
| Use case diagram (3 actors, 16 goals, include/extend, release 1.1/1.2 semantics) | `docs/diagrams/use-case.svg` | `use-case.png` |
| ER diagram (17 tables, 3NF, incl. `live_participant_states`) | `docs/diagrams/er-diagram.svg` | `er-diagram.png` |
| User flow across workspaces | `docs/diagrams/user-flow.svg` | `user-flow.png` |
| UI wireframes (6 key screens) | `docs/diagrams/wireframes.svg` | `wireframes.png` |

### Evidence quick links
- `docs/test-evidence/pytest_results.txt` — **72 passed**
- `docs/test-evidence/e2e_results.json` / `.txt` — 21/21 E2E
- `docs/test-evidence/course_report_export.csv` — 14-row CSV download evidence
- `docs/screenshots/45_swagger_docs.png` — Swagger UI with 79 operations
- `docs/screenshots/51_course_materials_ppts.png` — downloadable chapter PPT decks
- `docs/screenshots/52_new_teacher_dashboard.png` — new teacher Alex Morgan's ongoing workspace
- `docs/screenshots/53_fresh_student_empty.png` — fresh registered student empty dashboard
- `docs/screenshots/50_result_withheld.png` — locked result page for students
- `docs/screenshots/28b_exam_attempts_monitor.png` — teacher live monitor controls
- `docs/screenshots/15d_live_room_controls.png`, `31b_live_room_host_people.png` — live state sync & host moderation
- `docs/screenshots/48_global_search_student.png`, `49b_global_search_admin.png` — role-aware search
- `docs/pdf/10min_Speaking_Script_and_QA.pdf` — what to say in class + 8 classmate Q&As
- `docs/test-evidence/git_contribution_summary.txt` — Git authors, commit counts, tags and full log
- `docs/GitHub_Repository_Guide.md` — repository link, push commands and teacher GitHub checklist

---

## 13. Demo script & viva prep

- **10-minute class presentation:** use the **bright 14-slide** [`docs/10min_Representation.pptx`](docs/10min_Representation.pptx) with the exact script + 8 classmate Q&As in [`docs/pdf/10min_Speaking_Script_and_QA.pdf`](docs/pdf/10min_Speaking_Script_and_QA.pdf); for day/phase contributions use the **bright 16-slide** [`docs/Project_Phase_Report.pptx`](docs/Project_Phase_Report.pptx) and the expanded [`docs/Project_Report.md`](docs/Project_Report.md) / PDF. Suggested speakers: Khattak (opening, overview, teacher controls/GitHub, closing), Mubashir (architecture, DB, testing), Musab (student, PPTs, live, search, demo), Shah (problem, documentation, QA/evidence).
- **10-minute live demo timeline:** see [`docs/D-4_Presentation.md`](docs/D-4_Presentation.md) §2 and `D-4_Presentation.pptx` slide 18 + speaker notes. Summary: landing → student (login, dashboard, **global search**, catalog/enroll, course tabs, timed exam with autosave → locked withheld result) → teacher (dashboard, question bank, exam builder, **attempts monitor with +5 min & force-submit**, grade pending attempt, **release results**) → student's released result → live classroom with student + host in two windows (**chat/Q&A + mic/camera/hand sync + host Mute all/unmute**) → admin dashboard/users/**search Rachel**/reports/CSV/audit → Swagger UI (79 ops) → Q&A.
- **Before the defense:** run `scripts\reset_demo_data.bat`, start both servers (or `scripts\start_all.bat`), log in once with each demo account to warm up the browser, and keep the test evidence folder open in a second window. **New teacher Alex Morgan (`alex.morgan@starclass.edu / Teacher@123`)** teaches CS305 + DB230; Rachel Green (`rachel.green@starclass.edu / Teacher@123`) teaches CS101 & CYB220; Daniel owns CS201, SWE301 and CS499 draft.
- **Viva preparation:** [`docs/VIVA_QA.md`](docs/VIVA_QA.md) contains **46 questions** with model answers covering requirements, architecture, database/3NF, security, exams/grading, **teacher controls & release gating**, live classroom & state sync, **global search**, the five new courses, **chapter PPT materials, new teacher Alex Morgan and phone/laptop LAN access**, frontend, testing, demo and contributions. Quiz each other until **all four** members can answer any question.
- **If the live demo breaks:** stay calm, explain what the feature should do, show the relevant code/test evidence, and restart with `scripts\start_all.bat`. The presentation files and all PDFs are local; GitHub push needs internet/auth only when uploading.

---

## 14. Known limitations & future work

| Current limitation | Why | Recommended next step |
|---|---|---|
| Live **audio streams / screen sharing** are simulated; microphone, camera and hand-raise **state** is real and synchronised | No external WebRTC/media server in the course scope; the DB-backed state layer is complete | Integrate WebRTC (e.g., LiveKit/Janus) for media transport and screen capture, reusing the same participant-state and moderation rules |
| Live chat uses polling (2.2 s messages / 3 s state sync) | Simplicity, works with Flask dev server, no broker | Replace polling with Flask-SocketIO/WebSocket channels (state-broadcast can push changes immediately) |
| JWT stored in `localStorage`; logout is stateless | Simple SPA auth for course scope | Short-lived access token + httpOnly refresh cookie + CSRF protection + token denylist |
| SQLite default database | Zero-config live defense | Switch `DATABASE_URL` to MySQL/PostgreSQL for production; our MySQL DDL is included |
| Search uses `LIKE` | Small demo dataset (85 questions / 13 courses) | Full-text indexes (SQLite FTS5 / MySQL FULLTEXT) or external search |
| Screen sharing is simulated | No capture/streaming layer | Add WebRTC screen track + permission prompts, audit start/stop |
| No rate limiting / CAPTCHA | Out of scope | Add Flask-Limiter or reverse-proxy rate limits for login/submit endpoints |
| No cloud deployment (CI workflow is included) | Local classroom / LAN scope keeps the demo self-contained; `.github/workflows/ci.yml` runs pytest, Vite build and a deliverables/56-PPT check on GitHub | After pushing to GitHub, deploy the React build and Flask API to a cloud host with HTTPS |
| Phone/laptop access is local Wi-Fi only (no public tunnel) | Demo stays on the classroom network; no paid tunnel/HTTPS setup | Use a secure tunnel or deploy to a cloud host with HTTPS for remote sharing |

---

## 15. Submission, GitHub & final checklist (v1.3)

All team identities, documents, PDFs, slides, code, tests and evidence are finalized:

1. **Team identities (already applied everywhere)**
   - **Team Leader:** Khattak Naid Khan — **202353080141** — [github.com/NaidKhan](https://github.com/NaidKhan) — `naidcr76@gmail.com`
   - **Team Member:** Mubashir Ali — **202353080133**
   - **Team Member:** Musab Khan — **202353080123**
   - **Team Member:** Shah Daud — **202353080169**
   - These names/IDs appear in README, D-1..D-4, Viva, Project Report, 10-min/phase decks, speaking guide, all PDFs and Git history authors.
2. **GitHub repository**
   - Repository: **https://github.com/NaidKhan/StarClass-Smart-Learning-Platform** (profile `https://github.com/NaidKhan`).
   - Local `origin` is already set; full history rewritten to four real authors: Khattak Naid Khan (Leader, 10), Mubashir Ali (14), Musab Khan (12), Shah Daud (17) before v1.3 + v1.3 commits.
   - Tags: `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`.
   - CI: `.github/workflows/ci.yml` runs pytest (72 tests), Vite build and deliverables/56-PPT sanity check.
   - To upload (needs authenticated GitHub internet access; not available on the offline build machine):
     ```bat
     cd "D:\software project\starclass"
     git remote -v
     git push -u origin main --tags
     ```
     Or run `scripts\push_to_github.bat`; full instructions and troubleshooting are in [`docs/GitHub_Repository_Guide.md`](docs/GitHub_Repository_Guide.md).
3. **Submission ZIP**
   - Final archive: **`202353080141_202353080133_202353080123_202353080169_T-08.zip`** (next to the project folder, i.e. `D:\software project\`).
   - Contents: source (`backend/`, `frontend/src/`, `frontend/package.json`, `frontend/public/course_materials/` 56 PPTX), `database/`, `docs/` (reports, PDFs, 10-min/phase decks, 62 screenshots, OpenAPI/Postman, evidence), `scripts/`, `.github/`, `README.md`, `.git/`.
   - Excluded: `node_modules/`, `tools/`, `frontend/dist/`, `backend/instance/*.db`, `__pycache__/`, `.pytest_cache/`.
4. **Demo data freshness**
   - Before the defense run `scripts\reset_demo_data.bat` (resets seed and regenerates 56 chapter PPT decks). Do **not** include `starclass.db` in the archive; the app seeds fresh data on first start.
5. **Final verification commands**
   - `cd backend && python -m pytest -o addopts="" -v` → **72 passed**
   - `cd frontend && npm run build` → **success (56 PPT files in dist/course_materials)**
   - `python scripts/e2e_evidence.py` → **21/21 passed** (fresh seed; servers + Chrome running)
   - `python scripts/capture_screenshots.py` → **62 screenshots**
   - `python scripts/export_git_evidence.py` → refresh `docs/test-evidence/git_contribution_summary.txt`
   - `python scripts/build_docs_pdf.py` → rebuild all markdown PDFs (D-1/D-2/D-3/Viva/10-min guide/Project Report/GitHub guide); `docs/pdf/10min_Representation_Slides.pdf` and `docs/pdf/Project_Phase_Report.pdf` are exported from the bright PPTX decks
6. **Teacher requirement quick check**
   - Full-stack separation, JWT + bcrypt + RBAC, 17-table 3NF DB with enforced FKs, **79 documented API ops**, more than 3 CRUD modules, 24 responsive pages, **72 pytest + 21 E2E**, **32 functional cases**, English docs D-1..D-5, GitHub repo + **53+ meaningful commits by four members**, release tags, CI, and a working live demo.

---

## 16. Academic integrity & citations

- **Original work:** all application code, diagrams, documentation and tests in this repository were created for this course project. No code was copied from other teams or from Chaoxing's proprietary codebase; Chaoxing was used only as a product/UX benchmark.
- **Open-source libraries used (via pip/npm):** Flask, Flask-CORS, Flask-SQLAlchemy, SQLAlchemy, bcrypt, PyJWT, Flasgger, python-dotenv, pytest, requests, React, React DOM, React Router, Ant Design, @ant-design/icons, Axios, Recharts, dayjs, Vite, @vitejs/plugin-react, Playwright, python-pptx, Pillow, PyYAML, Markdown. All are used under their respective open-source licenses and were not redistributed as source.
- **Course materials:** the requirements, phases, templates and grading criteria follow the *Software Project Development Training* course PDFs (overview, Phase 1–4). All deliverables are written in English.
- **AI assistance:** AI tools were used as allowed by the course (help with drafting code, tests and documentation). All four team members are responsible for understanding the work and must be able to explain the database schema, API logic and frontend flow during the defense.
- **External links** in seeded course chapters (e.g., MDN, React docs, pandas docs, VisuAlgo, Purdue OWL) are references for students only; the app does not depend on them at runtime and they are not required for any feature to work.

---

*StarClass v1.3 — Team Leader Khattak Naid Khan (202353080141) · Mubashir Ali · Musab Khan · Shah Daud · github.com/NaidKhan — built for the Software Project Development Training final defense. Good luck!* 🎓

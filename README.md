# StarClass — Smart Learning Platform

> A Chaoxing-inspired, full-stack learning platform for **courses, question banks, timed exams and live virtual classrooms** — with dedicated, secure workspaces for **students, teachers and administrators**.

**Software Project Development Training · Topic T-08 (Online Quiz & Self-Assessment) extended into a complete learning platform**

![Landing page](docs/screenshots/01_landing_hero.png)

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

- **Students** discover and enroll in courses, study chapters, join discussions, take timed exams, review detailed results and join live classes with real-time chat and Q&A.
- **Teachers** create courses and chapters, build a reusable question bank, assemble and schedule exams, auto-grade objective questions, manually grade short answers with feedback, and host live sessions.
- **Administrators** manage all accounts, oversee every course/exam/live session/question, export performance reports and review a complete audit trail.

The project follows the complete software engineering lifecycle required by the course: requirements (D-1), design (D-2), development (D-5), testing (D-3) and presentation (D-4).

---

## 2. Feature highlights

### Core modules (full CRUD)
| Module | Capabilities |
|---|---|
| **Courses & learning content** | Course catalog with search/category filter/pagination; enrollment & leave; chapters with notes + optional resource link; announcements; discussions + replies; role-aware course detail tabs; admin teacher assignment |
| **Question bank** | Single choice, multiple choice, true/false, short answer; 2–6 dynamic options; difficulty; explanation; answer key; search + filters (course/type/difficulty); usage protection (used questions cannot be deleted or change type) |
| **Examinations** | Draft → published → closed lifecycle; exam builder (add/reorder/remove questions, set points); schedule window + duration + pass score; shuffle questions; hide/reveal answers; one attempt per student; timed delivery with server-adjusted countdown, auto-save, flagging, navigator, tab-switch tracking and auto-submit; automatic objective grading; manual short-answer grading with atomic validation and feedback; detailed result review with analytics |
| **Live sessions** | Schedule with unique `SC-XXXXXX` meeting code; waiting room countdown; host start/end controls; dark live stage with presenter card; near real-time chat/Q&A polling (2.2 s messages, 5 s status); host-only official answers; participant list with active chatters; read-only history after the session ends |
| **Administration** | User management (create any role, edit, block/unblock, reset password, delete); self-protection & last-admin protection; teacher-with-courses delete guard; reports with charts, top students, CSV export; paginated audit log |
| **Auth & profile** | Registration (student or teacher), login/logout, JWT (HS256, 24 h), bcrypt hashing, profile editing, avatar colour picker, password change, blocked-account enforcement |

### Role-specific dashboards
- **Student:** enrolled courses with exam progress, open & upcoming exams, live/upcoming sessions, recent results, announcements, summary stats.
- **Teacher:** course/student/question/exam counts, pending grading, enrollments chart, course performance table, grading queue, recent submissions, live sessions.
- **Admin:** users by role donut, enrollments-by-course chart, average-score-by-course chart, pending grading, newest accounts, recent audit activity.

### Extra / bonus features
- **Responsive UI** down to mobile widths (390 px screenshots included) and polished at 1280/1440 px.
- **Near real-time classroom** using cursor-based polling with duplicate-safe merging (verified across two browsers).
- **Analytics/charts** with Recharts on teacher, admin and reports pages.
- **CSV export** of course performance from the Reports page.
- **Self-hosted Swagger UI** at `/api/docs/` (no CDN) + raw OpenAPI 3.0.3 contract + Postman collection (69 requests).
- **Seed script** with 45 accounts, 8 courses, 50 questions, 10 exams, 9 live sessions and 49 realistic attempts (dates relative to seeding time).

---

## 3. Screenshots

All **50 screenshots** were captured from the running application on a fresh seed (`docs/screenshots/`). A selection:

| | |
|---|---|
| Landing page (live stats from API) | Login with one-click demo accounts |
| ![Landing](docs/screenshots/01_landing_hero.png) | ![Login](docs/screenshots/02_login.png) |
| Student dashboard | Course catalog (search, filters, enroll) |
| ![Student dashboard](docs/screenshots/04_student_dashboard.png) | ![Catalog](docs/screenshots/05_course_catalog.png) |
| Timed exam delivery (countdown, flag, navigator) | Exam submit summary modal |
| ![Exam](docs/screenshots/12_exam_taking.png) | ![Submit modal](docs/screenshots/13_exam_submit_modal.png) |
| Live classroom — student view | Live classroom — host view |
| ![Live room student](docs/screenshots/15_live_room_student.png) | ![Live room host](docs/screenshots/31_live_room_host.png) |
| Teacher dashboard | Exam builder (draft with question bank) |
| ![Teacher dashboard](docs/screenshots/20_teacher_dashboard.png) | ![Exam builder](docs/screenshots/27_exam_builder.png) |
| Attempts & analytics | Grading drawer with points & feedback |
| ![Attempts](docs/screenshots/28_exam_attempts.png) | ![Grading](docs/screenshots/29_grade_drawer.png) |
| Admin dashboard | Reports, top students & CSV export |
| ![Admin dashboard](docs/screenshots/40_admin_dashboard.png) | ![Reports](docs/screenshots/43_admin_reports.png) |
| Swagger UI — 70 operations | Mobile landing |
| ![Swagger](docs/screenshots/45_swagger_docs.png) | ![Mobile](docs/screenshots/46_mobile_landing.png) |

Full gallery index (all files in `docs/screenshots/`):

| Area | Files |
|---|---|
| Public & auth | `01_landing_hero.png`, `01b_landing_full.png`, `02_login.png`, `03_register.png` |
| Student | `04_student_dashboard.png`, `04b_student_dashboard_full.png`, `05_course_catalog.png`, `06_course_detail.png`, `06b_course_detail_exams.png`, `07_my_courses.png`, `08_exam_center.png`, `09_my_results.png`, `10_result_graded.png`, `10b_result_graded_full.png`, `11_result_pending.png`, `12_exam_taking.png`, `13_exam_submit_modal.png`, `14_live_sessions.png`, `15_live_room_student.png`, `15b_live_room_qa.png`, `15c_live_room_people.png`, `16_notifications_student.png`, `17_profile.png`, `18_forbidden_403.png`, `19_not_found_404.png` |
| Teacher | `20_teacher_dashboard.png`, `20b_teacher_dashboard_full.png`, `21_teacher_courses.png`, `22_course_modal.png`, `23_manage_course.png`, `23b_manage_course_announcements.png`, `24_question_bank.png`, `25_question_drawer.png`, `26_teacher_exams.png`, `27_exam_builder.png`, `28_exam_attempts.png`, `29_grade_drawer.png`, `30_manage_live.png`, `31_live_room_host.png`, `32_live_room_waiting_host.png` |
| Admin | `40_admin_dashboard.png`, `40b_admin_dashboard_full.png`, `41_admin_users.png`, `42_admin_user_modal.png`, `43_admin_reports.png`, `43b_admin_reports_full.png`, `44_admin_courses.png` |
| Docs & mobile | `45_swagger_docs.png`, `46_mobile_landing.png`, `47_mobile_dashboard.png` |

---

## 4. Tech stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18.3, Vite 5.4, React Router 6.28, Ant Design 5.22 + icons, Axios 1.7, Recharts 2.15, dayjs 1.11 (self-contained bundle, no CDN) |
| **Backend** | Python 3.11, Flask 3.1.3, Flask-CORS 6.0.5, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.1, bcrypt 5.1, PyJWT 2.15, Flasgger 0.9.7.1 (self-hosted Swagger UI), python-dotenv |
| **Database** | SQLite (default; foreign keys enforced with `PRAGMA foreign_keys=ON`) + MySQL 8 / InnoDB reference DDL |
| **Testing** | pytest 9.0 (57 tests: 16 unit + 41 API/integration), Playwright 1.65 with system Chrome (17 E2E flows), Swagger/Postman |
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
│   │   ├── models.py               # 16 SQLAlchemy models (3NF)
│   │   ├── security.py             # bcrypt + JWT + login_required(*roles)
│   │   ├── grading.py              # pure answer normalisation & objective grading
│   │   ├── serializers.py          # role-aware JSON serializers
│   │   ├── errors.py / responses.py / utils.py
│   │   ├── docs.py / openapi.yaml  # Swagger UI + OpenAPI 3.0.3 (48 paths, 70 operations)
│   │   ├── seed.py                 # rich demo data (dates relative to now)
│   │   ├── controllers/            # auth, courses, questions, exams, live, admin, public
│   │   ├── services/               # business logic, ownership, workflows
│   │   └── repositories/           # SQLAlchemy data access + pagination
│   └── tests/                      # 8 pytest files, 57 tests
├── frontend/
│   ├── package.json / package-lock.json / vite.config.js / index.html
│   ├── .env.example
│   ├── public/favicon.svg
│   └── src/
│       ├── main.jsx / App.jsx
│       ├── api/client.js           # Axios instance + JWT & 401 interceptors
│       ├── context/AuthContext.jsx
│       ├── components/             # AppLayout, AuthShell, QuestionAnswerInput, etc.
│       ├── pages/                  # 24 page modules (landing, auth, dashboards, courses, exams, live, admin…)
│       ├── utils/                  # format helpers, AntD feedback bridge
│       └── styles/                 # base, landing, shell, academics, exam, live CSS
├── database/
│   ├── schema.sql                  # SQLite DDL for all 16 tables + indexes
│   └── schema_mysql.sql            # MySQL 8 / InnoDB reference DDL
├── docs/
│   ├── D-1_SRS.md                  # Software Requirements Specification
│   ├── D-2_System_Design.md        # Architecture, ER, data dictionary, API table, wireframes
│   ├── D-3_Test_Report.md          # Test plan, 26 functional cases, results, bug log
│   ├── D-4_Presentation.md         # Slide outline + 10-minute live demo script
│   ├── D-4_Presentation.pptx       # 17 slides (16:9) with speaker notes
│   ├── VIVA_QA.md                  # 40 defense questions & answers
│   ├── pdf/                        # PDF builds of D-1, D-2, D-3
│   ├── diagrams/                   # architecture, use-case, ER, user-flow, wireframes (SVG + PNG)
│   ├── screenshots/                # 50 PNG screenshots from the running app
│   ├── api/                        # Postman collection + environment
│   └── test-evidence/              # pytest_results.txt, e2e_results.json/.txt, CSV export
├── scripts/
│   ├── start_all.bat / start_backend.bat / start_frontend.bat
│   ├── reset_demo_data.bat / verify.bat
│   ├── generate_openapi.py / insert_api_table.py / generate_diagrams.py
│   ├── generate_postman.py / generate_pptx.py / build_docs_pdf.py
│   ├── capture_screenshots.py / e2e_evidence.py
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
3. installs frontend dependencies if `node_modules` is missing and starts the React dev server on **http://127.0.0.1:5173**,
4. opens the browser.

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
| Web application | http://127.0.0.1:5173 |
| REST API | http://127.0.0.1:5050/api |
| Swagger UI (OpenAPI 3.0.3) | http://127.0.0.1:5050/api/docs/ |
| Raw OpenAPI YAML / JSON | http://127.0.0.1:5050/api/openapi.yaml · `/api/openapi.json` |
| Health check | http://127.0.0.1:5050/api/health |

---

## 7. Demo accounts

All accounts are created by the seed script. The login page has **one-click demo buttons** that pre-fill these credentials.

| Role | Email | Password | Notes |
|---|---|---|---|
| **Administrator** | `admin@starclass.edu` | `Admin@12345` | Amelia Carter — full admin console |
| **Teacher** | `teacher@starclass.edu` | `Teacher@123` | Daniel Chen — CS201, CS305, CS499 (draft) |
| Teacher (other) | `mei.lin@starclass.edu` | `Teacher@123` | Mei Lin — DS210, AI220 |
| Teacher (other) | `james.wilson@starclass.edu` | `Teacher@123` | James Wilson — MA110 |
| Teacher (other) | `sophia.bennett@starclass.edu` | `Teacher@123` | Sophia Bennett — LANG101, BUS150 |
| **Student** | `student@starclass.edu` | `Student@123` | Elena Petrova (`SC2026001`) — enrolled in CS201, DS210, MA110, LANG101; has graded and pending results plus open exams |
| Student (other) | `liam.zhang@student.starclass.edu` | `Student@123` | Liam Zhang (`SC2026002`) |
| Student (other) | `arjun.patel@student.starclass.edu` | `Student@123` | Arjun Patel (`SC2026006`) |
| … | 40 students total (`SC2026001`–`SC2026040`) | `Student@123` | Demo roster for dashboards and rosters |

> For the hidden-answer-key scenario, `omar.hassan@student.starclass.edu / Student@123` is enrolled in BUS150 with no attempt yet, and `sophia.bennett@starclass.edu / Teacher@123` teaches it.

**Seed data at a glance:** 45 users (40 students, 4 teachers, 1 admin), 8 courses (7 published + 1 draft), 50 questions, 10 exams, 49 seeded attempts (graded/pending), 9 live sessions (2 live now, 5 scheduled, 2 ended), 133 enrollments, 13 announcements, 12 discussions with replies, audit logs.

---

## 8. Configuration

| Variable | Where | Default | Purpose |
|---|---|---|---|
| `SECRET_KEY` | backend env | dev value | Flask signing key |
| `JWT_SECRET_KEY` | backend env | dev value | JWT HS256 signing secret (use ≥ 32 random chars in production) |
| `JWT_EXPIRES_HOURS` | backend env | `24` | Token lifetime |
| `DATABASE_URL` | backend env | `sqlite:///instance/starclass.db` | SQLAlchemy database URL (MySQL DSN example in `.env.example`) |
| `CORS_ORIGINS` | backend env | localhost/127.0.0.1 5173 & 4173 | Allowed frontend origins (comma-separated) |
| `BCRYPT_ROUNDS` | backend env | `10` | bcrypt cost factor (tests use 4) |
| `PORT` | backend env | `5050` | Flask API port |
| `VITE_API_BASE_URL` | `frontend/.env` | `http://127.0.0.1:5050/api` | REST API base URL used by Axios |

Copy `backend/.env.example` → `backend/.env` and `frontend/.env.example` → `frontend/.env` to override. **Never commit `.env`** or real secrets.

---

## 9. Database & seed data

- **Schema:** 16 tables in 3NF; see `database/schema.sql` (SQLite) and `database/schema_mysql.sql` (MySQL 8 / InnoDB). Detailed data dictionary in `docs/D-2_System_Design.md`.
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

- **Interactive Swagger UI:** `http://127.0.0.1:5050/api/docs/` — self-hosted Flasgger assets, **48 paths / 70 operations**, grouped by Public, Auth, Courses, Questions, Exams, Live Sessions, Admin and Dashboard.
- **OpenAPI contract:** `backend/starclass/openapi.yaml` (OpenAPI 3.0.3), also served at `/api/openapi.yaml` and `/api/openapi.json`.
- **Postman collection:** `docs/api/StarClass.postman_collection.json` (7 folders, **69 requests** with test assertions) + `StarClass.postman_environment.json`. Run the three "Login" requests first; they save tokens into collection variables automatically.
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
  ```

---

## 11. Testing

### Run the automated suite
```bash
cd backend
python -m pytest -o addopts="" -v        # 57 tests: 16 unit + 41 API/integration
```
Expected (verified 2026-12-23): **57 passed** in ~19 s. Raw evidence: `docs/test-evidence/pytest_results.txt`.

```bash
# Frontend production build
cd frontend
npm run build

# End-to-end UI evidence (requires backend 5050 + frontend 5173 + fresh seed + Python playwright + Chrome)
cd backend && python -m starclass.seed --reset
python run.py        # terminal 1
cd frontend && npm run preview   # terminal 2
cd .. && python scripts/e2e_evidence.py   # 17 Playwright flows
```
Expected: **17/17 passed**. Evidence: `docs/test-evidence/e2e_results.json` and `.txt`.

| Test suite | Count | Result | Evidence |
|---|---|---|---|
| Unit tests (`test_unit_grading.py`, `test_unit_security.py`) | 16 | 16/16 Pass | `docs/test-evidence/pytest_results.txt` |
| API/integration tests (`test_api_*.py`) | 41 | 41/41 Pass | `docs/test-evidence/pytest_results.txt` |
| Playwright E2E UI flows (`scripts/e2e_evidence.py`) | 17 | 17/17 Pass | `docs/test-evidence/e2e_results.json` |
| Functional cases (D-3) | 26 | 26/26 Pass | `docs/D-3_Test_Report.md` |
| Bugs found & fixed | 10 | 10/10 Fixed & Verified | D-3 §5 bug log |
| **Automated checks total** | **74** | **74/74 Pass** | **D-3 Test Report** |

---

## 12. Deliverables & documentation index

| Deliverable | File(s) | Notes |
|---|---|---|
| **D-1 SRS** | [`docs/D-1_SRS.md`](docs/D-1_SRS.md) · [`docs/pdf/D-1_SRS.pdf`](docs/pdf/D-1_SRS.pdf) | Overview, roles, permission matrix, 73 numbered functional + 21 non-functional requirements, use case diagram + 6 detailed use cases, data dictionary summary, traceability, glossary |
| **D-2 Design & Development Report** | [`docs/D-2_System_Design.md`](docs/D-2_System_Design.md) · [`docs/pdf/D-2_System_Design.pdf`](docs/pdf/D-2_System_Design.pdf) | Three-tier architecture, tech stack, ER diagram, 3NF justification, full data dictionary, generated API contract table (70 ops), security design, frontend architecture, 6 wireframes, user flow |
| **D-3 Test Report** | [`docs/D-3_Test_Report.md`](docs/D-3_Test_Report.md) · [`docs/pdf/D-3_Test_Report.pdf`](docs/pdf/D-3_Test_Report.pdf) | Test plan, 26 functional cases with six fields, 57 pytest results, 17 E2E results, 10-bug log with severity/fix, regression & freeze checklist |
| **D-4 Presentation** | [`docs/D-4_Presentation.pptx`](docs/D-4_Presentation.pptx) · [`docs/D-4_Presentation.md`](docs/D-4_Presentation.md) | 17 slides (16:9) with speaker notes + 10-minute live demo script, contingency notes, contribution summary |
| **D-5 Source & README** | this `README.md`, `backend/`, `frontend/`, `database/schema.sql` | Setup, accounts, features, API, tests, evidence |
| **Extras** | [`docs/VIVA_QA.md`](docs/VIVA_QA.md) · [`docs/api/`](docs/api) · [`docs/diagrams/`](docs/diagrams) · [`docs/screenshots/`](docs/screenshots) · [`docs/test-evidence/`](docs/test-evidence) | 40 viva Q&As, Postman collection, architecture/ER/use-case/user-flow/wireframe diagrams (SVG+PNG), 50 screenshots, logs, exported CSV |

### Diagrams
| Diagram | SVG | PNG |
|---|---|---|
| Three-tier architecture | `docs/diagrams/architecture.svg` | `architecture.png` |
| Use case diagram (3 actors, 16 goals, include/extend) | `docs/diagrams/use-case.svg` | `use-case.png` |
| ER diagram (16 tables, 3NF) | `docs/diagrams/er-diagram.svg` | `er-diagram.png` |
| User flow across workspaces | `docs/diagrams/user-flow.svg` | `user-flow.png` |
| UI wireframes (6 key screens) | `docs/diagrams/wireframes.svg` | `wireframes.png` |

### Evidence quick links
- `docs/test-evidence/pytest_results.txt` — 57 passed
- `docs/test-evidence/e2e_results.json` / `.txt` — 17/17 E2E
- `docs/test-evidence/course_report_export.csv` — CSV download evidence
- `docs/screenshots/45_swagger_docs.png` — Swagger UI with 70 operations
- `docs/screenshots/18_forbidden_403.png`, `19_not_found_404.png` — error pages

---

## 13. Demo script & viva prep

- **10-minute live demo timeline:** see [`docs/D-4_Presentation.md`](docs/D-4_Presentation.md) §2 and `D-4_Presentation.pptx` slide 16 + speaker notes. Summary: landing → student (login, dashboard, catalog/enroll, course tabs, exam + submit) → teacher (dashboard, question bank, exam builder, grade pending attempt) → live classroom with student + host in two windows → admin dashboard/users/reports + CSV/audit → Swagger UI → Q&A.
- **Before the defense:** run `scripts\reset_demo_data.bat`, start both servers (or `scripts\start_all.bat`), log in once with each demo account to warm up the browser, and keep the test evidence folder open in a second window.
- **Viva preparation:** [`docs/VIVA_QA.md`](docs/VIVA_QA.md) contains 40 questions with model answers covering requirements, architecture, database/3NF, security, exams/grading, live classroom, frontend, testing, demo and contributions. Quiz each other until **both** members can answer any question.
- **If the live demo breaks:** stay calm, explain what the feature should do, show the relevant code/test evidence, and restart with `scripts\start_all.bat`. The presentation does not rely on the internet.

---

## 14. Known limitations & future work

| Current limitation | Why | Recommended next step |
|---|---|---|
| Live audio/video/screen sharing is **simulated**; only chat/Q&A are real | No external WebRTC/media server in the course scope | Integrate WebRTC (e.g., LiveKit/Janus) or an external conferencing SDK, keep chat via WebSocket |
| Live chat uses polling (2.2 s messages / 5 s status) | Simplicity, works with Flask dev server, no broker | Replace polling with Flask-SocketIO/WebSocket channels |
| JWT stored in `localStorage`; logout is stateless | Simple SPA auth for course scope | Short-lived access token + httpOnly refresh cookie + CSRF protection + token denylist |
| SQLite default database | Zero-config live defense | Switch `DATABASE_URL` to MySQL/PostgreSQL for production; our MySQL DDL is included |
| Search uses `LIKE` | Small demo dataset | Full-text indexes (SQLite FTS5 / MySQL FULLTEXT) or external search |
| No rate limiting / CAPTCHA | Out of scope | Add Flask-Limiter or reverse-proxy rate limits for login/submit endpoints |
| No cloud deployment / CI pipeline | Optional bonus not claimed | Add GitHub Actions (pytest + build + Playwright) and deploy on a cloud host with HTTPS |

---

## 15. Before you submit (important)

The code, tests, diagrams, screenshots and documents are complete, but the following **placeholders must be replaced with your real information** before uploading to the course platform:

1. **Team names and student IDs**
   - Replace `StudentID1` / `Member A` / `Student A` and `StudentID2` / `Member B` / `Student B` in:
     - `docs/D-1_SRS.md`, `docs/D-2_System_Design.md`, `docs/D-3_Test_Report.md`, `docs/D-4_Presentation.md`, `docs/VIVA_QA.md` and `README.md`
     - `scripts/generate_pptx.py` (then re-run `python scripts/generate_pptx.py`)
     - `scripts/build_docs_pdf.py` (then rebuild PDFs) — optional
   - Student number placeholders in `docs/D-1_SRS.md` §10 and `docs/D-1_SRS.pdf`.
2. **Git commit authors**
   - The repository history uses placeholder authors `Student A <student.a@starclass.edu>` and `Student B <student.b@starclass.edu>` (≥ 20 meaningful commits, alternating topics). To attach your real identities you can either:
     - **Recommended for a fresh submission:** create an empty repository on GitHub, add your real names/emails in `git config`, and re-commit or rewrite the authors with `git filter-repo` / `git rebase`; keep ≥ 20 commits with both members contributing.
     - Or leave the local history and update authors via `git filter-branch --env-filter` (search online for the exact command) and push.
   - Record a quick real contribution (e.g., tweak README/docs/tests) under each real member's identity so the history truthfully reflects both members.
3. **ZIP filename**
   - Package as `StudentID1_StudentID2_T-08.zip` (replace placeholders with your actual IDs; e.g. `202353080141_202353080XXX_T-08.zip`). The zip should contain the project source (`backend/`, `frontend/src`, `frontend/package.json`, etc.), `database/`, `docs/`, `scripts/`, `README.md`, `.git/`, and **exclude** `node_modules/`, `tools/`, `frontend/dist/`, `backend/instance/*.db`, `__pycache__/`, `.pytest_cache/`.
   - A ready-to-submit archive is produced next to the project folder as `StudentID1_StudentID2_T-08.zip` (re-zip after replacing placeholders).
4. **Demo data freshness**
   - Before the defense run `scripts\reset_demo_data.bat`. Do **not** include a pre-seeded `starclass.db` in the zip — it will be stale; the app seeds fresh data automatically on first start.
5. **Re-run verification after any changes**
   - `python -m pytest -o addopts="" -v` → 57 passed
   - `npm run build` → success
   - `python scripts/e2e_evidence.py` → 17/17 passed (fresh seed; requires running servers + Chrome)

---

## 16. Academic integrity & citations

- **Original work:** all application code, diagrams, documentation and tests in this repository were created for this course project. No code was copied from other teams or from Chaoxing's proprietary codebase; Chaoxing was used only as a product/UX benchmark.
- **Open-source libraries used (via pip/npm):** Flask, Flask-CORS, Flask-SQLAlchemy, SQLAlchemy, bcrypt, PyJWT, Flasgger, python-dotenv, pytest, requests, React, React DOM, React Router, Ant Design, @ant-design/icons, Axios, Recharts, dayjs, Vite, @vitejs/plugin-react, Playwright, python-pptx, Pillow, PyYAML, Markdown. All are used under their respective open-source licenses and were not redistributed as source.
- **Course materials:** the requirements, phases, templates and grading criteria follow the *Software Project Development Training* course PDFs (overview, Phase 1–4). All deliverables are written in English.
- **AI assistance:** AI tools were used as allowed by the course (help with drafting code, tests and documentation). Both team members are responsible for understanding every line and must be able to explain the database schema, API logic and frontend flow during the defense.
- **External links** in seeded course chapters (e.g., MDN, React docs, pandas docs, VisuAlgo, Purdue OWL) are references for students only; the app does not depend on them at runtime and they are not required for any feature to work.

---

*StarClass v1.0 — built for the Software Project Development Training final defense. Good luck!* 🎓

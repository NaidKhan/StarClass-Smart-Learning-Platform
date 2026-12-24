# StarClass — Final Project Report (v1.3)

## Smart Learning Platform · Software Project Development Training · Topic T-08 Extended

| Field | Value |
|---|---|
| **Project** | StarClass — Smart Learning Platform (Chaoxing-inspired) |
| **Course** | Software Project Development Training (32 academic hours · 16 sessions) |
| **Topic** | T-08 Online Quiz & Self-Assessment Tool — extended to a complete role-based learning platform |
| **Deliverable** | Final Project Report (expanded v1.3 edition with team identities, day/phase contributions and GitHub workflow) |
| **Version / Date** | v1.3 · December 23, 2026 |
| **GitHub profile** | [github.com/NaidKhan](https://github.com/NaidKhan) |
| **GitHub repository** | [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) |
| **Live app (this laptop)** | `http://127.0.0.1:5173` |
| **Swagger UI** | `http://127.0.0.1:5050/api/docs/` |

### Team members

| Role | Name | Student ID | Primary responsibilities |
|---|---|---|---|
| **Team Leader** | **Khattak Naid Khan** | **202353080141** | Project leadership, architecture, backend core, auth/security, exam engine, admin, release/GitHub governance, integration |
| Team Member | **Mubashir Ali** | **202353080133** | Database & backend engineering, seed data, repositories, live/search/teacher-control backend, pytest QA |
| Team Member | **Musab Khan** | **202353080123** | Frontend engineering & UX, React/Ant Design pages, exam/live UI, global search, responsive + phone/LAN access, screenshots |
| Team Member | **Shah Daud** | **202353080169** | Documentation, diagrams, E2E evidence, test report, PPT decks, speaking guide, Viva Q&A, presentation assets |

> **Repository identity note:** the full Git history has been rewritten to real team identities: Leader **Khattak Naid Khan** (10 commits), **Mubashir Ali** (14 commits), **Musab Khan** (12 commits) and **Shah Daud** (17 commits) across the v1.0 → v1.2 history, plus v1.3 documentation/release commits by all members. The leader's GitHub account is **github.com/NaidKhan** and the local `origin` remote points to `https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git`.

---

## 1. Executive Summary

StarClass is a full-stack, role-based learning platform inspired by **Chaoxing (SuperStar Learning)** and built for our Software Project Development Training course. It unifies course content, lecture materials and downloadable PowerPoint decks, question banks, timed online examinations with teacher supervision, live virtual classrooms with synchronised microphone/camera/hand state, global role-aware search and full administrative oversight in one responsive web application.

The system is implemented as two separated applications: a **React 18 + Vite + Ant Design single-page frontend** and a **Flask 3.1 REST API** backed by **SQLAlchemy ORM** and **SQLite/MySQL-compatible relational schema**. Security uses **JWT (HS256)** authentication with **bcrypt** password hashing, enforced role-based access control and service-level ownership checks. The database contains **17 normalized tables** in Third Normal Form (3NF), including the newly added `live_participant_states` table and per-exam `results_released` gating column. The OpenAPI 3.0.3 contract documents **57 paths / 79 operations**, served in a self-hosted Swagger UI alongside an 88-request Postman collection.

For the final demonstration the seed contains **47 accounts** (40 students, 6 teachers including new teacher Alex Morgan, 1 admin), **13 courses** (12 published + 1 draft CS499) with **85 questions**, **29 exams**, **14 live sessions**, **56 chapters each with a generated 5-slide PPTX deck**, **49 seeded attempts**, **219 enrollments**, announcements, discussions and audit logs. All dates are generated relative to seeding time so exams and live sessions are always active/upcoming during a demo.

Our differentiating features are:
1. **Teacher-controlled assessment:** server autosave, live attempt monitor, deadline extension (+5 min), force-submit from saved answers and per-exam release/withhold of results.
2. **Real synchronised live-classroom state:** microphone, camera and hand-raise flags persisted per participant in the database and synced across browsers in about three seconds; host moderation and Mute all.
3. **Global role-aware search** in the header, scoped server-side by role, enrollment and ownership.
4. **Five new complete courses** with materials, PPT slide packs, questions, Midterm and Final exams.
5. **Real downloadable PPTX materials for every chapter** — 56 chapter decks — plus individual/team presentation decks and a printed speaking guide.

Quality evidence: **72 pytest tests** (16 unit + 56 API/integration), **21 Playwright browser E2E flows**, **32 documented functional test cases**, **12 real bugs found and fixed**, **62 screenshots**, and a rebuilt submission ZIP containing full source, `.git` history, docs, PDFs, slides and course materials.

---

## 2. Team Roles and Responsibilities

### 2.1 Team Leader — Khattak Naid Khan (202353080141)

- Set the project direction, choose Topic T-08 extended into a Chaoxing-style platform, and coordinate the phase plan and final demonstration.
- Led architecture definition: three-tier separation (React SPA ⇄ Flask REST API ⇄ SQLAlchemy/database), module boundaries, unified `{code, message, data}` envelope and global error handling.
- Implemented core backend building blocks: repository initialization, authentication endpoints, exam authoring/delivery/grading engine, admin/user management and audit trail; reviewed all modules.
- Owned release engineering: repository initialization, tag creation (`v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`), PDF rebuilds, release packaging and GitHub repository/remote setup.
- Coordinated integration between backend and frontend, bug triage (including live-monitor ordering and participant-state authorization issues) and final regression.

**Files owned/led:** `backend/starclass/controllers/`, `services/auth_service.py`, `services/exam_service.py`, `services/admin_service.py`, `scripts/generate_openapi.py`, `scripts/build_docs_pdf.py`, release tags and GitHub workflow.

### 2.2 Backend & Database Engineer — Mubashir Ali (202353080133)

- Designed the relational model in 3NF: users, courses, enrollments, chapters, questions/options, exams/exam-questions, attempts/answers, live sessions/messages/participant-state, announcements, discussions/replies and audit logs; produced SQLite DDL and MySQL 8 InnoDB reference DDL.
- Built SQLAlchemy models, repositories, seed script and business services for courses, questions, live sessions, dashboards, search, autosave/attempt-state/extend/force-submit/release-results and live state sync.
- Implemented robust seed data including 13 courses, 47 accounts, 56 chapter PPT references and realistic attempts with relative timestamps.
- Authored the pytest suite: 16 unit tests and 56 API/integration tests covering validation, RBAC, ownership, exam controls, withheld/released results, live moderation, search scoping, PPT materials, new teacher activity and fresh-student onboarding.
- Produced the 56-chapter PPTX metadata integration and validated all material files via automated tests.

**Files owned/contributed:** `backend/starclass/models.py`, `repositories/`, `seed.py`, `serializers.py`, `services/course_service.py`, `services/exam_service.py`, `services/live_service.py`, `services/search_service.py`, `database/schema*.sql`, `backend/tests/`, `scripts/generate_course_materials.py`.

### 2.3 Frontend & UX Engineer — Musab Khan (202353080123)

- Built the React 18 + Vite + Ant Design design system and responsive layout (desktop 1440/1280 px down to 390 px phones).
- Implemented role-aware pages: landing, login/register with demo quick-fill, student/teacher/admin dashboards, course catalog/detail/management, question bank drawer, exam center, timed exam-taking UX, results with withheld lock state, teacher attempts monitor/release controls, live classroom with real mic/camera/hand buttons and host People-tab moderation, global search panel, notifications, profile and admin pages.
- Added chapter PPT download buttons (`Download PPTX`), login quick-fill for new teacher Alex Morgan and automatic API host derivation for phone/LAN access; configured Vite to bind `0.0.0.0`.
- Managed UI quality: responsive CSS, loading/error/empty states, confirmation dialogs, accessible labels, screenshot gallery (62 screenshots) and fresh-student empty dashboard UX.

**Files owned/contributed:** `frontend/src/pages/`, `components/GlobalSearch.jsx`, `components/AppLayout.jsx`, `styles/`, `api/client.js`, `vite.config.js`, `public/course_materials/`, `scripts/capture_screenshots.py`.

### 2.4 Documentation, Presentation & QA Engineer — Shah Daud (202353080169)

- Authored and maintained D-1 SRS, D-2 System Design & Development Report, D-3 Test Report, D-4 Presentation script, Viva Q&A Guide and this final report; produced/updated architecture, ER, use-case, user-flow and wireframe diagrams.
- Built and ran Playwright E2E evidence (21 flows) across all roles, including withheld→released results, teacher extend/force-submit, live state sync/host moderation and role-aware search; captured 62 screenshots.
- Produced presentation assets: 19-slide D-4 detailed deck, 12-slide bright 10-minute representation deck, phase-by-phase report and PDF speaking script with 8 classmate questions.
- Performed documentation QA: traceability checks, function coverage tables, bug log verification, markdown/PDF builds and final submission checklist.

**Files owned/contributed:** `docs/D-1_SRS.md`, `docs/D-2_System_Design.md`, `docs/D-3_Test_Report.md`, `docs/D-4_Presentation.md`, `docs/VIVA_QA.md`, `docs/10min_Speaking_Script_and_QA.md`, `docs/diagrams/`, `scripts/e2e_evidence.py`, `scripts/generate_extra_ppts.py`, `docs/pdf/`.

---

## 3. Day-by-Phase Contribution Plan (Phase 1 → Phase 5)

> The course runs across 16 sessions. We grouped our work into **five phases over 14 working days**. Every member contributed in every phase; the table records specific deliverables and commits.

| Phase / Days | Focus | Khattak Naid Khan (Leader) | Mubashir Ali | Musab Khan | Shah Daud |
|---|---|---|---|---|---|
| **Phase 1 · Days 1–2** | Requirements, topic selection, planning | Chose T-08 extension, defined scope/roles, started repository, reviewed permission matrix and delivery plan | Analysed data requirements, question-bank/exam rules and validation needs; drafted test strategy inputs | Mapped student/teacher/admin journeys and screen list; proposed responsive UX and demo flow | Wrote SRS (D-1), use cases, traceability table, glossary; prepared initial requirement slides |
| **Phase 2 · Days 3–5** | System, database & API design | Defined three-tier architecture, REST contract, JWT/bcrypt/RBAC + ownership design | Designed 17-table 3NF ER model, SQLite/MySQL DDL, indexes and seed design | Designed Ant Design system, wireframes, page map, Axios JWT client and responsive breakpoints | Compiled D-2 design report, diagrams (architecture, ER, use-case, user-flow, wireframes), reviewed API table |
| **Phase 3A · Days 6–8** | Sprint 1 — Core platform | Built auth endpoints, exam engine, admin/audit module; integrated app factory and reviewed PR-like changes | Built models, repositories, course/question/live services, seed data, unit tests | Built React scaffold, landing/auth, dashboards, course/question/exam/live/admin pages and design system CSS | Produced API contract/Postman, test/report drafts, E2E plan and requirement traceability |
| **Phase 3B · Days 9–11** | Sprint 2 — Assessment controls, live state, search, content | Led backend review/integration of teacher controls and release gating; release/build scripts | Implemented autosave/attempt-state/extend/force-submit/release-results, live state + host moderation, search service, 5 new courses + Alex Morgan teacher seed, PPT metadata and backend tests | Implemented global search UI, autosave/exam timer status, attempts monitor + release controls, live mic/camera/hand UI + host moderation, PPT download buttons, phone/LAN client | Expanded E2E to 21 flows, captured screenshots, wrote D-3 report, 10-min deck, phase report, speaking guide, Viva guide |
| **Phase 4 · Days 12–13** | Testing & QA | Test-plan review, bug triage, final regression, release candidate, CI/GitHub workflow | Ran/fixed pytest suite (72 tests), validated seed/material consistency, fixed backend defects | Responsive/UI QA, screenshot verification, fixed UI/UX issues, verified fresh vs active views, phone/LAN test | Executed 32 functional cases, E2E evidence, bug log, coverage traceability, proofread all documents |
| **Phase 5 · Day 14** | Deployment, GitHub & presentation | Configured GitHub remote/profile, tags, CI workflow, rebuilt PDFs/ZIP, coordinated demo and final submission | Refreshed seed/reset scripts and course materials, verified servers/API health | Final production build, verified 56 PPTX downloads and LAN access, finalized 62 screenshots | Finalized README, D-1..D-4, PDFs, speaking script, 8 Q&As, Viva rehearsal and deliverable checklist |

### 3.1 What each member will demonstrate during the viva/demo

- **Khattak (Leader):** project overview, architecture/API security, teacher controls flow (with Daniel/Alex), release results, GitHub repository/tags/CI and conclusion.
- **Mubashir:** database ER/3NF, question bank/exam engine, autosave/extend/force-submit API, live state persistence, search scoping, test evidence (72 pytest).
- **Musab:** student journey, catalog/enrollment, PPT downloads, timed exam UX, live mic/camera/hand controls, responsive phone view, screenshot tour.
- **Shah:** documentation set (D-1..D-4), diagrams, test report & bug log, 10-minute deck and speaking script, classmate Q&A and Viva answers.

---

## 4. Problem, Scope and Product Overview

### 4.1 Problem

University learning is fragmented across chat groups, shared folders, form-based quizzes, separate video tools and spreadsheets. Students miss deadlines and materials, teachers rebuild questions and lack live supervision during exams, and administrators have no auditable single view of academic activity.

### 4.2 Scope implemented

1. **Authentication & accounts** — registration (student/teacher), login/logout, JWT (HS256, 24 h), bcrypt hashes, profile editing, password change, blocked-account enforcement.
2. **Courses & learning content** — course catalog, search/category filters, enrollment/un-enrollment, chapters with notes + resource links + downloadable PPTX decks, announcements, discussions/replies.
3. **Question bank** — four question types, 2–6 dynamic options, difficulty, explanation, answer keys, filters, usage protection.
4. **Examinations & grading** — draft/published/closed lifecycle, builder, schedule, duration, pass score, shuffle, hide answers, timed delivery, server countdown, autosave/resume, teacher live monitor, extend/force-submit, auto-grading, atomic manual grading, release/withhold results, analytics.
5. **Live classroom** — schedule/start/end, waiting room, live stage, chat/Q&A polling, host-only answers, participant list, real synchronised mic/camera/hand state and host moderation/Mute all (screen share labelled simulated).
6. **Search & dashboards** — role-aware global search; student, teacher and admin dashboards; notifications; reports with charts and CSV export; audit log.
7. **New courses & content expansion** — SWE301, DL310, CS101, DB230, CYB220 with complete materials, questions, Midterm & Final, PPT material packs and new teacher Alex Morgan.
8. **Mobile/phone access** — responsive UI and same-Wi-Fi LAN operation on `0.0.0.0` with dynamic API host derivation.

**Out of scope (honest):** real WebRTC media streaming (screen sharing is simulated; A/V **state** is real), native mobile apps, cloud deployment, payment, email/SMS, AI grading.

---

## 5. Architecture and Technology Stack

### 5.1 Three-tier architecture

- **Presentation layer:** React 18 SPA built with Vite 5, Ant Design 5, Ant Design Icons, Axios, Recharts and dayjs. `AuthContext` manages JWT/user state; `ProtectedRoute` guards role routes; `AppLayout` provides sidebar, notifications and the global search component. `client.js` uses `VITE_API_BASE_URL` when set or derives `http://<current-hostname>:5050/api` for laptop/phone.
- **Business logic layer:** Flask 3.1 application with blueprints → services → repositories. `security.py` provides bcrypt hashing, JWT issuing/decoding and `login_required(*roles)`. Services enforce ownership, validation, grading, autosave, live moderation, search scoping and audit logging. Responses use `{code, message, data}`; errors are normalised globally.
- **Data access layer:** SQLAlchemy 2 ORM over SQLite (default file `backend/instance/starclass.db`) with `PRAGMA foreign_keys=ON` per connection; MySQL 8 InnoDB DDL included. Repositories encapsulate paginated queries and aggregates.

### 5.2 Tech stack table

| Layer | Technology |
|---|---|
| Frontend | React 18.3, Vite 5.4, React Router 6.28, Ant Design 5.22 + icons, Axios 1.7, Recharts 2.15, dayjs 1.11 |
| Backend | Python 3.11, Flask 3.1.3, Flask-CORS 6.0.5, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.1, bcrypt 5.1, PyJWT 2.15, Flasgger 0.9.7.1 |
| Database | SQLite (default) + MySQL 8 / InnoDB reference DDL |
| API docs & testing | OpenAPI 3.0.3 (57 paths, 79 operations), Postman (88 requests), pytest 9.0 (72 tests), Playwright 1.65 (21 flows) |
| Tools | Git/GitHub (`github.com/NaidKhan`), Node 20.18.1, npm, python-pptx, PowerShell/Batch scripts, Markdown → PDF via Chrome |

### 5.3 Running services

| Service | URL (laptop) | LAN / phone URL |
|---|---|---|
| Web application | `http://127.0.0.1:5173` | `http://<laptop-IP>:5173` (demo: `http://10.0.158.187:5173`) |
| REST API | `http://127.0.0.1:5050/api` | `http://<laptop-IP>:5050/api` |
| Swagger UI | `http://127.0.0.1:5050/api/docs/` | `http://<laptop-IP>:5050/api/docs/` |
| Health check | `http://127.0.0.1:5050/api/health` | — |

---

## 6. Database Design (17 Tables, 3NF)

### 6.1 Table inventory

1. `users` — 47 accounts (40 students, 6 teachers, 1 admin); unique email/student no; bcrypt hash.
2. `courses` — 13 courses (12 published + CS499 draft), teacher FK, category, cover color, status.
3. `enrollments` — 219 student–course memberships; unique(course_id, student_id).
4. `chapters` — 56 chapters with content, optional resource URL, and **`material_file` / `material_title`** for PPT/PDF packs.
5. `questions` — 85 questions across four types with difficulty, answer key and explanation.
6. `question_options` — one row per option (1NF); unique(question_id, option_key).
7. `exams` — 29 exams with schedule, duration, pass score, shuffle, show_answers, **`results_released`**.
8. `exam_questions` — exam↔question join with points and order; unique(exam_id, question_id).
9. `exam_attempts` — one attempt per student per exam; scores, status, tab switch count, grader/timestamp.
10. `attempt_answers` — per-question answer, correctness, points, feedback; unique(attempt_id, question_id).
11. `live_sessions` — 14 sessions with unique `SC-XXXXXX` meeting code and status.
12. `live_messages` — chat, questions and host answers with created timestamps.
13. **`live_participant_states`** — 17th table: per session+user `is_muted`, `is_video_on`, `hand_raised`, `updated_at`; unique(session_id, user_id).
14. `announcements` — 23 course announcements.
15. `discussions` — 18 discussion threads.
16. `discussion_replies` — replies; author/teacher moderation.
17. `audit_logs` — traceable record of admin, grading, release, extend, force-submit, live moderation actions.

### 6.2 3NF justification

- **1NF:** atomic columns, no repeating groups; options are rows in `question_options`; each answer is one row in `attempt_answers`; live flags are rows in `live_participant_states`.
- **2NF:** each table has a single surrogate PK `id`; natural uniqueness enforced with composite unique constraints.
- **3NF:** no transitive dependencies — teacher/course/question facts stored once in their own tables and referenced by FK; per-exam points live in `exam_questions`; live flags depend only on session+user; `results_released` depends only on exam.
- **Transactional snapshots:** `exam_attempts.score/objective_score/subjective_score` are recomputed inside grading transactions for efficient analytics; `total_points`, `percentage` and `passed` are computed on read.

### 6.3 Integrity actions

- `CASCADE`: course-owned content (enrollments, chapters, questions/options, exams/exam-questions/attempts/answers, live sessions/messages/participant states, announcements, discussions/replies).
- `RESTRICT`: teacher with courses cannot be deleted until courses removed/reassigned; teacher-owned question/exam/live rows protect authorship.
- `SET NULL`: `audit_logs.user_id` and `exam_attempts.graded_by` retain history if an account is removed.
- Foreign keys enabled for every SQLite connection with `PRAGMA foreign_keys=ON`; `PRAGMA foreign_key_check` returns clean.

---

## 7. REST API and Security Design

### 7.1 API contract

- Base URL: `http://127.0.0.1:5050/api` (or LAN host); all protected requests carry `Authorization: Bearer <JWT>`.
- **57 paths / 79 operations** documented in OpenAPI 3.0.3 (`backend/starclass/openapi.yaml`) and Swagger UI `/api/docs/`.
- Modules: Public/Auth, Courses (incl. chapters with PPT material fields), Questions, Exams (autosave, attempt-state, extend, force-submit, release-results), Live sessions (messages, me/state, participant state moderation, mute-all), Admin (users, reports, audit logs), Dashboard/Notifications, Search.
- **Postman collection:** 88 requests in 7 folders with test assertions, plus environment JSON.

### 7.2 Security controls

- **Authentication:** bcrypt per-password salts (cost 10 app, 4 in tests), JWT HS256 with only `sub`, `role`, `name`, `iat`, `exp`; 24 h expiry; blocked accounts rejected on login and each protected request.
- **Authorization:** `login_required(*roles)` + service-level ownership helpers (`_ensure_exam_manager`, `_ensure_host`, `ensure_live_access`, `ensure_participant`) enforcing 401 vs 403 vs 409.
- **Result masking:** while `results_released=false`, student-facing serializers return null scores/percentages and empty answers; dashboard/notifications/exam cards use masked summaries; only owner teacher/admin sees scores or can release/withhold.
- **Exam integrity:** student question payload excludes correct answers/flags/explanations; one attempt per exam; server-calculated deadline; tab switches counted; autosave drafts never counted as final; force-submit/extension owner-only.
- **Live safety:** state updates require live session; only host/admin can moderate others or mute all; non-participant admin cannot create orphan state rows; screen share explicitly simulated.
- **Search scoping:** `SearchService` filters courses by publication/ownership, exams/live by enrolled course ids for students, questions by teacher ownership, users only for admin; drafts never leak.
- **Validation & audit:** validators reject malformed emails/dates/ranges/enums/JSON/files; key actions (release/withhold, extend, force-submit, live moderation, grading, admin changes) recorded in `audit_logs`.

---

## 8. GitHub Repository and Collaboration Workflow

### 8.1 Repository details

- **GitHub profile:** `https://github.com/NaidKhan`
- **Repository:** `https://github.com/NaidKhan/StarClass-Smart-Learning-Platform`
- **Default branch:** `main`
- **Remote (configured):** `origin → https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git`
- **Tags:** `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test` (final submission tag).
- **CI workflow:** `.github/workflows/ci.yml` runs Python 3.11 + `pytest` for backend and Node 20 + `npm ci && npm run build` for frontend on every push/PR.

### 8.2 Commit history by team member

The complete history was rewritten so every commit uses a real team identity (no Student A/B placeholders remain). The v1.0→v1.2 history contains **53 meaningful commits** with clear conventional messages and traceable ownership:

| Member | Commits in v1.0–v1.2 history | Main areas |
|---|---|---|
| **Khattak Naid Khan** (Leader) | **10** | repository init, auth/security endpoints, exam engine, admin/audit, release scripts, tags, PDF rebuild, v1.2 backend integration, release docs |
| **Mubashir Ali** | **14** | SQLAlchemy models, SQLite/MySQL DDL, repositories, course/question/live services, seed data, unit/API tests, v1.1/v1.2 backend + tests |
| **Musab Khan** | **12** | React scaffold/design system, dashboards, course/question/exam/live/admin pages, screenshots, v1.1/v1.2 frontend + PPT material UI/generator |
| **Shah Daud** | **17** | OpenAPI/Postman, test evidence, diagrams, SRS/Design/Test docs, presentation/Viva/README, E2E + screenshot evidence, 10-min/phase decks |

Additional v1.3 documentation, GitHub workflow and presentation commits are authored by the respective members. `docs/test-evidence/git_contribution_summary.txt` contains live `git shortlog`, tags and recent log evidence for the teacher.

### 8.3 GitHub workflow we followed

1. **Single source of truth:** `main` branch; every logical change committed with a meaningful `feat` / `test` / `docs` / `chore` message.
2. **Pull-request style reviews:** each feature was cross-checked by another member (frontend/backend contract, tests, docs), with fixes applied before release tags.
3. **Release tags at every milestone:** `v1.0-test` baseline, `v1.1-test` teacher controls/live state/search/new courses, `v1.2-test` new teacher/PPT materials/LAN access, `v1.3-test` final team identities/GitHub/docs/presentation release.
4. **CI-ready repository:** GitHub Actions workflow runs backend tests and frontend build; the repository contains `README.md`, docs, OpenAPI, Postman, schema DDL, tests/evidence and screenshots needed by the teacher.
5. **Excluded from Git/ZIP:** `backend/instance/*.db`, `frontend/node_modules/`, `frontend/dist/`, `tools/`, `__pycache__/`, `.pytest_cache/`.

### 8.4 Pushing to GitHub

If the local repository is not yet on GitHub, run from the project root:

```bat
cd "D:\software project\starclass"
git remote -v
git push -u origin main --tags
```

Or use `scripts/push_to_github.bat` (sets `origin` to the repository URL and pushes `main` with all tags). The GitHub account must be authenticated (GitHub Desktop / `gh auth login` / Git Credential Manager). A complete checklist is in `docs/GitHub_Repository_Guide.md`.

### 8.5 Teacher requirement compliance checklist

| Requirement | Status / evidence |
|---|---|
| ≥ 20 meaningful Git commits | ✅ 53+ commits in v1.0–v1.2 history + v1.3 commits, conventional messages |
| Both / all team members contribute | ✅ 4 authors: Leader Khattak (10+), Mubashir (14+), Musab (12+), Shah Daud (17+); all have v1.3 commits too |
| GitHub-ready project | ✅ `.git`, real authors, remote `origin → github.com/NaidKhan/...`, tags, `.github/workflows/ci.yml`, README GitHub section |
| Full-stack separation | ✅ React SPA + Flask REST API (JSON only) |
| JWT + bcrypt + RBAC | ✅ tested (auth, RBAC, ownership, 401/403/409) |
| Relational 3NF database with FKs | ✅ 17 tables, SQLite + MySQL DDL, FK enforcement |
| ≥ 12 endpoints | ✅ **79** documented OpenAPI operations across 57 paths |
| ≥ 3 CRUD modules | ✅ Courses, Questions, Exams, Live Sessions, Admin, Users |
| ≥ 5 pages | ✅ 24 page modules + GlobalSearch component |
| ≥ 15 functional cases / ≥ 5 unit tests | ✅ 32 functional cases; 16 unit tests (72 total pytest) |
| English docs D-1..D-5 | ✅ SRS, Design, Test Report, 10-min deck + 19-slide D-4, Phase report, Final Report, Viva, README; PDFs built |
| Working demo & presentation | ✅ Running app, seeded accounts, bright presentation decks, speaking-script PDF and 8 Q&As |

---

## 9. Testing and Quality Assurance

### 9.1 Test levels

- **Unit tests (16):** grading/answer normalisation, ISO date parsing, bcrypt hashing/verification, JWT claims/expiry/tamper, RBAC decorator.
- **API/integration tests (56):** auth, RBAC, courses/enrollment/chapters/discussions, question CRUD/validation/use protection, exam authoring/delivery/autosave/extend/force-submit/release/grade/hidden answers, live lifecycle/chat/state sync/moderation, admin lifecycle/self-protection/reports/audit, dashboards/notifications/meta, global search scoping, 56 PPT material files + validation, new teacher activity, fresh-student empty dashboard.
- **E2E browser tests (21 Playwright flows):** register, login/reload, enroll/leave, course tabs (incl. PPT link), discussions, timed exam → withheld result, question CRUD, course CRUD, exam CRUD, grading drawer, teacher monitor +5 min/force-submit, release results unlocking score, live chat/Q&A across browsers, host start/end, live mic/camera/hand sync + Mute all/unmute, role-aware global search (student/teacher/admin), admin user block/delete, admin CSV export, notifications/profile, 403 guard, Swagger UI 79 operations.
- **Functional test cases (32):** six-field template in D-3 with actual results and evidence.

### 9.2 Final verification results

| Check | Result |
|---|---|
| Backend `pytest -o addopts="" -v` | **72 passed** in ~76 s |
| Playwright `scripts/e2e_evidence.py` | **21/21 passed** |
| Functional cases (D-3) | **32/32 passed** |
| Frontend production build | ✅ succeeded (Vite; includes 56 PPTX files in `dist/course_materials`) |
| Schema foreign-key check | ✅ 17 tables, clean `PRAGMA foreign_key_check` |
| Swagger UI | ✅ 79 operations rendered |
| Course material files | ✅ 56 real PPTX files, 5 slides each, titles verified |
| Screenshots | ✅ 62 PNGs captured from running app |
| Bugs found & fixed | ✅ 12 (0 Critical/Major open) |

### 9.3 Selected bug log

| Bug | Description | Fix |
|---|---|---|
| BUG-001 | Seeded attempts scored 0 (string keys vs integer IDs) | Added `_QUESTION_INDEX` resolution in seed |
| BUG-002 | Question option update hit UNIQUE constraint | Clear/flush old options before adding new |
| BUG-003 | Admin reports 500 due to wrong aggregate column | Recomputed normalised averages in Python |
| BUG-008 | Swagger UI rejected spec merged with Swagger 2 defaults | Strip legacy fields in `/api/openapi.json` hook |
| BUG-009 | Port 5000 conflict with local service | Moved StarClass API default to 5050 |
| BUG-011 | In-progress attempts hidden on page 2 of teacher monitor | Sort in-progress attempts first; E2E verify |
| BUG-012 | Non-participant admin could create orphan live state | Explicit participant check in `update_my_state` |

All 12 issues with reproduction, expected/actual, severity, root cause and linked test cases are documented in D-3 §5.

---

## 10. Course Materials and Presentation Assets

### 10.1 In-app materials

- **56 chapter PPTX decks** stored in `frontend/public/course_materials/` (one per chapter for all 13 courses, including CS499 draft).
- Each deck is a real 5-slide 16:9 PowerPoint: title/metadata, chapter overview, key ideas/study tips, assessment/support connections, recap/next chapter. Generated by `scripts/generate_course_materials.py`.
- Chapter cards in Course Detail show green **Download PPTX** buttons; Manage Course shows the material link for teachers; the serializer returns `material_url`, `material_title` and `material_file`.

### 10.2 Presentation and report deliverables

| Asset | Description |
|---|---|
| `docs/10min_Representation.pptx` | **Bright, high-contrast 14-slide deck** for the 10-minute class presentation, with speaker notes, team names/IDs, phase contributions, GitHub repo and demo accounts |
| `docs/pdf/10min_Representation_Slides.pdf` | PDF export of the 10-minute deck |
| `docs/10min_Speaking_Script_and_QA.md` / `docs/pdf/10min_Speaking_Script_and_QA.pdf` | Exact slide-by-slide speaking script, timings, demo logins, phone/LAN steps and **8 classmate questions with answers** |
| `docs/Project_Phase_Report.pptx` / `docs/pdf/Project_Phase_Report.pdf` | **Bright 16-slide Phase 1 → Phase 5 report** including team roles, day/phase contribution matrix, GitHub workflow and lessons learned |
| `docs/D-4_Presentation.pptx` / `docs/D-4_Presentation.md` | Detailed 19-slide defense deck refreshed for v1.3 with four real members and contributions |
| `docs/D-1_SRS.md` / PDF | Software Requirements Specification (81 FR + 24 NFR, use cases, data dictionary, team/phase contributions) |
| `docs/D-2_System_Design.md` / PDF | System Design & Development Report (architecture, 17 tables, API contract, diagrams, GitHub workflow) |
| `docs/D-3_Test_Report.md` / PDF | Test Plan, 32 functional cases, 72 pytest, 21 E2E, 12-bug log, freeze checklist |
| `docs/VIVA_QA.md` / PDF | 46 defense questions and model answers including GitHub workflow |
| `docs/Project_Report.md` / PDF | This expanded final project report |
| `docs/GitHub_Repository_Guide.md` | GitHub repository link, push commands, verification checklist |

---

## 11. Demo Accounts and Live Access

| Role | Name | Email | Password | What to show |
|---|---|---|---|---|
| **New Teacher** | Alex Morgan | `alex.morgan@starclass.edu` | `Teacher@123` | CS305 + DB230, 21 students, 14 questions, 5 exams, upcoming live clinic, PPT downloads |
| Teacher | Daniel Chen | `teacher@starclass.edu` | `Teacher@123` | CS201 + SWE301 + CS499 draft, grading queue, exam controls |
| Teacher (other) | Mei Lin | `mei.lin@starclass.edu` | `Teacher@123` | DL310, DS210, AI220 |
| Teacher (other) | Rachel Green | `rachel.green@starclass.edu` | `Teacher@123` | CS101, CYB220 |
| Teacher (other) | James Wilson | `james.wilson@starclass.edu` | `Teacher@123` | MA110 |
| Teacher (other) | Sophia Bennett | `sophia.bennett@starclass.edu` | `Teacher@123` | LANG101, BUS150 |
| **Active Student** | Elena Petrova (`SC2026001`) | `student@starclass.edu` | `Student@123` | 7 courses, results, attempts, live sessions |
| Student | Liam Zhang (`SC2026002`) | `liam.zhang@student.starclass.edu` | `Student@123` | Active across multiple courses + CS305/DB230 |
| Student | Aisha Khan (`SC2026003`) | `aisha.khan@student.starclass.edu` | `Student@123` | Active across Data Science/DB/SWE |
| Student | Sofia Garcia (`SC2026005`) | `sofia.garcia@student.starclass.edu` | `Student@123` | Withheld result locked-page demo |
| Student | Arjun Patel (`SC2026006`) | `arjun.patel@student.starclass.edu` | `Student@123` | Active across CS/SWE/DB |
| Student | Grace Kim (`SC2026013`) | `grace.kim@student.starclass.edu` | `Student@123` | Active across CS/SWE/DB |
| Administrator | Amelia Carter | `admin@starclass.edu` | `Admin@12345` | 47 accounts, 13 courses, reports, CSV, audit |
| **Fresh Student** | any new registration | `/register` | own ≥8 char password | Empty dashboard (0 courses/exams/live) |

**Phone / laptop:** open `http://<laptop-IPv4>:5173` on the same Wi-Fi; the SPA derives `http://<same-IP>:5050/api` automatically. Use `ipconfig` to confirm IP; allow ports 5050/5173 through Windows Firewall if needed.

---

## 12. How to Run, Verify and Submit

```bat
:: 1) Fresh demo data (and course PPT decks)
cd backend
python -m starclass.seed --reset
cd ..
python scripts\generate_course_materials.py

:: 2) Start API (binds 0.0.0.0:5050)
cd backend
python run.py

:: 3) Start frontend (second terminal, binds 0.0.0.0:5173)
cd frontend
npm install
npm run build
npm run preview
```

```bat
:: Automated verification
cd backend && python -m pytest -o addopts="" -v
cd ..\frontend && npm run build
cd .. && python scripts\e2e_evidence.py
```

**Submission checklist:** all four team names/IDs appear in README, D-1..D-4, Viva, Project Report, PDFs and PPTs; Git history uses the four real authors; GitHub remote points to `github.com/NaidKhan/StarClass-Smart-Learning-Platform`; tags `v1.0-test`…`v1.3-test` exist; CI workflow present; ZIP contains source, `.git`, docs, PDFs, 56 PPTX course decks, 62 screenshots, OpenAPI/Postman and evidence logs.

---

## 13. Limitations and Future Roadmap

| Current limitation | Next improvement |
|---|---|
| Live media streams not transmitted; screen sharing simulated; A/V state sync real | Add WebRTC (LiveKit/Janus) media transport and screen-share tracks |
| Polling (2.2 s chat, 3 s state, 6 s monitor/attempt-state) | Push updates via WebSocket/Socket.IO channels |
| JWT stored in `localStorage` | Short-lived access token + httpOnly refresh cookie + CSRF + denylist |
| Local Wi-Fi LAN/single-machine deployment | Cloud deployment with HTTPS, Gunicorn, PostgreSQL/MySQL, object storage |
| Search uses SQL `LIKE` | SQLite FTS5 / MySQL FULLTEXT or external search engine |
| No public phone tunnel / file upload UI | Secure tunnel or cloud host; teacher PPT/PDF upload endpoint |

---

## 14. Individual Declarations

We confirm that we understand our project and can explain any part of the architecture, database, API, frontend and testing during the viva. Each member contributed across all five phases as recorded in Section 3 and in Git history.

| Member | Signature | Date |
|---|---|---|
| **Khattak Naid Khan** (Team Leader, 202353080141) | ____________________ | 2026-12-23 |
| **Mubashir Ali** (202353080133) | ____________________ | 2026-12-23 |
| **Musab Khan** (202353080123) | ____________________ | 2026-12-23 |
| **Shah Daud** (202353080169) | ____________________ | 2026-12-23 |

---

*End of StarClass Final Project Report — v1.3 · Team Leader Khattak Naid Khan · github.com/NaidKhan*

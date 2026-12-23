# System Design & Development Report (D-2)
## StarClass — Smart Learning Platform

| Field | Value |
|---|---|
| **Deliverable** | D-2 — System Design & Development Report |
| **Course** | Software Project Development Training |
| **Version** | 1.3 (adds confirmed team identities, day/phase contribution matrix, GitHub repository & CI workflow; builds on v1.2 teacher/PPT/LAN features) |
| **GitHub** | [github.com/NaidKhan](https://github.com/NaidKhan) · [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) |
| **Date** | December 23, 2026 |
| **Team** | **Team Leader: Khattak Naid Khan (202353080141)** · Team Members: **Mubashir Ali (202353080133)**, **Musab Khan (202353080123)**, **Shah Daud (202353080169)** |

---

## 1. Design Overview

StarClass follows the software engineering lifecycle: the SRS (D-1) defines **what** the system must do; this report defines **how** it is built. Four design products were completed before and during coding:

1. **Three-tier architecture** — separated presentation, business-logic and data-access layers.
2. **Relational database** — **17 tables** in Third Normal Form (3NF) with enforced foreign keys, documented by an ER diagram and `database/schema.sql` (+ MySQL reference DDL). Release 1.1 adds the `live_participant_states` table and `exams.results_released`.
3. **REST API contract** — **57 resource paths and 79 documented operations** with a uniform JSON envelope, JWT security and OpenAPI 3.0 + Postman artefacts (v1.2.0).
4. **User experience design** — wireframes, a cross-workspace user flow, a component library (including the new header global search) and a design system, implemented as a responsive React 18 SPA.

### 1.1 Build order and key decisions

| Decision | Choice | Rationale |
|---|---|---|
| Topic | T-08 Online Quiz & Self-Assessment Tool, extended to a Chaoxing-style learning platform | Delivers the full course/exam/live-class experience requested while keeping the assessment core of T-08. |
| Backend framework | **Flask 3.1** (Python 3.11) with layered packages | Lightweight, explicit controller/service/repository separation, fast to test with pytest; meets the REST + JWT + bcrypt requirements. |
| ORM / database | **SQLAlchemy 2.x + SQLite** (MySQL 8 DDL included) | Zero-configuration live demo, real foreign-key enforcement (`PRAGMA foreign_keys=ON`), portable to MySQL/PostgreSQL. |
| Frontend | **React 18 + Vite 5 + Ant Design 5 + Axios + Recharts** | Course-recommended React 18 + Ant Design + Axios stack; local bundled assets, no CDN dependency. |
| Auth | **JWT (HS256) + bcrypt** | Stateless REST authentication; salted password hashing; role and ownership checks in decorators/services. |
| Live sessions | **Polling-based near real-time chat** (2.2 s messages) + **3 s state sync**; real microphone/camera/hand-raise state and host moderation; screen sharing remains simulated | Satisfies real-time classroom interaction without external WebRTC/media servers; robust on localhost. |
| Exam integrity & controls | **Server autosave** into `attempt_answers` + **6 s teacher monitoring** + deadline extension + force-submit + per-exam **results release gate** | Lets a teacher observe progress and intervene during a live attempt; results stay withheld until the teacher is ready. |
| Live participant state | Dedicated `live_participant_states` table (UNIQUE session+user) | Keeps boolean flags atomic, auditable and cascaded with the session/user; avoids JSON blobs in `live_sessions`. |
| Global search | Single `GET /api/search` service composing role-scoped repository queries | Reuses existing pagination/search filters, enforces role/enrolment scope server-side, no extra index infrastructure needed for the demo dataset. |
| Ports | Frontend **5173**, backend **5050** | 5050 avoids conflicts with a pre-existing local service found on port 5000 during development. |
| Testing | **pytest** (72 automated unit/API tests) + **Playwright** (21 E2E flows) + Swagger UI/Postman | Covers all layers and roles; evidence saved under `docs/test-evidence/`. |
| Teacher & materials (1.2) | New teacher **Alex Morgan** owns CS305 + DB230; every one of 56 chapters has a generated 5-slide PPTX deck under `frontend/public/course_materials/` | Rich ongoing teacher workspace and real downloadable course materials for laptop/phone users. |
| Mobile access (1.2) | Flask and Vite bind `0.0.0.0`; Axios derives API host from the opened page hostname; CORS allows private LAN origins | Same build works at `127.0.0.1` on the laptop and `http://<LAN-IP>:5173` on phones/classmates on the same Wi-Fi (no hard-coded localhost in production URL). |

### 1.2 Team roles, day/phase contributions & GitHub repository

| Role | Name | Student ID | Ownership | Git commits in v1.0–v1.2 |
|---|---|---|---|---|
| **Team Leader** | **Khattak Naid Khan** | **202353080141** | Architecture, backend core auth/exam/admin, release engineering, GitHub/CI and integration | 10 |
| Team Member | **Mubashir Ali** | **202353080133** | Database design & backend services, seed, teacher controls/live/search backend, 72-test pytest suite | 14 |
| Team Member | **Musab Khan** | **202353080123** | React/Ant Design frontend, 24 pages, exam/live/search UI, PPT downloads, responsive/LAN access, screenshots | 12 |
| Team Member | **Shah Daud** | **202353080169** | SRS/Design/Test docs, diagrams, E2E evidence, 10-min/phase decks, speaking guide, Viva, PDFs | 17 |

| Phase / Days | What the team completed (by member) |
|---|---|
| **Phase 1 · Days 1–2** Requirements | **Khattak:** topic/scope, repo setup, plan & role matrix review. **Mubashir:** data/exam/question requirements & test strategy. **Musab:** user journeys, screen list, responsive UX requirements. **Shah:** D-1 SRS, use cases, traceability, glossary. |
| **Phase 2 · Days 3–5** Design | **Khattak:** three-tier architecture, REST API contract, JWT/bcrypt/RBAC design. **Mubashir:** 17-table 3NF ER model, SQLite/MySQL DDL, seed & PPT metadata design. **Musab:** design system, wireframes, page map, Axios JWT client & LAN host derivation. **Shah:** D-2 report, architecture/ER/use-case/flow/wireframe diagrams, API table review. |
| **Phase 3A · Days 6–8** Core implementation | **Khattak:** auth endpoints, exam engine, admin/audit, app integration. **Mubashir:** models/repositories, course/question/live services, seed, unit tests. **Musab:** React scaffold, landing/auth, dashboards, course/question/exam/live/admin pages. **Shah:** OpenAPI/Postman, docs alignment, E2E plan. |
| **Phase 3B · Days 9–11** Assessment/live/search/content | **Khattak:** release/build integration, teacher-control review, GitHub/docs support. **Mubashir:** autosave/attempt-state/extend/force-submit/release-results, live participant state + moderation, search service, 5 new courses + Alex Morgan seed, backend tests. **Musab:** global search panel, autosave/timer UI, monitor/release UI, live mic/camera/hand controls, PPT download UI, phone/LAN client. **Shah:** expanded E2E (21 flows), 62 screenshots, D-3, 10-min deck, phase report, speaking script, Viva. |
| **Phase 4 · Days 12–13** Testing & QA | **Khattak:** test-plan review, bug triage, regression, CI workflow. **Mubashir:** 72 pytest tests, seed/material checks, backend fixes. **Musab:** responsive/UI QA, fresh-vs-active UX, PPT/LAN verification. **Shah:** 32 functional cases, E2E evidence, bug log, coverage traceability, proofreading. |
| **Phase 5 · Day 14** Deployment, GitHub & presentation | **Khattak:** GitHub remote/tags/repo guide, PDF/ZIP release, demo coordination. **Mubashir:** seed/reset & material regeneration checks. **Musab:** production build, 56 PPTX verification, final screenshots. **Shah:** README, final PDFs/decks, speaking script, Viva rehearsal and submit checklist. |

**GitHub workflow & CI:** repository `https://github.com/NaidKhan/StarClass-Smart-Learning-Platform` (profile `github.com/NaidKhan`), branch `main`, tags `v1.0-test` → `v1.3-test`, remote `origin` configured. `.github/workflows/ci.yml` runs backend pytest (72 tests), frontend Vite build and a deliverables/56-PPT sanity check on push and pull request. Full commit history uses the four real author identities and is summarised in `docs/test-evidence/git_contribution_summary.txt`; push instructions are in `docs/GitHub_Repository_Guide.md`.

---

## 2. Three-Tier Architecture

![StarClass Three-Tier Architecture](diagrams/architecture.png)

*Figure 2.1 — Three-tier architecture: React SPA ⇄ Flask REST API ⇄ SQLAlchemy ORM ⇄ relational database.*

### 2.1 Presentation layer (React 18 SPA)

- **Routing:** React Router 6 with nested routes, role-protected route wrappers (`ProtectedRoute`) and focused layouts for exam-taking and the live classroom.
- **UI library:** Ant Design 5 (theme tokens configured in `src/main.jsx`), custom design-system CSS (6 stylesheets: base, landing, shell, academics, exam, live), `@ant-design/icons`, Recharts charts.
- **Global chrome:** `AppLayout` hosts the sidebar, notification bell, role pill and the **GlobalSearch** component (`components/GlobalSearch.jsx`), which debounces ~260 ms, calls `GET /api/search?q=…` and renders grouped, clickable results without leaving the current page until a result is chosen.
- **HTTP:** a single Axios instance (`src/api/client.js`) derives its base URL from `VITE_API_BASE_URL` when set, otherwise from `window.location` (`http://<current-hostname>:5050/api`) so laptop and phone share one build. A request interceptor attaches `Authorization: Bearer <token>`; a response interceptor unwraps the envelope, normalises errors and redirects to `/login?expired=1` on 401.
- **Media assets:** Vite serves `frontend/public/course_materials/*.pptx`; each chapter card shows a green **Download PPTX** button from `material_url` (e.g. `/course_materials/CS201_Chapter_01_Slides.pptx`).
- **Phone/laptop access:** `vite.config.js` and `run.py` bind `0.0.0.0`; CORS default allows localhost plus private LAN IPs on ports 5173/4173. Open `http://<computer-LAN-IP>:5173` on any device on the same Wi-Fi.
- **State:** `AuthContext` stores the JWT and user, validates the session with `/auth/me` on load, and exposes `login`, `register`, `logout`, `refreshUser` and `updateUser`. Page data is fetched per view with explicit loading, error and empty states.
- **No server-side rendering:** Flask never renders HTML templates for the app; it only serves JSON and the self-hosted Swagger UI.

### 2.2 Business logic layer (Flask REST API)

The backend follows a strict request path: **middleware → controller → service → repository → ORM/database**.

```
HTTP request
  └─ CORS + Flask routing
       └─ login_required(*roles) middleware      # JWT decode, user lookup, status check, RBAC
            └─ Controller (blueprint)            # parse request, call service, wrap success envelope
                 └─ Service                      # validation, ownership, workflow rules, grading, audit
                      └─ Repository              # SQLAlchemy SELECT / pagination / aggregate queries
                           └─ ORM models         # 17 tables, relationships, constraints
                                └─ SQLite / MySQL
  └─ Global error handlers                       # ApiError / IntegrityError / 404 / 405 / 500 → unified envelope
```

Backend package structure (`backend/starclass/`):

| Package / module | Responsibility |
|---|---|
| `__init__.py` | Application factory, SQLite FK pragma listener, CORS, blueprint registration, error handlers, docs |
| `config.py` | Environment-driven config (JWT secret/expiry, DB URI, CORS origins, bcrypt rounds); testing overrides |
| `extensions.py` | `db = SQLAlchemy()` |
| `models.py` | 17 SQLAlchemy models with check constraints, unique constraints and relationships (incl. `Exam.results_released`, `LiveParticipantState` and `Chapter.material_file` / `material_title`) |
| `security.py` | bcrypt hash/verify, JWT create/decode, `login_required(*roles)`, ownership helper |
| `grading.py` | Pure functions for answer normalisation, objective grading and safe question serialisation |
| `serializers.py` | Role-aware JSON serialisers for users, courses, questions, exams, attempts, live sessions; masks scores/answers while results are withheld and emits participant audio/video/hand state |
| `utils.py` | UTC helpers, ISO-8601 parsing/serialisation, validators, allowed enums |
| `errors.py`, `responses.py` | `ApiError`, global error handlers, success/pagination helpers, JSON body parser |
| `controllers/` | 7 blueprints: `auth`, `courses`, `questions`, `exams`, `live`, `admin`, `public` (includes `/api/search`) |
| `services/` | 8 services: `auth`, `course`, `question`, `exam`, `live`, `dashboard`, `admin`, `public` + `search` |
| `repositories/` | 6 repositories: `user`, `course`, `question`, `exam`, `live`, `admin` — all ORM queries live here |
| `seed.py` | Idempotent demo seeder: **47 users** (40 students, **6 teachers** incl. Rachel Green and new teacher **Alex Morgan**, 1 admin), 13 courses (12 published incl. the five complete new courses + CS499 draft), 85 questions, 29 exams, 14 live sessions, 56 chapters each with a PPTX material file, 49 attempts, 219 enrollments, announcements, discussions and audit logs |
| `docs.py`, `openapi.yaml` | Self-hosted Swagger UI at `/api/docs/`, spec at `/api/openapi.yaml` and `/api/openapi.json` |
| `run.py` | Development entry point (ensures seed data, binds `0.0.0.0:5050` so LAN devices can reach the API) |

### 2.3 Data-access layer

- **SQLAlchemy ORM** maps Python models to relational tables; relationships use eager/lazy loading deliberately (`lazy="joined"` for frequently read parent rows).
- **Referential integrity:** every SQLite connection executes `PRAGMA foreign_keys=ON` via an SQLAlchemy `connect` event listener; MySQL DDL declares `InnoDB` foreign keys.
- **Transactions:** services mutate via `db.session` and call a single `db.session.commit()`; global handlers roll back on exceptions. Grading (`_finalize_attempt`), autosave upserts and release toggles each commit atomically.
- **Repository pagination:** `paginate_statement()` computes count and applies `OFFSET/LIMIT`, returning `{items, total, page, per_page, pages}`. `SearchService` reuses these role-scoped `paginate()` queries with `search=q, per_page=5`.

### 2.4 Deployment / runtime view

| Component | Local address | Start command |
|---|---|---|
| Flask REST API | `http://127.0.0.1:5050` | `cd backend && python run.py` |
| Swagger UI | `http://127.0.0.1:5050/api/docs/` | served by Flask/Flasgger with local static assets |
| React SPA (dev or preview) | `http://127.0.0.1:5173` | `cd frontend && npm run dev` (or `npm run preview` after `npm run build`) |
| Database | `backend/instance/starclass.db` (SQLite) | created/seeded automatically on first run |

Configuration is supplied through environment variables: `SECRET_KEY`, `JWT_SECRET_KEY`, `JWT_EXPIRES_HOURS` (24), `DATABASE_URL`, `CORS_ORIGINS` (default includes localhost + private LAN regex), `BCRYPT_ROUNDS` (10), `HOST` (`0.0.0.0`), `PORT` (5050) and optional frontend `VITE_API_BASE_URL`.

> **Phone / laptop access (same Wi-Fi):** both servers bind all interfaces; open `http://<your-computer-LAN-IP>:5173` from a phone or another laptop. The SPA automatically calls `http://<same-IP>:5050/api`. Run `ipconfig` for the IPv4 address and allow ports 5050/5173 through the OS firewall if prompted.

---

## 3. Technology Stack

| Layer | Technology | Version | Usage |
|---|---|---|---|
| Frontend | React | 18.3.1 | Component UI, hooks, context |
| Frontend | Vite | 5.4.x | Dev server and production build |
| Frontend | React Router DOM | 6.28.x | Nested routing and guards |
| Frontend | Ant Design + icons | 5.22.x / 5.5.x | Forms, tables, drawers, modals, notifications |
| Frontend | Axios | 1.7.x | REST client with JWT/error interceptors |
| Frontend | Recharts | 2.15.x | Bar and donut charts on dashboards/reports |
| Frontend | dayjs | 1.11.x | Date formatting and parsing |
| Backend | Python | 3.11.5 | Runtime |
| Backend | Flask / Flask-CORS | 3.1.3 / 6.0.5 | REST API and CORS |
| Backend | Flask-SQLAlchemy / SQLAlchemy | 3.1.1 / 2.1.x | ORM and session management |
| Backend | bcrypt | 5.1.0 | Salted password hashing |
| Backend | PyJWT | 2.15.1 | HS256 JWT issuing/validation |
| Backend | Flasgger | 0.9.7.1 | Self-hosted Swagger UI |
| Database | SQLite (default) / MySQL 8 DDL | — | Relational storage with FK enforcement |
| Testing | pytest | 9.0.2 | 72 unit + API/integration tests |
| Testing | Playwright (system Chrome 159) | 1.65.3 | 21 end-to-end UI flows and screenshot evidence |
| Tooling | Git + GitHub repository + GitHub Actions CI | — | 53+ meaningful commits by 4 real members (Khattak 10+, Mubashir 14+, Musab 12+, Shah 17+ before v1.3); tags v1.0–v1.3; `.github/workflows/ci.yml`; remote `github.com/NaidKhan/StarClass-Smart-Learning-Platform` |

---

## 4. Database Design

### 4.1 Design process

1. **Conceptual:** identified **17 entities** from the SRS: users, courses, enrollments, chapters, questions, question options, exams, exam questions, exam attempts, attempt answers, live sessions, live participant states, live messages, announcements, discussions, discussion replies and audit logs.
2. **Logical:** defined primary keys, foreign keys and cardinalities; resolved many-to-many relationships with join tables (`enrollments`, `exam_questions`); represented choice options as rows (`question_options`) to satisfy 1NF. Per-session microphone/camera/hand flags are modelled as `live_participant_states` rows (one per session+user) rather than repeating groups on `live_sessions`.
3. **Physical:** wrote `database/schema.sql` (exported from SQLAlchemy metadata, **17 tables + indexes**) and equivalent `database/schema_mysql.sql` (InnoDB, `ENUM`, `AUTO_INCREMENT`, FK actions, indexes). Release 1.1 added `exams.results_released` + `live_participant_states`; release 1.2 adds `chapters.material_file` and `chapters.material_title` for downloadable PPTX/PDF packs.

### 4.2 ER diagram

![StarClass ER Diagram](diagrams/er-diagram.png)

*Figure 4.1 — Entity-Relationship diagram. A high-resolution SVG is available at `docs/diagrams/er-diagram.svg`.*

### 4.3 Relational schema mapping (summary)

```
users(id PK, email UQ, password_hash, full_name, role, status, student_no UQ, bio, avatar_color, created_at, updated_at)
courses(id PK, title, code UQ, description, category, cover_color, teacher_id FK→users, status, created_at, updated_at)
enrollments(id PK, course_id FK→courses, student_id FK→users, enrolled_at)  UNIQUE(course_id, student_id)
chapters(id PK, course_id FK→courses, title, content, resource_url, material_file, material_title, order_index, created_at, updated_at)
questions(id PK, course_id FK→courses, teacher_id FK→users, type, difficulty, stem, correct_answer, explanation, timestamps)
question_options(id PK, question_id FK→questions, option_key, option_text, is_correct)  UNIQUE(question_id, option_key)
exams(id PK, course_id FK→courses, teacher_id FK→users, title, description, start_at, end_at, duration_minutes, pass_score, status, shuffle_questions, show_answers, results_released, timestamps)
exam_questions(id PK, exam_id FK→exams, question_id FK→questions, points, order_index)  UNIQUE(exam_id, question_id)
exam_attempts(id PK, exam_id FK→exams, student_id FK→users, started_at, expires_at, submitted_at, status, objective_score, subjective_score, score, tab_switch_count, graded_by FK→users, graded_at, created_at)  UNIQUE(exam_id, student_id)
attempt_answers(id PK, attempt_id FK→exam_attempts, question_id FK→questions, answer_text, is_correct, points_awarded, graded, teacher_feedback, updated_at)  UNIQUE(attempt_id, question_id)
live_sessions(id PK, course_id FK→courses, teacher_id FK→users, title, description, start_at, end_at, meeting_code UQ, status, timestamps)
live_participant_states(id PK, session_id FK→live_sessions, user_id FK→users, is_muted, is_video_on, hand_raised, updated_at)  UNIQUE(session_id, user_id)
live_messages(id PK, session_id FK→live_sessions, user_id FK→users, content, message_type, created_at)
announcements(id PK, course_id FK→courses, author_id FK→users, title, content, timestamps)
discussions(id PK, course_id FK→courses, author_id FK→users, title, content, created_at)
discussion_replies(id PK, discussion_id FK→discussions, author_id FK→users, content, created_at)
audit_logs(id PK, user_id FK→users SET NULL, action, entity_type, entity_id, detail, created_at)
```

### 4.4 Third Normal Form (3NF) justification

| Normal form | Requirement | How StarClass satisfies it |
|---|---|---|
| **1NF** | Atomic values, no repeating groups | Choice options are **rows** in `question_options` (`option_key`, `option_text`, `is_correct`) instead of `option_a..option_d` columns. Attempt answers store one row per question (`attempt_answers`). Comma-separated option keys such as `A,B,C` are a single atomic answer value for one question. |
| **2NF** | 1NF + no partial dependency on part of a composite key | Every table uses a single surrogate primary key `id`; natural uniqueness is enforced with separate unique constraints (`UNIQUE(exam_id, student_id)`, `UNIQUE(exam_id, question_id)`). No non-key attribute depends on only part of a candidate key. |
| **3NF** | 2NF + no transitive dependency | Descriptive attributes are stored only in the table of the entity they describe: teacher name/email lives in `users` (not copied into `courses`); course title/code is in `courses`; question stem/answer is in `questions` and referenced by `exam_questions`; points for a question **in an exam** live in `exam_questions` because they depend on the exam-question pair, not on the question alone. Live audio/video/hand flags depend on the **session+user** pair and live only in `live_participant_states`; `results_released` is a property of the exam alone and lives in `exams`. |
| Derived values | Avoid storing derivable data | Exam `total_points`, attempt `percentage` and pass/fail are computed at read time (sum of `exam_questions.points` / attempt score ratio). `exam_attempts.score/objective_score/subjective_score` are denormalised **grading snapshots** (deliberate, transactional, used for analytics) and are always recomputed from `attempt_answers` inside the grading transaction. |

### 4.5 Physical data dictionary (all 17 tables)

> SQLite types are shown; the MySQL DDL uses equivalent types (`INT AUTO_INCREMENT`, `ENUM`, `TINYINT(1)`, `DATETIME`). All timestamps store UTC.

**1. `users`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK, auto-increment |
| `email` | VARCHAR(120) | UNIQUE, NOT NULL, indexed; normalised lowercase |
| `password_hash` | VARCHAR(255) | NOT NULL; bcrypt hash; never serialized |
| `full_name` | VARCHAR(80) | NOT NULL |
| `role` | VARCHAR(20) | NOT NULL, CHECK `student/teacher/admin`, indexed |
| `status` | VARCHAR(20) | NOT NULL, CHECK `active/blocked`, default `active` |
| `student_no` | VARCHAR(40) | UNIQUE, nullable (students only) |
| `bio` | VARCHAR(300) | NOT NULL, default `''` |
| `avatar_color` | VARCHAR(20) | NOT NULL, default `indigo` |
| `created_at` / `updated_at` | DATETIME | NOT NULL; default now; updated on change |

**2. `courses`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `title` | VARCHAR(140) | NOT NULL, indexed |
| `code` | VARCHAR(24) | UNIQUE, NOT NULL, indexed; uppercase letters/digits/hyphens |
| `description` | TEXT | NOT NULL; 10–4000 chars validated |
| `category` | VARCHAR(60) | NOT NULL, indexed |
| `cover_color` | VARCHAR(20) | NOT NULL (indigo, violet, teal, amber, rose, blue, emerald, slate) |
| `teacher_id` | INTEGER | FK → `users.id` ON DELETE RESTRICT, NOT NULL, indexed |
| `status` | VARCHAR(20) | CHECK `draft/published/archived`, NOT NULL, indexed |
| `created_at` / `updated_at` | DATETIME | NOT NULL |

**3. `enrollments`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `student_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `enrolled_at` | DATETIME | NOT NULL |
| — | — | UNIQUE(`course_id`, `student_id`) — prevents duplicate enrollment |

**4. `chapters`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `title` | VARCHAR(160) | NOT NULL |
| `content` | TEXT | NOT NULL, default `''` |
| `resource_url` | VARCHAR(500) | NOT NULL, default `''`; must start with http:// or https:// |
| `material_file` | VARCHAR(255) | NOT NULL, default `''`; optional PPTX/PDF filename from `frontend/public/course_materials/` (safe regex + existence checked when set via API) |
| `material_title` | VARCHAR(160) | NOT NULL, default `''`; display label for the download button |
| `order_index` | INTEGER | NOT NULL, default 0 |
| `created_at` / `updated_at` | DATETIME | NOT NULL |

**5. `questions`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `teacher_id` | INTEGER | FK → `users.id` ON DELETE RESTRICT, NOT NULL, indexed |
| `type` | VARCHAR(24) | CHECK `single_choice/multiple_choice/true_false/short_answer`, indexed |
| `difficulty` | VARCHAR(12) | CHECK `easy/medium/hard`, indexed |
| `stem` | TEXT | NOT NULL, 3–5000 chars |
| `correct_answer` | TEXT | canonical `true`/`false` or reference answer; empty for choice types |
| `explanation` | TEXT | NOT NULL, default `''` |
| `created_at` / `updated_at` | DATETIME | NOT NULL |

**6. `question_options`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `question_id` | INTEGER | FK → `questions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `option_key` | VARCHAR(4) | NOT NULL (A–F) |
| `option_text` | VARCHAR(500) | NOT NULL |
| `is_correct` | BOOLEAN | NOT NULL, default false |
| — | — | UNIQUE(`question_id`, `option_key`) |

**7. `exams`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `teacher_id` | INTEGER | FK → `users.id` ON DELETE RESTRICT, NOT NULL, indexed |
| `title` | VARCHAR(160) | NOT NULL, indexed |
| `description` | TEXT | NOT NULL, default `''` |
| `start_at`, `end_at` | DATETIME | NOT NULL; end > start validated in service |
| `duration_minutes` | INTEGER | NOT NULL, default 60; CHECK > 0; API validates 1–600 |
| `pass_score` | INTEGER | NOT NULL, default 60; percentage 0–100 |
| `status` | VARCHAR(20) | CHECK `draft/published/closed`, indexed |
| `shuffle_questions` | BOOLEAN | NOT NULL, default false |
| `show_answers` | BOOLEAN | NOT NULL, default true |
| `results_released` | BOOLEAN | NOT NULL, default false; while false, student endpoints hide scores/answers for this exam |
| `created_at` / `updated_at` | DATETIME | NOT NULL |

**8. `exam_questions`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `exam_id` | INTEGER | FK → `exams.id` ON DELETE CASCADE, NOT NULL, indexed |
| `question_id` | INTEGER | FK → `questions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `points` | INTEGER | NOT NULL, default 5; CHECK > 0; API validates 1–100 |
| `order_index` | INTEGER | NOT NULL, default 0 |
| — | — | UNIQUE(`exam_id`, `question_id`) — no duplicate question in an exam |

**9. `exam_attempts`** — see also SRS §6.3.

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `exam_id` | INTEGER | FK → `exams.id` ON DELETE CASCADE, NOT NULL, indexed |
| `student_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `started_at`, `expires_at` | DATETIME | NOT NULL; deadline = min(start + duration, exam.end_at) |
| `submitted_at` | DATETIME | NULL until submitted |
| `status` | VARCHAR(20) | CHECK `in_progress/submitted/graded`, indexed |
| `objective_score`, `subjective_score`, `score` | FLOAT | NOT NULL, default 0 |
| `tab_switch_count` | INTEGER | NOT NULL, default 0 |
| `graded_by` | INTEGER | FK → `users.id` ON DELETE SET NULL, nullable |
| `graded_at` | DATETIME | NULL |
| `created_at` | DATETIME | NOT NULL |
| — | — | UNIQUE(`exam_id`, `student_id`) |

**10. `attempt_answers`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `attempt_id` | INTEGER | FK → `exam_attempts.id` ON DELETE CASCADE, NOT NULL, indexed |
| `question_id` | INTEGER | FK → `questions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `answer_text` | TEXT | NULL; normalised selected keys (`A` / `A,B,C`), `true`/`false`, or short-answer text |
| `is_correct` | BOOLEAN | NULL for pending short answers; true/false after grading |
| `graded` | BOOLEAN | NOT NULL, default false; true for objectives and manually graded short answers |
| `points_awarded` | FLOAT | NOT NULL, default 0 |
| `teacher_feedback` | TEXT | NOT NULL, default `''` |
| `updated_at` | DATETIME | NOT NULL |
| — | — | UNIQUE(`attempt_id`, `question_id`) |

**11. `live_sessions`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `teacher_id` | INTEGER | FK → `users.id` ON DELETE RESTRICT, NOT NULL, indexed |
| `title` | VARCHAR(160) | NOT NULL, indexed |
| `description` | TEXT | NOT NULL, default `''` |
| `start_at`, `end_at` | DATETIME | NOT NULL; end > start |
| `meeting_code` | VARCHAR(24) | UNIQUE, NOT NULL (`SC-XXXXXX`, ambiguous characters excluded) |
| `status` | VARCHAR(20) | CHECK `scheduled/live/ended`, indexed |
| `created_at` / `updated_at` | DATETIME | NOT NULL |

**12. `live_messages`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `session_id` | INTEGER | FK → `live_sessions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `user_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `content` | TEXT | NOT NULL; 1–500 chars validated |
| `message_type` | VARCHAR(16) | CHECK `chat/question/answer`, default `chat` |
| `created_at` | DATETIME | NOT NULL |

**13. `live_participant_states`** (new in 1.1)

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `session_id` | INTEGER | FK → `live_sessions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `user_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `is_muted` | BOOLEAN | NOT NULL, default false; microphone muted |
| `is_video_on` | BOOLEAN | NOT NULL, default true; camera enabled |
| `hand_raised` | BOOLEAN | NOT NULL, default false; raise-hand flag |
| `updated_at` | DATETIME | NOT NULL; refreshed on each state change |
| — | — | UNIQUE(`session_id`, `user_id`) — one state row per participant per session (host or enrolled student) |

**14. `announcements`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `author_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `title` | VARCHAR(180) | NOT NULL (3–180 chars) |
| `content` | TEXT | NOT NULL (1–5000 chars) |
| `created_at` / `updated_at` | DATETIME | NOT NULL |

**15. `discussions`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `course_id` | INTEGER | FK → `courses.id` ON DELETE CASCADE, NOT NULL, indexed |
| `author_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `title` | VARCHAR(180) | NOT NULL (3–180 chars) |
| `content` | TEXT | NOT NULL (1–5000 chars) |
| `created_at` | DATETIME | NOT NULL |

**16. `discussion_replies`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `discussion_id` | INTEGER | FK → `discussions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `author_id` | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `content` | TEXT | NOT NULL (1–3000 chars) |
| `created_at` | DATETIME | NOT NULL |

**17. `audit_logs`**

| Column | Type | Constraints / meaning |
|---|---|---|
| `id` | INTEGER | PK |
| `user_id` | INTEGER | FK → `users.id` ON DELETE SET NULL, nullable, indexed |
| `action` | VARCHAR(80) | NOT NULL, indexed (e.g. `admin.user_created`, `exam.published`, `attempt.graded`) |
| `entity_type` | VARCHAR(40) | NOT NULL, default `system` |
| `entity_id` | INTEGER | NULL |
| `detail` | VARCHAR(500) | NOT NULL, default `''` |
| `created_at` | DATETIME | NOT NULL, indexed |

### 4.6 Referential integrity actions

| FK relationship | ON DELETE | Reason |
|---|---|---|
| `courses.teacher_id → users.id` | RESTRICT | A teacher with courses cannot be deleted until courses are removed/reassigned. |
| `questions.teacher_id`, `exams.teacher_id`, `live_sessions.teacher_id → users.id` | RESTRICT | Preserve authorship/ownership of academic content. |
| `enrollments`, `chapters`, `questions`, `exams`, `live_sessions`, `announcements`, `discussions` → `courses.id` | CASCADE | Course deletion removes its owned content atomically. |
| `question_options`, `exam_questions`, `exam_attempts` → exams/questions | CASCADE | Owned child rows are removed with their parent; application-level guards block deleting questions/exams that are in use. |
| `attempt_answers → exam_attempts.id`, `live_messages → live_sessions.id`, `live_participant_states → live_sessions.id`, `discussion_replies → discussions.id` | CASCADE | Owned children. |
| `live_participant_states.user_id → users.id` | CASCADE | Removing a user removes their per-session audio/video/hand state rows. |
| `users` → enrollments, attempts, messages, replies, authored content | CASCADE | Deleting a student cleans up their participation. |
| `attempt_answers`, `exam_attempts` | CASCADE (via exam) | Attempt data is part of exam lifecycle. |
| `audit_logs.user_id`, `exam_attempts.graded_by → users.id` | SET NULL | Keep history even if the actor account is removed. |

### 4.7 Indexes

- Unique: `users.email`, `users.student_no`, `courses.code`, `live_sessions.meeting_code`, and composite unique keys listed above (including `live_participant_states(session_id, user_id)`).
- Query indexes: `courses(status, category, teacher_id)`, `enrollments(student_id)`, `questions(course_id, teacher_id, type, difficulty)`, `exams(course_id, teacher_id, status)`, `exam_attempts(status, student_id)`, `live_sessions(status, course_id, teacher_id)`, `live_participant_states(session_id, user_id)`, `live_messages(session_id)`, `audit_logs(created_at, action)`.
- Search uses SQL `LIKE` on title/stem/description; acceptable for the dataset size. For large-scale deployment, full-text indexes (SQLite FTS5 / MySQL FULLTEXT) are the recommended upgrade.

---

## 5. REST API Contract

### 5.1 Principles

- **Resources & plural nouns:** `/api/courses`, `/api/questions`, `/api/exams`, `/api/live-sessions`, `/api/attempts`, `/api/admin/users`.
- **HTTP verbs:** `GET` read, `POST` create/action, `PUT` full/partial update, `DELETE` remove.
- **JSON only:** requests and responses are JSON (`Content-Type: application/json`).
- **Stateless:** every protected request carries `Authorization: Bearer <JWT>`.
- **Unified envelope:**

```json
// Success
{ "code": 0, "message": "Exam started. Good luck!", "data": { "...": "..." } }

// Error (handled globally)
{ "code": 40301, "message": "You do not have permission to modify this exam.", "data": null }
```

- **Status codes:** `200 OK`, `201 Created`, `400 Bad Request`, `401 Unauthorized` (missing/invalid/expired token; 40102 = expired), `403 Forbidden` (role, ownership, blocked account 40302), `404 Not Found`, `405 Method Not Allowed`, `409 Conflict` (duplicate/state violation), `500 Internal Server Error`.
- **Pagination:** `?page=1&per_page=12`; response `data = {items, total, page, per_page, pages}`. Max `per_page` = 100.
- **Time:** ISO-8601 UTC strings ending in `Z` on output; inputs accept `Z` or offset and are converted to UTC.
- **Documentation:** Swagger UI at `http://127.0.0.1:5050/api/docs/`, raw spec at `/api/openapi.yaml` and `/api/openapi.json`; Postman collection in `docs/api/StarClass.postman_collection.json`.

### 5.2 Endpoint table

<!-- BEGIN_API_CONTRACT -->
The table below is generated from `backend/starclass/openapi.yaml` (OpenAPI 3.0.3). All protected routes require `Authorization: Bearer <JWT>`; responses use the unified envelope described in §5.1.

#### Public

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/health` | Public | Health check | — | 200 OK |
| `GET` | `/api/public/overview` | Public | Landing page overview (stats + featured published courses) | — | 200 OK |
| `GET` | `/api/meta` | Any authenticated | Form metadata and (for admins) the teacher directory | — | 200 OK |
| `GET` | `/api/search` | Any authenticated | Global role-aware search (courses, exams, live sessions; question bank for staff; users for admin) | `q` (query) | 200 OK |

#### Auth

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `POST` | `/api/auth/register` | Public | Register a student or teacher account | body `RegisterRequest` | 201 Account created + JWT |
| `POST` | `/api/auth/login` | Public | Log in and receive a JWT | body `LoginRequest` | 200 OK |
| `POST` | `/api/auth/logout` | Any authenticated | Log out (stateless JWT — client discards token) | — | 200 OK |
| `GET` | `/api/auth/me` | Any authenticated | Current authenticated user | — | 200 OK |
| `PUT` | `/api/auth/profile` | Any authenticated | Update own profile | body `ProfileUpdateRequest` | 200 OK |
| `PUT` | `/api/auth/password` | Any authenticated | Change own password | body `PasswordChangeRequest` | 200 OK |

#### Courses

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/courses` | Any authenticated | List courses (role-aware, searchable, paginated) | `page` (query), `per_page` (query), `search` (query), `category` (query), `status` (query), `enrolled` (query), `mine` (query), `all` (query) | 200 OK |
| `POST` | `/api/courses` | Teacher / Admin | Create a course | body `CourseRequest` | 201 Course created |
| `GET` | `/api/courses/{course_id}` | Any authenticated | Get course detail with chapters, announcements, exams, live sessions and discussions | `course_id` (path) | 200 OK |
| `PUT` | `/api/courses/{course_id}` | Teacher / Admin | Update a course (owner teacher or admin) | `course_id` (path), body `CourseUpdateRequest` | 200 OK |
| `DELETE` | `/api/courses/{course_id}` | Teacher / Admin | Delete a course and its related content | `course_id` (path) | 200 OK |
| `POST` | `/api/courses/{course_id}/enroll` | Student | Enroll in a published course | `course_id` (path) | 201 Enrolled |
| `DELETE` | `/api/courses/{course_id}/enroll` | Student | Leave an enrolled course | `course_id` (path) | 200 OK |
| `GET` | `/api/courses/{course_id}/students` | Teacher / Admin | List enrolled students with progress and averages | `course_id` (path) | 200 OK |
| `DELETE` | `/api/courses/{course_id}/students/{student_id}` | Teacher / Admin | Remove a student from the course | `course_id` (path), `student_id` (path) | 200 OK |
| `GET` | `/api/courses/{course_id}/chapters` | Any authenticated | List course chapters | `course_id` (path) | 200 OK |
| `POST` | `/api/courses/{course_id}/chapters` | Teacher / Admin | Create a chapter | `course_id` (path), body `ChapterRequest` | 201 Chapter created |
| `PUT` | `/api/chapters/{chapter_id}` | Teacher / Admin | Update a chapter | `chapter_id` (path), body `ChapterRequest` | 200 OK |
| `DELETE` | `/api/chapters/{chapter_id}` | Teacher / Admin | Delete a chapter | `chapter_id` (path) | 200 OK |
| `GET` | `/api/courses/{course_id}/announcements` | Any authenticated | List course announcements | `course_id` (path) | 200 OK |
| `POST` | `/api/courses/{course_id}/announcements` | Teacher / Admin | Post an announcement | `course_id` (path), body `AnnouncementRequest` | 201 Announcement created |
| `PUT` | `/api/announcements/{announcement_id}` | Teacher / Admin | Update an announcement | `announcement_id` (path), body `AnnouncementRequest` | 200 OK |
| `DELETE` | `/api/announcements/{announcement_id}` | Teacher / Admin | Delete an announcement | `announcement_id` (path) | 200 OK |
| `GET` | `/api/courses/{course_id}/discussions` | Any authenticated | List course discussions with replies (course participants) | `course_id` (path) | 200 OK |
| `POST` | `/api/courses/{course_id}/discussions` | Any authenticated | Start a discussion (course participants) | `course_id` (path), body `DiscussionRequest` | 201 Discussion created |
| `DELETE` | `/api/discussions/{discussion_id}` | Any authenticated | Delete a discussion (author, course teacher or admin) | `discussion_id` (path) | 200 OK |
| `POST` | `/api/discussions/{discussion_id}/replies` | Any authenticated | Reply to a discussion (course participants) | `discussion_id` (path), body `ReplyRequest` | 201 Reply created |
| `DELETE` | `/api/discussion-replies/{reply_id}` | Any authenticated | Delete a reply (author, course teacher or admin) | `reply_id` (path) | 200 OK |

#### Questions

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/questions` | Teacher / Admin | List question bank (teachers see their own, admins see all) | `page` (query), `per_page` (query), `search` (query), `course_id` (query), `type` (query), `difficulty` (query) | 200 OK |
| `POST` | `/api/questions` | Teacher / Admin | Create a question | body `QuestionRequest` | 201 Question created |
| `GET` | `/api/questions/{question_id}` | Teacher / Admin | Get a question with answer key | `question_id` (path) | 200 OK |
| `PUT` | `/api/questions/{question_id}` | Teacher / Admin | Update a question | `question_id` (path), body `QuestionRequest` | 200 OK |
| `DELETE` | `/api/questions/{question_id}` | Teacher / Admin | Delete an unused question | `question_id` (path) | 200 OK |

#### Exams

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/exams` | Any authenticated | List exams (role-aware: students see enrolled published/closed exams) | `page` (query), `per_page` (query), `search` (query), `course_id` (query), `status` (query), `phase` (query) | 200 OK |
| `POST` | `/api/exams` | Teacher / Admin | Create a draft exam | body `ExamRequest` | 201 Exam created |
| `GET` | `/api/exams/{exam_id}` | Any authenticated | Get exam detail (staff: answer key + analytics; students: summary + own attempt) | `exam_id` (path) | 200 OK |
| `PUT` | `/api/exams/{exam_id}` | Teacher / Admin | Update an exam without attempts | `exam_id` (path), body `ExamUpdateRequest` | 200 OK |
| `DELETE` | `/api/exams/{exam_id}` | Teacher / Admin | Delete an exam without attempts | `exam_id` (path) | 200 OK |
| `POST` | `/api/exams/{exam_id}/questions` | Teacher / Admin | Add a question from the bank to the exam | `exam_id` (path), body `ExamQuestionRequest` | 201 Question added |
| `PUT` | `/api/exams/{exam_id}/questions/{exam_question_id}` | Teacher / Admin | Update points or order of an exam question | `exam_id` (path), `exam_question_id` (path), body `ExamQuestionUpdateRequest` | 200 OK |
| `DELETE` | `/api/exams/{exam_id}/questions/{question_id}` | Teacher / Admin | Remove a question from the exam | `exam_id` (path), `question_id` (path) | 200 OK |
| `POST` | `/api/exams/{exam_id}/publish` | Teacher / Admin | Publish (or reopen) an exam | `exam_id` (path) | 200 OK |
| `POST` | `/api/exams/{exam_id}/close` | Teacher / Admin | Close an exam | `exam_id` (path) | 200 OK |
| `POST` | `/api/exams/{exam_id}/start` | Student | Start or resume an exam attempt (idempotent while in progress) | `exam_id` (path) | 200 OK |
| `POST` | `/api/exams/{exam_id}/submit` | Student | Submit answers; objective questions auto-grade, short answers await manual grading | `exam_id` (path), body `ExamSubmitRequest` | 200 OK |
| `GET` | `/api/exams/{exam_id}/attempts` | Teacher / Admin | List exam attempts with analytics and grading queue | `exam_id` (path) | 200 OK |
| `PUT` | `/api/exams/{exam_id}/autosave` | Student | Autosave in-progress answers so teachers can monitor progress and force-submit | `exam_id` (path), body `ExamAutosaveRequest` | 200 OK |
| `GET` | `/api/exams/{exam_id}/attempt-state` | Student | Poll own attempt state (status, deadline extensions, saved count) | `exam_id` (path) | 200 OK |
| `POST` | `/api/exams/{exam_id}/release-results` | Teacher / Admin | Release or withhold exam results for students | `exam_id` (path), body `ReleaseResultsRequest` | 200 OK |
| `GET` | `/api/attempts/my` | Student | List the current student's attempts (results withheld until released) | — | 200 OK |
| `GET` | `/api/attempts/{attempt_id}` | Any authenticated | Get attempt detail with answers, feedback and (when allowed) answer key; students see a locked state while results are withheld | `attempt_id` (path) | 200 OK |
| `PUT` | `/api/attempts/{attempt_id}/grade` | Teacher / Admin | Grade short-answer responses and finalize the attempt | `attempt_id` (path), body `GradeAttemptRequest` | 200 OK |
| `POST` | `/api/attempts/{attempt_id}/extend` | Teacher / Admin | Extend an in-progress attempt deadline | `attempt_id` (path), body `ExtendAttemptRequest` | 200 OK |
| `POST` | `/api/attempts/{attempt_id}/force-submit` | Teacher / Admin | Force-submit an in-progress attempt from its autosaved answers | `attempt_id` (path) | 200 OK |

#### Live Sessions

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/live-sessions` | Any authenticated | List live sessions (role-aware, accessible courses only) | `page` (query), `per_page` (query), `search` (query), `course_id` (query), `status` (query) | 200 OK |
| `POST` | `/api/live-sessions` | Teacher / Admin | Schedule a live session | body `LiveSessionRequest` | 201 Session scheduled |
| `GET` | `/api/live-sessions/{session_id}` | Any authenticated | Get live session detail with participants | `session_id` (path) | 200 OK |
| `PUT` | `/api/live-sessions/{session_id}` | Teacher / Admin | Update a live session | `session_id` (path), body `LiveSessionUpdateRequest` | 200 OK |
| `DELETE` | `/api/live-sessions/{session_id}` | Teacher / Admin | Delete a live session (must not be live) | `session_id` (path) | 200 OK |
| `POST` | `/api/live-sessions/{session_id}/start` | Teacher / Admin | Start the live session (host or admin) | `session_id` (path) | 200 OK |
| `POST` | `/api/live-sessions/{session_id}/end` | Teacher / Admin | End the live session (host or admin) | `session_id` (path) | 200 OK |
| `GET` | `/api/live-sessions/{session_id}/messages` | Any authenticated | Poll live chat / Q&A messages (after_id) | `session_id` (path), `after_id` (query) | 200 OK |
| `POST` | `/api/live-sessions/{session_id}/messages` | Any authenticated | Send a chat message, student question or host answer | `session_id` (path), body `LiveMessageRequest` | 201 Message created |
| `PUT` | `/api/live-sessions/{session_id}/me/state` | Any authenticated | Toggle own microphone, camera or raised-hand state while the session is live | `session_id` (path), body `ParticipantStateRequest` | 200 OK |
| `PUT` | `/api/live-sessions/{session_id}/participants/{user_id}/state` | Teacher / Admin | Host moderation: mute/unmute or enable/disable the camera of a participant | `session_id` (path), `user_id` (path), body `ParticipantStateRequest` | 200 OK |
| `POST` | `/api/live-sessions/{session_id}/mute-all` | Teacher / Admin | Host control: mute every enrolled student in the live session | `session_id` (path) | 200 OK |

#### Admin

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/admin/users` | admin | List users | `page` (query), `per_page` (query), `search` (query), `role` (query), `status` (query) | 200 OK |
| `POST` | `/api/admin/users` | admin | Create a user (any role) | body `AdminCreateUserRequest` | 201 User created |
| `GET` | `/api/admin/users/{user_id}` | admin | Get a user | `user_id` (path) | 200 OK |
| `PUT` | `/api/admin/users/{user_id}` | admin | Update a user, block/unblock or reset password | `user_id` (path), body `AdminUpdateUserRequest` | 200 OK |
| `DELETE` | `/api/admin/users/{user_id}` | admin | Delete a user (not self; teachers with courses and the last admin are protected) | `user_id` (path) | 200 OK |
| `GET` | `/api/admin/audit-logs` | admin | Paginated audit log | `page` (query), `per_page` (query) | 200 OK |
| `GET` | `/api/admin/reports` | admin | Platform report: summary, course performance, top students and recent audit logs | — | 200 OK |

#### Dashboard

| Method | Path | Access | Purpose | Parameters / body | Success response |
|---|---|---|---|---|---|
| `GET` | `/api/dashboard` | Any authenticated | Role-aware dashboard data (student / teacher / admin) | — | 200 OK |
| `GET` | `/api/notifications` | Any authenticated | Role-aware notification feed | — | 200 OK |

*Total: 79 documented operations across 57 paths (generated from the OpenAPI contract).*
<!-- END_API_CONTRACT -->

### 5.3 Representative request/response examples

**Login**

```http
POST /api/auth/login HTTP/1.1
Content-Type: application/json

{ "email": "student@starclass.edu", "password": "Student@123" }
```

```json
HTTP/1.1 200 OK
{
  "code": 0,
  "message": "Logged in successfully.",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "Bearer",
    "user": { "id": 6, "email": "student@starclass.edu", "full_name": "Elena Petrova", "role": "student", "status": "active", "student_no": "SC2026001" }
  }
}
```

**Enroll in a course**

```http
POST /api/courses/7/enroll HTTP/1.1
Authorization: Bearer <student-jwt>
```

**Submit an exam**

```http
POST /api/exams/2/submit HTTP/1.1
Authorization: Bearer <student-jwt>
Content-Type: application/json

{
  "answers": [
    { "question_id": 1, "answer": "A" },
    { "question_id": 7, "answer": ["A", "B", "C"] },
    { "question_id": 8, "answer": "A circular queue wraps pointers around to reuse freed slots." },
    { "question_id": 10, "answer": "false" }
  ],
  "tab_switch_count": 1
}
```

```json
HTTP/1.1 200 OK
{
  "code": 0, "message": "Exam submitted successfully.",
  "data": {
    "id": 50, "status": "submitted", "results_released": false,
    "score": null, "objective_score": null, "subjective_score": null,
    "percentage": null, "pass_score": 70, "passed": null,
    "needs_manual_grading": true, "tab_switch_count": 1, "answers": []
  }
}
```

> CS201 Midterm is seeded with `results_released=false`: the student response confirms the submission but masks scores and answer rows until the teacher releases results. The owning teacher sees `objective_score: 35` immediately in the monitoring/grading views.

**Autosave in-progress answers and poll attempt state**

```http
PUT /api/exams/2/autosave HTTP/1.1
Authorization: Bearer <student-jwt>
Content-Type: application/json

{
  "answers": [
    { "question_id": 1, "answer": "A" },
    { "question_id": 8, "answer": "Draft: a circular queue reuses freed front slots." }
  ],
  "tab_switch_count": 1
}
```

```json
HTTP/1.1 200 OK
{ "code": 0, "message": "Draft answers saved.", "data": { "saved_count": 2, "saved_at": "2026-12-23T08:15:02Z", "tab_switch_count": 1 } }
```

`GET /api/exams/2/attempt-state` returns `{ attempt: { id, status, expires_at, submitted_at, tab_switch_count }, server_now, saved_count }`. `POST /api/exams/2/start` while in progress also returns `saved_answers: { "<question_id>": "<answer>" }` so a resumed attempt (even on another device) restores autosaved work.

**Teacher extends an attempt, force-submits, or releases results**

```http
POST /api/attempts/50/extend   { "minutes": 5 }            → 200 { attempt, added_minutes: 5, expires_at }
POST /api/attempts/50/force-submit                           → 200 attempt detail (status submitted/graded)
POST /api/exams/2/release-results { "released": true }       → 200 updated exam with results_released: true
```

All three require the owning teacher or an administrator (403 otherwise); extend/force-submit return 409 when the attempt is not `in_progress`; releasing with a non-boolean value returns 400 and each action writes an audit log entry.

**Live participant state and host moderation**

```http
PUT /api/live-sessions/10/me/state HTTP/1.1
Authorization: Bearer <student-jwt>
Content-Type: application/json

{ "is_muted": true, "is_video_on": false, "hand_raised": true }
```

```json
HTTP/1.1 200 OK
{ "code": 0, "message": "Audio/video state updated.",
  "data": { "session_id": 10, "user_id": 7, "is_muted": true, "is_video_on": false, "hand_raised": true, "updated_at": "2026-12-23T08:20:11Z" } }
```

The session detail returned by `GET /api/live-sessions/{id}` includes each participant's `is_muted`, `is_video_on` and `hand_raised`, plus `muted_count`, `camera_off_count` and `hand_raised_count`. The host can call `PUT /api/live-sessions/{id}/participants/{user_id}/state` or `POST /api/live-sessions/{id}/mute-all`; state changes return 409 unless the session is `live`.

**Global search (role-aware)**

```http
GET /api/search?q=Agile HTTP/1.1
Authorization: Bearer <student-jwt>
```

```json
{
  "code": 0, "message": "OK",
  "data": {
    "query": "Agile", "total": 4,
    "groups": [
      { "type": "courses", "label": "Courses", "count": 1, "items": [ { "id": 9, "title": "Software Engineering", "subtitle": "SWE301 · Computer Science · Daniel Chen", "link": "/app/courses/9", "kind": "course" } ] },
      { "type": "exams", "label": "Exams", "count": 2, "items": [ { "id": 19, "title": "Midterm Exam: Software Engineering", "link": "/app/exams", "kind": "exam" } ] },
      { "type": "live_sessions", "label": "Live sessions", "count": 1, "items": [ { "id": 10, "title": "Live Workshop: Agile Requirements & User Stories", "link": "/app/live/10/room", "kind": "live" } ] }
    ]
  }
}
```

Students only receive courses/exams/live sessions in scope (published courses, enrolled exams/live sessions); teachers additionally get their own `questions` group; administrators additionally get `users`. Queries shorter than 2 characters return empty groups with HTTP 200.

**Grade short answers**

```http
PUT /api/attempts/50/grade HTTP/1.1
Authorization: Bearer <teacher-jwt>
Content-Type: application/json

{ "grades": [ { "answer_id": 273, "points_awarded": 9, "teacher_feedback": "Excellent explanation of circular reuse." } ] }
```

---

## 6. Security Design

### 6.1 Authentication flow

1. Client sends `POST /api/auth/login` with email and password.
2. Backend looks up the user, verifies the password with `bcrypt.checkpw`, rejects blocked accounts, and issues `jwt.encode({sub, role, name, iat, exp}, JWT_SECRET_KEY, HS256)`.
3. Frontend stores the token in `localStorage` and attaches `Authorization: Bearer <token>` through the Axios request interceptor.
4. Every protected route runs `login_required(*roles)`: extracts the bearer token, decodes/validates signature & expiry, loads the user, rejects blocked accounts, and checks the role. Ownership checks are then applied in the service layer.
5. On HTTP 401 the Axios response interceptor clears the session and redirects to `/login?expired=1&next=...`; login page shows a session-expired notice.

### 6.2 Password and token safety

- **bcrypt** with a random salt per password (cost 10 default; cost 4 in tests). Hashes are never returned by any serializer; `password_hash` is excluded from API payloads.
- **JWT** payload contains only `sub`, `role`, `name`, `iat`, `exp` — no passwords, emails or secrets. JWTs are signed, not encrypted (header/payload are base64url), so sensitive data is never placed in them.
- Default secrets are development-only values and must be overridden with environment variables in any real deployment (`SECRET_KEY`, `JWT_SECRET_KEY`).

### 6.3 Authorization matrix (enforced in code)

| Area | Enforcement |
|---|---|
| Role restrictions | Blueprint decorators: `@login_required("teacher", "admin")`, `@login_required("student")`, `@login_required("admin")`. |
| Course ownership | `ensure_can_view`, `_is_owner_or_admin`, `ensure_participant` in `course_service.py`. |
| Question ownership | `_ensure_can_manage` + teacher course ownership in `question_service.py`. |
| Exam ownership | `_ensure_exam_manager` + course ownership when creating, plus student enrollment check. |
| Attempt privacy | `get_attempt` allows only the owning student, the exam's teacher or an admin; answer key revealed only if `show_answers` or staff. When `results_released` is false, non-staff serializers omit score, percentage, pass/fail and every answer row (`attempt_my_summary`, `serialize_attempt_summary`, `serialize_attempt_detail`, dashboard results). |
| Teacher exam controls | `extend_attempt`, `force_submit_attempt`, `release_results` call `_ensure_exam_manager` (owning teacher or admin) and audit each action; students/non-owners get 403, non-in-progress attempts get 409. |
| Live session access | `ensure_live_access` (host, admin, or enrolled student) and `_ensure_host` for host controls. `update_my_state` additionally requires the caller to be an enrolled student or the host (administrators are not implicitly participants). |
| Live moderation | `update_participant_state` and `mute_all_participants` require `_ensure_host` and a `live` session; the target must be the host or an enrolled student (404 otherwise). |
| Global search scoping | `SearchService` filters courses by publication/ownership, exams and live sessions by enrolled course ids for students, question bank by `teacher_id` for teachers, and only exposes the user directory to admins. Draft courses never appear for students. |
| Admin self-protection | Cannot change own role/status or delete self; at least one active admin must remain; teachers with courses cannot be deleted. |
| Draft content | Students cannot see draft courses or draft exams; non-owners cannot see unpublished courses. |

### 6.4 Other safeguards

- **ORM-only SQL:** all queries use SQLAlchemy expression language/ORM, preventing SQL injection; all values bound as parameters.
- **Input validation:** central validators (`utils.py`) for email regex, password length/72-byte bcrypt limit, enum choices, ISO dates, integer ranges, URL scheme, max text lengths; unknown or malformed JSON returns 400.
- **CORS:** Flask-CORS restricted to configured origins (default `http://localhost:5173`, `http://127.0.0.1:5173`, preview ports 4173); only `Authorization` and `Content-Type` headers allowed.
- **XSS:** React escapes all rendered strings by default; no `dangerouslySetInnerHTML` is used. Resource URLs are validated to start with `http://` or `https://`.
- **Integrity signals:** tab switches during an exam are counted client-side and stored with the attempt; beforeunload warning prevents accidental exit; in-progress answers autosave to the server (debounced) with local storage as fallback, and the timer follows the server-adjusted deadline plus teacher extensions.
- **Audit trail:** admin/user/course/question/exam/live/grading actions write to `audit_logs`, including `exam.results_released`, `exam.results_withheld`, `attempt.extended`, `attempt.force_submitted`, `live.participant_updated`, `live.muted_all`, visible on the Reports page.
- **Masking is server-side:** hiding results or search groups in the UI is never the security boundary — the serializers and service queries enforce it.
- **Known limitations (honest):** JWT is stored in `localStorage` (acceptable for this course project; httpOnly cookies + CSRF tokens are the production hardening path); stateless logout cannot revoke a token before expiry unless a denylist is added; live sessions use polling rather than WebSocket/WebRTC and screen sharing is simulated; no rate limiting.

---

## 7. Frontend Design

### 7.1 Frontend architecture

```
src/
├── main.jsx                 # ConfigProvider theme, AntD App, BrowserRouter, AuthProvider
├── App.jsx                  # Route table, ProtectedRoute guards, FeedbackBridge, ScrollToTop
├── api/client.js            # Axios instance, JWT request interceptor, response/401 interceptor
├── context/AuthContext.jsx  # session state, login/register/logout, /auth/me restore
├── components/              # AppLayout, GlobalSearch, AuthShell, Brand, AvatarBadge, CourseCover, QuestionAnswerInput,
│                            # ProtectedRoute, StatCard, PageHeader, StatusTags, Feedback states
├── pages/                   # 24 page modules (see §7.2)
├── utils/                   # format.js (dayjs, labels, colours), feedback.js (AntD message/modal bridge)
└── styles/                  # base.css, landing.css, shell.css, academics.css, exam.css, live.css
```

- **Reusable components with clear props:** `StatCard`, `CourseCover`, `AvatarBadge`, `QuestionAnswerInput`, `StatusTags` (pills), `Feedback` (`LoadingBlock`, `EmptyState`, `ErrorState`), `AppLayout`, `GlobalSearch`, `ProtectedRoute`.
- **One-way data flow:** each page owns its state, fetches with `useEffect` + `useCallback`, and renders loading / error / empty / success states. Auth state is the only global store (Context).
- **Timed polling loops (cleaned up on unmount):** live messages every 2.2 s, live session/participant state every 3 s, teacher exam-attempt monitor every 6 s while published, student attempt-state every 6 s while an attempt is in progress, autosave debounce 1.1 s, search debounce 0.26 s.
- **Routing guards:** `ProtectedRoute({roles})` redirects unauthenticated users to `/login?next=...` and wrong-role users to `/app/forbidden` (403 page). Focused routes (`/app/exams/:id/take`, `/app/live/:id/room`) render outside the sidebar shell.
- **API integration:** `client.js` centralises base URL, token header, envelope unwrapping, human-friendly errors (timeout, network failure, server message) and 401 redirect.
- **Theme:** Ant Design tokens (primary `#5B4BFF`, 10–16 px radii, Inter/Segoe UI stack, 40 px control height) extended with custom CSS: gradient banners, course covers, pills, chat bubbles, wireframe-matching layouts.
- **Responsive:** CSS grid/flex breakpoints at 1400, 1250, 1100, 992, 768 and 640 px; sidebar becomes a drawer under 992 px; exam layout stacks; landing and auth pages collapse to single-column.
- **UX feedback:** form validation rules before submit; disabled/loading submit buttons; confirmation dialogs for destructive actions; toast notifications via context-aware `App.useApp()` bridge; empty states always offer a next action.

### 7.2 Page and route map

| Route | Page module | Access | Purpose |
|---|---|---|---|
| `/` | `LandingPage` | Public (redirects logged-in users) | Marketing landing with live stats, features, featured courses, role cards, how-it-works, CTA |
| `/login`, `/register` | `LoginPage`, `RegisterPage` | Public | Split auth screens with demo quick-fill and role picker |
| `/app/dashboard` | `DashboardPage` (Student/Teacher/Admin) | All logged-in | Role-specific dashboard |
| `/app/courses` | `CourseCatalog` | Student | Published courses, search, category filter, pagination, enroll action |
| `/app/my-courses` | `MyCourses` | Student | Enrolled courses with exam progress |
| `/app/courses/:id` | `CourseDetailPage` | All logged-in (visibility rules) | Tabs: Overview, Chapters (notes + downloadable **PPTX** slide deck per chapter), Announcements, Exams, Live Sessions, Discussions |
| `/app/exams` | `ExamCenterPage` | Student | Exam cards by phase (Open now / Upcoming / Ended) with search/filter; shows scores once released and a locked "results withheld" state otherwise |
| `/app/exams/:id/take` | `TakeExamPage` | Student | Focused timed exam (countdown, navigator, flagging, server autosave status, integrity warnings, teacher-extension & force-submit polling, submit modal) |
| `/app/results` | `ResultsPage` | Student | My results list with summary stats and filters; withheld rows show a lock badge and "Awaiting teacher release" |
| `/app/results/:attemptId` | `AttemptResultPage` | Owner / teacher / admin | Result hero, score breakdown, per-question review and feedback; a locked submission-status view for students while results are withheld |
| `/app/live` | `LiveListPage` | Student | Live session cards with tabs, search, course filter |
| `/app/live/:id/room` | `LiveRoomPage` | Host/admin/enrolled student | Waiting room, live stage with real mic/camera/hand controls, state chips, chat/Q&A/People tabs (badges + host moderation, Mute all) |
| `/app/manage/courses` | `ManageCoursesPage` | Teacher/Admin | Course table + create/edit modal + delete |
| `/app/manage/courses/:id` | `ManageCoursePage` | Owner/Admin | Chapters (with PPT material links), announcements, enrolled students, discussion moderation |
| `/app/questions` | `QuestionBankPage` | Teacher/Admin | Question table, filters, dynamic option editor drawer |
| `/app/manage/exams` | `ManageExamsPage` | Teacher/Admin | Exam table, create/edit modal, publish/close/reopen, delete |
| `/app/manage/exams/:id` | `ExamBuilderPage` | Owner/Admin | Question list (points, reorder, remove) + bank picker + publish/close + **Release / Withhold results** toggle |
| `/app/manage/exams/:id/attempts` | `ExamAttemptsPage` | Owner/Admin | Auto-refreshing (6 s) analytics cards, release strip + toggle, attempts table with in-progress progress and Extend +5 min / Force submit actions, grading drawer |
| `/app/manage/live` | `ManageLivePage` | Teacher/Admin | Live session scheduling/edit, start/enter/end/delete |
| `/app/admin/users` | `AdminUsersPage` | Admin | User directory, create/edit modal, block/unblock, delete |
| `/app/admin/reports` | `AdminReportsPage` | Admin | Performance charts, course table, top students, audit log, CSV export |
| `/app/notifications` | `NotificationsPage` | All logged-in | Role-aware grouped notification feed |
| `/app/profile` | `ProfilePage` | All logged-in | Profile card, personal info form, avatar colour picker, password change |
| `/app/forbidden`, `*` | `ErrorPages` | — | 403 and 404 pages |

### 7.3 Screen flow

![StarClass User Flow](diagrams/user-flow.png)

*Figure 7.1 — User flow across the Student, Teacher and Administrator workspaces.*

### 7.4 UI wireframes

![StarClass UI Wireframes](diagrams/wireframes.png)

*Figure 7.2 — Wireframes for six key screens. The wireframe set exceeds the minimum of five screens: Login/Register, Student Dashboard, Course Detail, Exam Delivery, Live Classroom and Teacher Question Bank/Grading; the flow connects Login → Dashboard → Catalog/Course Detail → Exam Delivery → Result → Live Classroom.*

---

## 8. Key Design Decisions and Trade-offs

| Trade-off | Chosen approach | Alternative considered | Why |
|---|---|---|---|
| Live classroom richness vs. infrastructure | Real chat/Q&A polling (2.2 s) + real synchronised mic/camera/hand state (3 s polling, host moderation); screen sharing is simulated | WebRTC video streaming | No external media server; deterministic on localhost; controls and moderation are genuinely persisted and synchronised while media streaming stays out of scope. |
| Teacher-controlled assessment vs. student immediacy | New exams default to `results_released=false`; teachers monitor autosaved progress, can extend/force-submit, and explicitly release results | Reveal scores immediately on submit | Gives the instructor control over timing and review quality; the locked page still confirms the submission and the teacher sees scores instantly. |
| Exam modification safety vs. teacher flexibility | Lock exam settings/questions once an attempt exists; allow stem/option edits to used questions but block type change/delete | Allow all edits anytime | Prevents corrupting in-progress attempts and historical totals. |
| Live state storage | `live_participant_states` rows (session+user) | JSON blob on `live_sessions` / in-memory map | Relational 1NF, survives restarts, cascades with session/user, supports per-participant and bulk host updates. |
| Global search | Grouped `LIKE` queries scoped by role in `SearchService` | External search engine / client-side filtering | No extra infrastructure; security enforced server-side; can move to FTS later. |
| Course PPT materials | One generated 5-slide PPTX per chapter in `frontend/public/course_materials/`, referenced by `chapters.material_file` | Database BLOB / external object storage | Static delivery by the web tier, simple download links on phone/laptop, zero storage load on SQLite; regenerate with `scripts/generate_course_materials.py`. |
| Phone/laptop access | Bind both servers to `0.0.0.0`, derive API host from page hostname, LAN CORS regex | Hard-coded `127.0.0.1` + tunnel only | Works on classroom Wi-Fi with no extra service; still restricts CORS to private LAN/localhost origins. |
| Question options storage | Separate `question_options` rows | JSON column | 1NF compliance, enforceable unique key, easy grading. |
| Manual grading correctness | Require every short-answer row in one atomic request | Grade one answer at a time | Avoids half-graded attempts; simpler status semantics (`submitted → graded`). |
| Database | SQLite for demo, MySQL DDL provided | MySQL/PostgreSQL only | Zero setup for live defense; FK enforcement enabled; SQLAlchemy keeps migration path simple. |
| JWT storage | `localStorage` + Axios interceptor | httpOnly cookie + CSRF | Simpler SPA auth for course scope; trade-off documented. |
| Charts | Recharts | Ant Design Charts / Chart.js | Small bundle, React-friendly, already in Ant Design ecosystem. |

---

## 9. Assets and Traceability

| Design artefact | Location |
|---|---|
| Architecture diagram (SVG/PNG) | `docs/diagrams/architecture.svg` / `.png` |
| Use case diagram | `docs/diagrams/use-case.svg` / `.png` |
| ER diagram | `docs/diagrams/er-diagram.svg` / `.png` |
| User flow | `docs/diagrams/user-flow.svg` / `.png` |
| Wireframes (6 core screens + new feature screens in gallery) | `docs/diagrams/wireframes.svg` / `.png` |
| SQLite schema | `database/schema.sql` (17 tables) |
| MySQL schema | `database/schema_mysql.sql` |
| OpenAPI 3.0 contract (57 paths, 79 operations) | `backend/starclass/openapi.yaml` (+ Swagger UI `/api/docs/`) |
| Postman collection (88 requests, 7 folders) | `docs/api/StarClass.postman_collection.json` |
| Implementation screenshots (62 PNG incl. course PPTs, new teacher & fresh student) | `docs/screenshots/` |
| Test evidence (72 pytest + 21 Playwright E2E + CSV export) | `docs/test-evidence/` and D-3 |
| Course slide decks (56 PPTX lecture packs) | `frontend/public/course_materials/` served at `/course_materials/` |
| Extra presentation assets (phase report + 10-min deck + speaking script PDF) | `docs/Project_Phase_Report.pptx`, `docs/10min_Representation.pptx`, `docs/pdf/10min_Speaking_Script_and_QA.pdf` |
| Final expanded project report + GitHub guide + CI | `docs/Project_Report.md` + PDF, `docs/GitHub_Repository_Guide.md`, `.github/workflows/ci.yml`, `docs/test-evidence/git_contribution_summary.txt` |

*End of D-2 System Design & Development Report — StarClass v1.3 · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan*

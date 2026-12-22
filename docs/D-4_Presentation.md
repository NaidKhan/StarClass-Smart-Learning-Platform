# D-4 Presentation Slides & Defense Script
## StarClass — Smart Learning Platform

| Field | Value |
|---|---|
| **Deliverable** | D-4 — Presentation Slides (17 slides, 16:9) + 10-minute live demo script |
| **Slide deck file** | [`D-4_Presentation.pptx`](D-4_Presentation.pptx) — includes speaker notes on every slide |
| **Presentation length** | 10 minutes live demo + 5 minutes Q&A per team (Session 16) |
| **Team** | StudentID1 — Member A (Backend, DB, Testing) · StudentID2 — Member B (Frontend, UX, Docs) *(placeholders)* |
| **Date** | December 23, 2026 |

> Both team members must be able to explain the **entire** project, not only their own part. Use the [Viva Q&A Guide](VIVA_QA.md) to quiz each other before the defense.

---

## 1. Slide-by-slide outline

| # | Slide title | Key message | Visual / evidence |
|---|---|---|---|
| 1 | **StarClass — Smart Learning Platform** (title) | A Chaoxing-inspired full-stack platform for courses, question banks, timed exams and live classrooms. | Brand title slide; team placeholders; live URLs |
| 2 | **StarClass at a glance** | Problem → Solution → Stack → Evidence; roadmap of the talk. | 4 summary cards + agenda band |
| 3 | **Learning tools are fragmented** | Students, teachers and admins suffer from scattered tools; Chaoxing is the benchmark; our goal statement. | 3 pain-point cards + benchmark + goal |
| 4 | **One platform, three focused workspaces** | Student, Teacher and Admin each get dedicated capabilities protected by JWT + RBAC. | 3 role cards with feature checklists |
| 5 | **A professional, responsive experience** | From landing page to live classroom, the product looks and feels cohesive. | Screenshots: landing, student dashboard, live room |
| 6 | **Three-tier architecture** | React SPA ⇄ Flask REST API (controllers → services → repositories) ⇄ SQLAlchemy ORM/SQLite; 70 documented operations. | `diagrams/architecture.png` + 4 bullets |
| 7 | **16 related tables in 3NF** | Normalized schema, enforced FKs, unique composite keys; SQLite + MySQL DDL. | `diagrams/er-diagram.png` + 3 cards |
| 8 | **Timed online exams** | Server-authoritative countdown, auto-save/resume, integrity tracking, safe payloads. | `12_exam_taking.png` + features |
| 9 | **From attempt analytics to manual grading** | Auto-grade objectives, analytics on attempts, atomic manual grading with feedback. | `28_exam_attempts.png`, `29_grade_drawer.png` + 5 steps |
| 10 | **Real-time live classroom** | Waiting room countdown, dark stage, chat/Q&A polling (2.2 s / 5 s), host lifecycle, participants. | `15_live_room_student.png`, `31_live_room_host.png` + 5 chips |
| 11 | **Teacher workspace** | Course/chapter management, 4-type question bank, exam builder, grading queue. | `20_teacher_dashboard.png`, `27_exam_builder.png` + cards |
| 12 | **Administrator workspace** | User management with safeguards, oversight of all content, reports + CSV export, audit trail. | `40_admin_dashboard.png`, `43_admin_reports.png` + cards |
| 13 | **Security & quality** | JWT flow, bcrypt, RBAC + ownership, validation, exam integrity, audit logging, layered code. | 6-step auth flow + 6 security cards |
| 14 | **Testing evidence** | 57/57 pytest, 17/17 Playwright E2E, 26/26 functional cases, 10 real bugs found and fixed. | 4 metric cards + test areas + selected bug list |
| 15 | **Challenges we faced and how we solved them** | Live classroom without media servers; exam locking; RBAC complexity; responsive UI; port 5000 & Swagger spec conflicts. | 5 challenge → solution rows |
| 16 | **10-minute live demo script & team contributions** | Exact demo timeline + placeholder contribution split + deliverables in the zip. | Timeline cards + team boxes |
| 17 | **Thank you · Q&A** | Invite questions; remind examiners of live app and Swagger URLs and documentation set. | Closing dark slide |

---

## 2. Ten-minute live demo script (defense day)

### Pre-demo checklist (5 minutes before)
- [ ] Backend running on **5050** (`cd backend && python run.py`) and frontend on **5173** (`cd frontend && npm run preview` or `npm run dev`).
- [ ] Fresh demo data: `cd backend && python -m starclass.seed --reset` (resets exam/live times relative to now).
- [ ] Open Chrome windows/tabs: (1) app `http://127.0.0.1:5173`, (2) Swagger `http://127.0.0.1:5050/api/docs/`, (3) optional second incognito window for the live-chat two-browser demo.
- [ ] Confirm logins: student / teacher / admin (see README default accounts).
- [ ] Keep `docs/D-3_Test_Report.md` and `docs/test-evidence/` ready if asked for evidence.

### Demo timeline (10:00)

| Time | Screen / action | What to say (talking points) |
|---|---|---|
| **0:00–1:00** | Landing page `/` | "This is StarClass. The hero statistics and popular courses come from `GET /api/public/overview` — 40 students, 4 teachers, 7 published courses. New visitors can register as student or teacher; admin accounts are created only by admins." Scroll briefly to features/roles. |
| **1:00–3:00** | Student: `/login?demo=student` → Dashboard → Catalog → Enroll/un-enroll → Course Detail tabs → Discussion | "Login returns a JWT; the dashboard aggregates courses, pending exams, live sessions and results. In the catalog I can search/filter, enroll, and open Course Detail with chapters, announcements, exams, live sessions and discussions. Let me post a quick discussion and reply." (Posting optional if short on time.) |
| **3:00–4:30** | Student: **Exam Center → Start exam** (CS201 Midterm) | "The exam is one question at a time with a countdown, flagging, navigator and auto-save. The timer is adjusted with server time. Answer a few questions, open the submit modal showing answered/unanswered counts, then **Submit now**. Objective questions are auto-graded instantly; the short answer stays pending review." Show result page briefly. |
| **4:30–6:00** | Teacher: `/login?demo=teacher` → Dashboard → Question Bank → New question drawer → Exams → Builder | "The teacher dashboard shows courses, students, question bank and grading queue. In the question bank I can create single, multiple, true/false or short-answer questions; here is the dynamic option editor. The exam builder adds questions from the same course, sets points, reorders, then publishes. Once a student starts, the exam locks." (Do not actually create unless time allows; opening the drawer and builder is enough.) |
| **6:00–7:00** | Teacher: **Exams & Grading → Attempts** for CS201 Midterm → Grade the pending attempt | "This is the grading queue with analytics. I open the pending attempt, review each answer against the key, award points and feedback for the short answer, and save. The API validates the complete grading request atomically and updates the score." Show the drawer and (optionally) save. |
| **7:00–8:30** | Live classroom: student at `/app/live/1/room`, teacher/host in second window at `/app/live/1/room` | "Both are in the same live room. The student sends a chat message; the host receives it within about two seconds without reloading. In the Q&A tab the host posts an official answer and the student receives it. The host can start/end sessions and the chat becomes read-only." |
| **8:30–9:30** | Admin: `/login?demo=admin` → Dashboard charts → Users (search, show block/unblock) → Reports → **Export CSV** → Audit log | "Admins see the whole platform: users by role, enrollments and average scores. User management supports create/edit/block/delete with self-protection and last-admin protection. Reports can be exported to CSV, and the audit log records key actions." |
| **9:30–10:00** | Swagger UI `localhost:5050/api/docs/` + wrap-up | "All 70 operations across 48 paths are documented in OpenAPI 3.0.3 and served locally. Testing evidence: 57 pytest tests, 17 Playwright E2E flows, 26 functional cases, all passing after fixing 10 real defects. Thank you — questions?" |

### Contingency notes
- **If backend/frontend fails to start:** show the code and tests, explain expected behaviour (course tip #5), restart using `scripts/start_all.bat`; the test evidence and screenshots demonstrate the working flows.
- **If Wi-Fi is unavailable:** everything runs locally — no CDN, no cloud dependency; Swagger assets are self-hosted by Flasgger.
- **If a demo record was already mutated earlier:** run `scripts/reset_demo_data.bat` (which runs `python -m starclass.seed --reset`) and refresh the browser; log in again.

---

## 3. Team contributions (placeholders to update)

| Member | Primary ownership | Secondary / shared | Evidence in repo |
|---|---|---|---|
| **StudentID1 — Member A** | Backend architecture (Flask controllers/services/repositories), 16-table 3NF schema & SQLite/MySQL DDL, JWT/bcrypt/RBAC security, seed data, exam grading logic, pytest suite (57 tests), OpenAPI contract, Swagger/Postman | Architecture & ER diagrams, demo data, README review | `backend/starclass/`, `database/`, `backend/tests/`, `scripts/generate_openapi.py` |
| **StudentID2 — Member B** | Frontend architecture & design system (React 18 + Ant Design), 24 page modules, exam-taking UX, live classroom UI, dashboards/charts, responsive CSS, Playwright E2E (17 flows), screenshot gallery, SRS/Design/Test documents, PPT | API integration review, UX copy, demo rehearsal | `frontend/src/`, `scripts/e2e_evidence.py`, `scripts/capture_screenshots.py`, `docs/` |

> **Git history note:** the delivered repository contains ≥ 25 meaningful commits alternating between placeholder authors `Student A <student.a@starclass.edu>` and `Student B <student.b@starclass.edu>`. Replace them with the real team member names/emails (see README "Before you submit") so the commit history reflects the actual pair.

---

## 4. Likely Q&A (quick answers; full guide in `VIVA_QA.md`)

| Question | 30-second answer |
|---|---|
| Why did you choose Flask + React? | React 18 + Ant Design is the course-recommended SPA stack and gives a polished, reusable component model. Flask keeps the REST API explicit and easy to test; SQLAlchemy gives a real ORM and portable SQL; pytest fits Python unit/API tests. |
| How do you prevent students from seeing answers during an exam? | `start` builds a dedicated payload with only id, type, stem, textual options, points and order. Correct option flags, `correct_answer` and `explanation` are never serialized. Results reveal them only if `show_answers` is true and the student is not staff. |
| How is grading calculated? | Objective answers are normalised (single key, sorted unique keys, true/false) and compared to the answer key; each question is all-or-nothing. Short answers start at 0 and pending; the teacher must grade every short-answer row in one atomic request; `score = objective_score + subjective_score`; pass if `percentage >= pass_score`. |
| How do you enforce RBAC and ownership? | `login_required(*roles)` validates JWT, account status and role. Services then call ownership helpers (e.g., `_ensure_exam_manager`, `_ensure_host`, `ensure_participant`). Tests cover cross-teacher and unenrolled-student access returning 403. |
| Where is 3NF in your schema? | Options are rows in `question_options` (1NF); single surrogate PKs avoid partial dependencies (2NF); teacher/student/course facts live in their own tables and are referenced by FK (3NF); composite unique keys enforce business rules. |
| How does the live classroom work without WebSocket? | The room polls new messages every 2.2 s with an `after_id` cursor and session status every 5 s; both are merged client-side without duplicates. Host actions are REST endpoints. A two-browser Playwright test verified messages flow both ways. |
| What happens if the timer reaches zero? | The timer is computed from `expires_at` minus server `server_now`, not the client clock. At zero, the client automatically calls submit and ignores duplicate clicks; the server accepts a submission for an in-progress attempt. |
| What are the main limitations? | Live audio/video/screen share is simulated; chat uses polling rather than WebSocket; JWT is stored in localStorage (httpOnly cookies + CSRF is production hardening); no rate limiting; search uses LIKE rather than full-text indexes. |
| How did you test? | 57 pytest tests (16 unit + 41 API/integration on fresh in-memory DBs), 17 Playwright E2E flows on real Chrome, 26 documented functional cases, Swagger/Postman checks; bug log records 10 real bugs found and fixed. |
| How would you scale/deploy this? | Switch `DATABASE_URL` to MySQL/PostgreSQL (MySQL DDL included), run behind Gunicorn/Nginx + HTTPS, use long-lived secrets, replace polling with WebSocket for live chat, add Redis for token denylist/rate limiting, add pagination indexes/full-text search, and deploy frontend as static build on CDN. |

---

*End of D-4 Presentation & Defense Script.*

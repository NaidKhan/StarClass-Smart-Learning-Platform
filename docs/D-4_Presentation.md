# D-4 Presentation Slides & Defense Script
## StarClass — Smart Learning Platform (v1.3)

| Field | Value |
|---|---|
| **Deliverable** | D-4 — Presentation Slides (19 slides, 16:9) + 10-minute live demo script |
| **Extra decks, reports & guide** | `docs/10min_Representation.pptx` (bright 13-slide, 10-min best deck) · `docs/Project_Phase_Report.pptx` (bright 15-slide Phase 1→5 report) · `docs/Project_Report.md` + PDF (expanded final report) · `docs/pdf/10min_Speaking_Script_and_QA.pdf` |
| **Slide deck file** | [`D-4_Presentation.pptx`](D-4_Presentation.pptx) — includes speaker notes on every slide |
| **Presentation length** | 10 minutes live demo + 5 minutes Q&A per team (Session 16) |
| **Team** | **Team Leader: Khattak Naid Khan (202353080141)** · Team Members: **Mubashir Ali (202353080133)**, **Musab Khan (202353080123)**, **Shah Daud (202353080169)** |
| **GitHub** | [github.com/NaidKhan](https://github.com/NaidKhan) · Repository [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) |
| **Date** | December 23, 2026 |

> All four team members must be able to explain the **entire** project, not only their own part. Use the [Viva Q&A Guide](VIVA_QA.md) to quiz each other before the defense.

---

## 1. Slide-by-slide outline

| # | Slide title | Key message | Visual / evidence |
|---|---|---|---|
| 1 | **StarClass — Smart Learning Platform** (title) | A Chaoxing-inspired full-stack platform for courses, question banks, teacher-controlled timed exams, synchronised live classrooms and global search. | Bright brand title slide; four team names/IDs; GitHub; live URLs |
| 2 | **StarClass at a glance** | Problem → Solution → Stack → Evidence; roadmap of the talk. | 4 summary cards + agenda band |
| 3 | **Learning tools are fragmented** | Students, teachers and admins suffer from scattered tools; Chaoxing is the benchmark; our goal statement. | 3 pain-point cards + benchmark + goal |
| 4 | **One platform, three focused workspaces** | Student, Teacher and Admin capabilities protected by JWT + RBAC, including release-controlled results, live moderation and global search. | 3 role cards with feature checklists |
| 5 | **A professional, responsive experience** | From landing page to live classroom, the product looks and feels cohesive. | Screenshots: landing, student dashboard, live room; new seed counters |
| 6 | **Three-tier architecture** | React SPA ⇄ Flask REST API (controllers → services → repositories) ⇄ SQLAlchemy ORM/SQLite; 79 documented operations across 57 paths, 17 tables. | `diagrams/architecture.png` + 4 bullets |
| 7 | **17 related tables in 3NF** | Normalized schema, enforced FKs, unique composite keys; new `live_participant_states` and `exams.results_released`; SQLite + MySQL DDL. | `diagrams/er-diagram.png` + 3 cards |
| 8 | **Timed online exams** | Server-authoritative countdown, local + server autosave/resume, attempt-state re-sync, integrity tracking, safe payloads, withheld-by-default results. | `12_exam_taking.png` + features |
| 9 | **From attempt analytics to manual grading** | Autosave → auto-grade objectives → analytics → live controls → atomic manual grading → release results. | `28_exam_attempts.png`, `29_grade_drawer.png` + 5 steps |
| 10 | **Teacher-controlled exams (new)** | Monitor live attempts (6 s refresh, progress sorted first), extend +5 min, force-submit, release/withhold results with locked student view. | `28b_exam_attempts_monitor.png`, `50_result_withheld.png` + 4 cards |
| 11 | **Five new courses & global search (new)** | SWE301, DL310, CS101, DB230, CYB220 complete with materials, questions, Midterm & Final; header search returns role-scoped grouped results. | `05_course_catalog.png`, `48_global_search_student.png` + course chips + scope cards |
| 12 | **Real-time live classroom** | Chat/Q&A polling (2.2 s), synchronised mic/camera/hand state (3 s), host moderation + Mute all, lifecycle; screen share simulated. | `15d_live_room_controls.png`, `31b_live_room_host_people.png` + 5 chips |
| 13 | **Teacher workspace** | Daniel owns 3 courses; new teacher Alex Morgan owns CS305 + DB230 (14 questions, 5 exams, 21 students, upcoming live clinic); PPT downloads; release toggle. | `20_teacher_dashboard.png`, `27_exam_builder.png` + cards |
| 14 | **Administrator workspace** | 47 accounts (6 teachers), 13 courses, 29 exams / 85 questions, 219 enrolments, 56 chapter PPT decks; safeguards, reports + 14-row CSV export, audit trail including release/extend/moderation. | `40_admin_dashboard.png`, `43_admin_reports.png` + cards |
| 15 | **Security & quality** | JWT flow, bcrypt, RBAC + ownership, withheld-result masking, live/teacher-control guards, audit logging, layered code (72 tests). | 6-step auth flow + 6 security cards |
| 16 | **Testing evidence** | 72/72 pytest, 21/21 Playwright E2E, 32/32 functional cases, 12 real bugs found and fixed. | 4 metric cards + test areas + selected bug list |
| 17 | **Challenges we faced and how we solved them** | Live state without media servers; teacher controls & monitor ordering (BUG-011); RBAC boundaries (BUG-012); responsive UI; port 5000 & Swagger spec conflicts. | 5 challenge → solution rows |
| 18 | **10-minute live demo script & team contributions** | Exact demo timeline + contributions of Khattak (Leader), Mubashir, Musab and Shah Daud + GitHub repository + deliverables in the zip. | Timeline cards + four team boxes + GitHub link |
| 19 | **Thank you · Q&A** | Invite questions; remind examiners of live app and Swagger URLs and documentation set. | Closing dark slide |

---

## 2. Ten-minute live demo script (defense day)

> **For a pure 10-minute class presentation** (no live demo required), use the bright **13-slide** `docs/10min_Representation.pptx` with the exact words, timing and 8 classmate questions in `docs/pdf/10min_Speaking_Script_and_QA.pdf`. For a phase-by-phase / day-phase walkthrough with team roles and GitHub workflow use the bright **15-slide** `docs/Project_Phase_Report.pptx` and the expanded `docs/Project_Report.md` + PDF.

### Pre-demo checklist (5 minutes before)
- [ ] Backend running on **5050** (`cd backend && python run.py`) and frontend on **5173** (`cd frontend && npm run preview` or `npm run dev`).
- [ ] Fresh demo data: `cd backend && python -m starclass.seed --reset` (resets exam/live times relative to now; 12 published courses, 85 questions, 29 exams, 14 live sessions incl. 3 live now).
- [ ] Open Chrome windows/tabs: (1) app `http://127.0.0.1:5173`, (2) Swagger `http://127.0.0.1:5050/api/docs/`, (3) second incognito window for the live-chat / live-state two-browser demo.
- [ ] Confirm logins: student `student@starclass.edu / Student@123`, **new teacher `alex.morgan@starclass.edu / Teacher@123` (CS305 + DB230)**, teacher `teacher@starclass.edu / Teacher@123` (Daniel — CS201, SWE301, CS499 draft), admin `admin@starclass.edu / Admin@12345`; other teachers `rachel.green@`, `mei.lin@`, `james.wilson@`, `sophia.bennett@` at `Teacher@123`.
- [ ] **Phone / classmate access:** both servers bind `0.0.0.0`; run `ipconfig` for your Wi-Fi IPv4 (demo laptop: `10.0.158.187`) and share `http://<YOUR-IP>:5173`. On the same Wi-Fi any phone/laptop opens the app; API host is derived automatically.
- [ ] Keep `docs/D-3_Test_Report.md` and `docs/test-evidence/` ready if asked for evidence.

### Demo timeline (10:00)

| Time | Screen / action | What to say (talking points) |
|---|---|---|
| **0:00–0:50** | Landing page `/` | "This is StarClass. The hero statistics and popular courses come from `GET /api/public/overview` — 40 students, 6 teachers, 12 published courses, 56 chapter PPT decks and 3 live classes right now. New visitors can register as student or teacher; admin accounts are created only by admins." |
| **0:50–2:20** | Student: `/login?demo=student` → Dashboard → **global search** ("Agile", click the live result or "Database") → Catalog → Enroll/un-enroll → Course Detail tabs → Discussion | "Login returns a JWT; the dashboard aggregates 7 enrolled courses, pending exams, live sessions and results. The header search is role-aware: as a student I see published courses and my enrolled exams/live sessions — no drafts, question bank or users. In the catalog I see the five new courses; my courses include SWE301, DL310 and CS101. Course Detail has chapters, announcements, exams, live sessions and discussions." (Posting a quick discussion is optional.) |
| **2:20–3:40** | Student: **Exam Center → Start exam** (CS201 Midterm) | "One question at a time with a countdown, flagging, navigator and autosave — local plus server-side. The timer is adjusted with server time. Answer a few questions, note the 'Teacher monitor synced' status, open the submit modal and **Submit now**. Objective questions are auto-graded, but this exam has `results_released=false`, so I get a locked page: 'Results withheld by teacher'. My teacher can see the score now, but I cannot — until they release it." |
| **3:40–5:00** | Teacher: `/login?demo=teacher` → Dashboard → Question Bank → New question drawer → Exams → Builder | "Daniel owns 3 courses (CS201, SWE301, CS499 draft), while our new teacher Alex Morgan owns CS305 and DB230 — 14 questions, 5 exams, 21 students and an upcoming live clinic. Every chapter has notes plus a downloadable PPTX deck. The builder adds questions from the same course, sets points, reorders, publishes, and shows Release/Withhold results. Once a student starts, the exam locks." |
| **5:00–6:20** | Teacher: **Exams & Grading → Attempts** for CS201 Midterm → live monitor row → **+5 min** → **Force submit** (if a second student started) → Grade the pending attempt → **Release results** | "Attempts auto-refreshes every 6 s. In-progress attempts are listed first with answered progress, deadline and last activity — I can extend by 5 minutes and the student's timer updates, or force-submit from the autosaved answers. After submission, I open the pending attempt, review each answer against the key, award points and feedback for the short answer, and save atomically. The strip at the top says results are withheld; clicking **Release results** unlocks scores and answer review for students and is recorded in the audit log." |
| **6:20–7:00** | Student: **My Results → View result** (reload) | "Now the student's page shows the graded result — 45/45, 100 %, feedback — because the teacher released results. If the teacher withheld them again, the locked status page would return immediately." |
| **7:00–8:25** | Live classroom: student at `/app/live/1/room`, teacher/host in second window at `/app/live/1/room` | "Both are in the same live room. The student sends a chat message; the host receives it within ~2 seconds without reload. In Q&A the host posts an official answer and the student receives it. New in 1.1/1.2: I click Mute, turn my camera off and Raise hand — the host's People tab shows Muted / Camera off / Hand raised within 3 seconds. The host can mute or disable my camera, click **Mute all**, and I can unmute myself again. Screen sharing is labelled as simulated." |
| **8:25–9:30** | Admin: `/login?demo=admin` → Dashboard charts → header search "Rachel" → Users (search, show block/unblock) → Reports → **Export CSV** → Audit log | "Admins see the whole platform: 47 users (40 students, 6 teachers, 1 admin), 13 courses, 29 exams / 85 questions, 219 enrollments. Search as admin also finds the user directory — here is new teacher Rachel Green. User management supports create/edit/block/delete with self-protection and last-admin protection. Reports export 14 CSV rows for the 13 courses, and the audit log records key actions including release-results and live moderation." |
| **9:30–10:00** | Swagger UI `localhost:5050/api/docs/` + wrap-up | "All 79 operations across 57 paths are documented in OpenAPI 3.0.3 and served locally. Testing evidence: 72 pytest tests, 21 Playwright E2E flows, 32 functional cases, all passing after fixing 12 real defects. Thank you — questions?" |

### Contingency notes
- **If backend/frontend fails to start:** show the code and tests, explain expected behaviour (course tip #5), restart using `scripts/start_all.bat`; the test evidence and screenshots demonstrate the working flows.
- **If Wi-Fi is unavailable:** everything runs locally — no CDN, no cloud dependency; Swagger assets are self-hosted by Flasgger.
- **If a demo record was already mutated earlier:** run `scripts/reset_demo_data.bat` (which runs `python -m starclass.seed --reset`) and refresh the browser; log in again.
- **If time is short:** skip force-submitting the second student's attempt; the monitor row with Extend +5 min and the withheld→release transition already demonstrate the teacher controls. Keep the live state sync (one click each) because it is fast and visual.

---

## 3. Team contributions (confirmed identities)

### 3.1 Team roles

| Member | Role | Primary ownership | Secondary / shared | Evidence in repo |
|---|---|---|---|---|
| **Khattak Naid Khan** (Leader, 202353080141) | Team Leader · Architecture & Backend Lead · Release Manager | Flask architecture, auth/security endpoints, exam engine, admin/audit module, release tags, GitHub remote/CI, PDFs/ZIP and final integration (10 commits in v1.0–v1.2 history) | Architecture/ER diagrams, OpenAPI review, demo coordination, requirement/planning decisions | `backend/starclass/controllers/`, `services/auth_service.py`, `services/exam_service.py`, `services/admin_service.py`, `scripts/`, release tags |
| **Mubashir Ali** (202353080133) | Database & Backend Engineer · QA | 17-table 3NF schema + SQLite/MySQL DDL, models/repositories, seed data, 5 new courses + Alex Morgan, course/question/live/search/teacher-control services, 56 PPT material metadata, 72-test pytest suite (14 commits) | API contract support, schema/PPT validation, bug fixes, reset/material scripts | `backend/starclass/models.py`, `repositories/`, `services/`, `seed.py`, `database/`, `backend/tests/` |
| **Musab Khan** (202353080123) | Frontend & UX Engineer | React 18/Ant Design design system, 24 page modules, landing/auth/dashboards/course/question/exam/live/admin UI, global search, PPT download buttons, phone/LAN API host derivation, 62 screenshots (12 commits) | Production build, responsive checks, fresh-student UX, visual assets and demo rehearsal | `frontend/src/`, `frontend/public/course_materials/`, `scripts/capture_screenshots.py` |
| **Shah Daud** (202353080169) | Documentation, Presentation & QA Engineer | D-1/D-2/D-3/D-4/Viva/Project Report, diagrams, 21-flow Playwright evidence, bug log/coverage traceability, 10-min deck, phase report, speaking script + 8 Q&As, PDFs (17 commits) | Functional case design, documentation proofreading, classmate Q&A preparation, demo script | `docs/`, `scripts/e2e_evidence.py`, `scripts/generate_extra_ppts.py`, `docs/pdf/` |

### 3.2 Day/phase work summary

| Phase / Days | Leader — Khattak Naid Khan | Mubashir Ali | Musab Khan | Shah Daud |
|---|---|---|---|---|
| **Phase 1 · Days 1–2** | Topic/scope, repo setup, plan, permission-matrix review | Data/exam question requirements + test strategy | User journeys, screens, responsive UX requirements | D-1 SRS, use cases, traceability, glossary |
| **Phase 2 · Days 3–5** | Architecture, API contract, JWT/bcrypt/RBAC design | 17-table 3NF ER, DDL, seed & PPT metadata design | Design system, wireframes, page map, Axios/LAN client | D-2 design report, 5 diagrams, API table review |
| **Phase 3A · Days 6–8** | Auth endpoints, exam engine, admin/audit, app integration | Models/repositories, course/question/live/seed services, unit tests | React scaffold, landing/auth, dashboards, main management pages | OpenAPI/Postman, docs alignment, E2E plan |
| **Phase 3B · Days 9–11** | Release/build integration, teacher-control review, GitHub support | Autosave/monitor/extend/force-submit/release, live state/search, new courses + Alex seed, API tests | Global search, autosave/timer, monitor/release, live mic/camera/hand UI, PPT download buttons, LAN client | 21 E2E flows, 62 screenshots, D-3, 10-min/phase/speaking/Viva docs |
| **Phase 4 · Days 12–13** | Test-plan review, bug triage, regression, CI workflow | 72 pytest tests, seed/material checks, backend bug fixes | Responsive/UI QA, fresh-vs-active UX, PPT/LAN verification | 32 functional cases, E2E evidence, bug log, coverage traceability |
| **Phase 5 · Day 14** | GitHub remote/tags/repo guide, PDF/ZIP release, demo coordination | Fresh seed/reset & PPT regeneration verification | Final production build, 56 PPTX & phone/LAN verification, screenshots | README, final PDFs/decks, speaking script, Viva rehearsal, checklist |

### 3.3 GitHub repository & collaboration

- **GitHub profile:** [github.com/NaidKhan](https://github.com/NaidKhan)
- **Repository:** [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) (local remote `origin` configured)
- **History:** all commits use real member identities — Khattak Naid Khan (Leader, 10+), Mubashir Ali (14+), Musab Khan (12+), Shah Daud (17+) before v1.3 release commits. Tags: `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`.
- **CI workflow:** `.github/workflows/ci.yml` — backend pytest (72 tests), frontend Vite build and deliverables/56 PPT sanity check on every push/PR.
- **Evidence & push guide:** `docs/test-evidence/git_contribution_summary.txt`, `docs/GitHub_Repository_Guide.md`, `scripts/push_to_github.bat`.
- **Push command:** `git push -u origin main --tags` from project root after signing in to GitHub (GitHub Desktop, Git Credential Manager or `gh auth login`).

---

## 4. Likely Q&A (quick answers; full guide in `VIVA_QA.md`)

| Question | 30-second answer |
|---|---|
| Why did you choose Flask + React? | React 18 + Ant Design is the course-recommended SPA stack and gives a polished, reusable component model. Flask keeps the REST API explicit and easy to test; SQLAlchemy gives a real ORM and portable SQL; pytest fits Python unit/API tests. |
| How do you prevent students from seeing answers during an exam? | `start` builds a dedicated payload with only id, type, stem, textual options, points and order. Correct option flags, `correct_answer` and `explanation` are never serialized. Results reveal them only if `show_answers` is true, the student is not staff, and the teacher has released results. |
| How does the teacher control exams? | In-progress answers are autosaved server-side. The teacher's attempts page refreshes every 6 s, lists live attempts first with answered progress, and offers +5 min extend and force-submit. Each exam has `results_released` (new exams default false); while false, every student-facing endpoint hides scores, percentages and answers. The owning teacher or an admin can release or withhold at any time; actions are audited. |
| How is grading calculated? | Objective answers are normalised (single key, sorted unique keys, true/false) and compared to the answer key; each question is all-or-nothing. Short answers start at 0 and pending; the teacher must grade every short-answer row in one atomic request; `score = objective_score + subjective_score`; pass if `percentage >= pass_score`. |
| How do you enforce RBAC and ownership? | `login_required(*roles)` validates JWT, account status and role. Services then call ownership helpers (`_ensure_exam_manager`, `_ensure_host`, `ensure_live_access`). Tests cover cross-teacher, unenrolled-student, non-host, non-participant and withheld-result boundaries returning 401/403/404. |
| How does the live classroom work without WebSocket? | Messages poll every 2.2 s with an `after_id` cursor; session status and participant state poll every 3 s; results merge client-side without duplicates. Host moderation and student mic/camera/hand toggles are REST endpoints persisted in `live_participant_states`; only screen sharing is simulated. Two-browser Playwright flows verify chat and state sync. |
| Where is 3NF in your schema? | Options are rows in `question_options` (1NF); single surrogate PKs avoid partial dependencies (2NF); teacher/course/question facts live in their own tables and are referenced by FK (3NF). New live flags depend only on session+user (`live_participant_states`), and `results_released` depends only on the exam. |
| How does global search stay secure? | `SearchService` builds every group from role-scoped repository queries: students get published courses + enrolled exams/live sessions; teachers get only their own content and questions; admins get everything plus users. Draft courses and staff-only groups never enter the response. |
| What happens if the timer reaches zero? | The timer is computed from `expires_at` minus server `server_now`, not the client clock, and is refreshed through `attempt-state` (so teacher extensions update it). At zero, the client auto-submits and ignores duplicate clicks; the server accepts a submission for an in-progress attempt. |
| What are the main limitations? | Real media streaming/screen share is simulated (state is real and synchronised); chat/live state use polling rather than WebSocket; JWT is stored in localStorage (httpOnly cookies + CSRF is production hardening); no rate limiting; search uses LIKE rather than full-text indexes. |
| How did you test? | 72 pytest tests (16 unit + 56 API/integration on fresh in-memory DBs), 21 Playwright E2E flows on real Chrome, 32 documented functional cases, Swagger/Postman checks; bug log records 12 real bugs found and fixed. |
| How would you scale/deploy this? | Switch `DATABASE_URL` to MySQL/PostgreSQL (MySQL DDL included), run behind Gunicorn/Nginx + HTTPS, use long-lived secrets, replace polling with WebSocket for live chat/state, add Redis for token denylist/rate limiting, add full-text indexes for search, and deploy the frontend build on a CDN. |
| How is GitHub used in this project? | The repo is prepared at `github.com/NaidKhan/StarClass-Smart-Learning-Platform` with real authors for the four members, 53+ meaningful commits, release tags `v1.0-test`–`v1.3-test`, `origin` remote, `.github/workflows/ci.yml` running pytest + Vite build, and `docs/GitHub_Repository_Guide.md` with exact push commands. |

---

*End of D-4 Presentation & Defense Script — StarClass v1.3 · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan*

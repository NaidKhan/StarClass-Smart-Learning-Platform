# 10-Minute Representation Guide — StarClass v1.3
## Speaking Script, Demo Logins, Team Roles & 8 Classmate Questions

| Field | Value |
|---|---|
| **Team Leader** | **Khattak Naid Khan — 202353080141** · [github.com/NaidKhan](https://github.com/NaidKhan) |
| **Team Members** | **Mubashir Ali — 202353080133** · **Musab Khan — 202353080123** · **Shah Daud — 202353080169** |
| **Used with** | `docs/10min_Representation.pptx` — **bright, high-contrast 13-slide deck** with speaker notes |
| **Extra decks** | `docs/Project_Phase_Report.pptx` (bright 15-slide Phase 1→5 report) · `docs/D-4_Presentation.pptx` (19-slide detailed deck) |
| **Report** | `docs/Project_Report.md` + `docs/pdf/Project_Report.pdf` (expanded final report) |
| **GitHub repository** | [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) |
| **Version / Date** | v1.3 · December 23, 2026 |

> **How to use:** open `docs/10min_Representation.pptx`, start a phone timer, and follow the slide-by-slide words below. The deck uses bright white/pastel slides with large dark text for projector visibility. **Bold quotations** are the key sentences to say at normal pace.

---

## 1. Before you present — 3-minute checklist

1. **Start the app on your laptop**
   ```bat
   cd backend
   python run.py
   ```
   Second terminal:
   ```bat
   cd frontend
   npm run preview
   ```
2. **Open these tabs**
   - App: `http://127.0.0.1:5173`
   - Swagger UI: `http://127.0.0.1:5050/api/docs/`
   - `docs/pdf/10min_Speaking_Script_and_QA.pdf` (print or phone copy)
3. **Phone / another laptop (same Wi-Fi)**
   - Run `ipconfig` → **Wireless LAN adapter Wi-Fi → IPv4 Address** (demo laptop: `10.0.158.187`).
   - Open `http://<YOUR-LAPTOP-IP>:5173` on the phone/laptop, e.g. **http://10.0.158.187:5173**.
   - Both servers bind `0.0.0.0`; the page automatically calls `http://<YOUR-LAPTOP-IP>:5050/api`.
   - If blocked, allow Python/Node through Windows Firewall or run (Administrator): `netsh advfirewall firewall add rule name="StarClass Demo" dir=in action=allow protocol=TCP localport=5050,5173`.
4. **Demo accounts**
   - **New Teacher — Alex Morgan:** `alex.morgan@starclass.edu` / `Teacher@123` (CS305 + DB230, 21 students, 14 questions, 5 exams, upcoming live clinic)
   - **Teacher — Daniel Chen:** `teacher@starclass.edu` / `Teacher@123` (CS201, SWE301, CS499 draft)
   - **Other teachers:** `mei.lin@`, `james.wilson@`, `sophia.bennett@`, `rachel.green@` all `@starclass.edu` / `Teacher@123`
   - **Active Student — Elena Petrova:** `student@starclass.edu` / `Student@123` (7 enrolled courses, results, attempts, live sessions)
   - **More students (all Student@123):** `liam.zhang@` (Liam Zhang), `aisha.khan@` (Aisha Khan), `noah.williams@` (Noah Williams), `sofia.garcia@` (Sofia Garcia — withheld result demo), `arjun.patel@` (Arjun Patel), `chloe.martin@` (Chloe Martin), `grace.kim@` (Grace Kim)
   - **Admin:** `admin@starclass.edu` / `Admin@12345`
   - **Fresh student:** register at `/register` — intentionally empty dashboard (0 courses, 0 exams, 0 live sessions)
   - Login page also has one-click buttons: **Student**, **Teacher**, **New Teacher · Alex**, **Administrator**.
5. **Presentation split & backup:** see §4 for the suggested four-speaker division and §5 for contingency lines.

---

## 2. 10-minute speaking script (slide by slide)

> Total = 10:00. Times are cumulative. These same notes are inside the PowerPoint speaker-notes box on each slide.

### Slide 1 — Title (0:00 – 0:25)
**Say:** "Good morning everyone. We are **Team StarClass** — **Khattak Naid Khan**, our team leader, and members **Mubashir Ali**, **Musab Khan** and **Shah Daud**. We built **StarClass**, a smart learning platform inspired by Chaoxing, available at our GitHub account **github.com/NaidKhan**."

### Slide 2 — Problem & solution (0:25 – 1:10)
**Say:** "Learning tools are scattered: students juggle materials, quizzes and live classes; teachers rebuild assessments and cannot supervise live exams; administrators lack one auditable view. **Our solution is one role-based platform with three workspaces** — student, teacher and administrator — with 13 courses, lecture PPTs, question banks, timed exams, live classrooms and **three standout features:** teacher-controlled exams, synchronised live audio/video/hand state, and role-aware global search."

### Slide 3 — Project at a glance (1:10 – 1:45)
**Say:** "By the numbers: **13 courses** including five complete new courses; **47 seeded accounts** with six teachers; **85 questions and 29 exams**; **56 downloadable chapter PPT decks**; **17 database tables**; **79 documented API operations**; **72 pytest tests**, **21 Playwright E2E flows**, **32 functional cases** and **12 real bugs found and fixed**. Every deliverable is complete from D-1 to D-5."

### Slide 4 — Team roles & day/phase contributions (1:45 – 2:35)
**Say:** "We worked in five phases over 14 days. As **team leader**, I handled architecture, backend security/auth, exam engine, release engineering, GitHub and CI. **Mubashir** designed the 17-table database, built backend services and seed data, and wrote the 72-test pytest suite. **Musab** built the React frontend, 24 pages, exam and live controls, PPT download UI and responsive phone access. **Shah Daud** produced all reports, diagrams, E2E evidence, presentation decks and the speaking guide. All four of us contributed in requirements, design, implementation, testing and deployment — recorded in Git history."

### Slide 5 — Three-tier architecture (2:35 – 3:20)
**Say:** "The architecture has three clean tiers. **React 18 + Ant Design + Axios** on the frontend; **Flask REST API** with controllers, services and repositories on the backend; and **SQLAlchemy ORM over SQLite** with MySQL DDL included. JWT auth and role-based access control protect every protected endpoint. Swagger UI documents 79 operations across 57 paths."

### Slide 6 — Database design (3:20 – 3:55)
**Say:** "The database has **17 related tables in third normal form**. Question options are rows; enrollments resolve students and courses; exam questions hold per-exam points. Our later releases added `live_participant_states` for mic/camera/hand flags, `exams.results_released` to gate scores, and `chapters.material_file / material_title` for downloadable PPT decks. Foreign keys are enforced."

### Slide 7 — Student experience, new courses & PPT materials (3:55 – 4:55)
**Say:** "Students browse 12 published courses including five new ones: Software Engineering, Deep Learning, Intro to Computer Science, Database Systems and Cybersecurity Fundamentals. **Every chapter now has notes, curated links and a real 5-slide PPTX lecture deck — 56 decks in total**, downloaded with one click. Seeded students like Elena have 7 active courses; a **fresh registration starts with an empty dashboard**, which is shown in our screenshots. Teacher courses also display the PPT download link."

### Slide 8 — Teacher-controlled exams (4:55 – 5:55)
**Say:** "Our assessment feature is teacher-controlled. While students work, answers **autosave to the server**; the attempts page refreshes every six seconds and lists in-progress attempts first with progress and deadline. Teachers can **extend by 5 minutes**, **force-submit** from saved answers, and **release or withhold results**. New exams default to withheld: students see a locked status page until the teacher releases scores and feedback. Every action is audit-logged."

### Slide 9 — Live classroom with real state sync (5:55 – 6:50)
**Say:** "In the live classroom, chat and Q&A poll every 2.2 seconds. New in our release: **microphone, camera and raise-hand buttons persist in `live_participant_states`** and sync to every browser within three seconds. The host sees Muted, Camera off and Hand raised badges and can **mute or disable a camera, or Mute all students**. Students can unmute themselves. Screen sharing is the only simulated control."

### Slide 10 — Global search & admin (6:50 – 7:35)
**Say:** "Our global header search is role-aware and enforced on the server. Students only see published courses plus exams and live sessions from enrolled courses; teachers also see their own question bank; administrators also see the user directory, for example finding new teacher Rachel Green. The admin dashboard shows 47 accounts, 13 courses, reports, a 14-row CSV export and a full audit trail."

### Slide 11 — Security, testing & GitHub (7:35 – 8:35)
**Say:** "Security uses JWT + bcrypt, role/ownership checks on every mutation, withheld-result masking, server-scoped search and audit logging. Quality is proven by **72 passing pytest tests**, **21 Playwright browser flows**, **32 functional cases** and **12 fixed bugs**. The project is GitHub-ready at **github.com/NaidKhan/StarClass-Smart-Learning-Platform**: real member authors, 53+ meaningful commits, tags v1.0–v1.3, a CI workflow running pytest + Vite build, and evidence in `git_contribution_summary.txt`."

### Slide 12 — Demo accounts & live plan (8:35 – 9:35)
**Say:** "For the live demo: log in as our **new teacher Alex Morgan** — `alex.morgan@starclass.edu` — to show two active courses, 14 questions, an upcoming live clinic and PPT downloads. Use **Daniel** to demonstrate autosave, extend, force-submit and release results. Open **Elena** (`student@starclass.edu`) for active student data, or register a fresh student for the clean empty dashboard. Open the header search, admin reports/CSV, and the live room in two windows to show mic/camera/hand sync. Phone access is on the same Wi-Fi at `http://<laptop-IP>:5173`."

### Slide 13 — Conclusion & thank you (9:35 – 10:00)
**Say:** "To conclude: StarClass combines courses, materials, teacher-controlled assessment, a synchronised live classroom and administration in one bright, responsive platform with strong evidence. Next steps would be WebRTC media, WebSocket push, and cloud deployment. Thank you — we are ready for your questions. GitHub: **github.com/NaidKhan**."

---

## 3. Team roles & day/phase contribution summary

| Member (ID) | Role | Main deliverables |
|---|---|---|
| **Khattak Naid Khan** (202353080141, Leader) | Architecture, backend security/auth, exam engine, admin, release, GitHub/CI | Auth/exam/admin endpoints, architecture/API contract, release tags, GitHub remote & CI, PDFs/ZIP, final integration |
| **Mubashir Ali** (202353080133) | Database & backend engineer, QA | 17-table 3NF schema/DDL, repositories, seed, course/question/live/search/teacher-control backend, 56 PPT metadata, 72 pytest tests |
| **Musab Khan** (202353080123) | Frontend & UX engineer | React/Ant Design system, 24 pages, dashboards, exam/live/search UI, PPT download buttons, phone/LAN host handling, 62 screenshots |
| **Shah Daud** (202353080169) | Documentation, presentation & QA | D-1..D-4/Viva/Project reports, diagrams, 21 E2E flows, bug log, bright 10-min/phase decks, speaking script & 8 Q&As, PDFs |

| Phase / Days | Leader — Khattak | Mubashir Ali | Musab Khan | Shah Daud |
|---|---|---|---|---|
| **Phase 1 · Days 1–2** | Topic/scope, repo, plan, permission review | Data/exam requirements, test strategy | User journeys, screen list, responsive UX | D-1 SRS, use cases, traceability, glossary |
| **Phase 2 · Days 3–5** | Architecture, API contract, security design | 17-table ER/3NF, DDL, seed & PPT design | Design system, wireframes, page map, Axios/LAN | D-2 report, 5 diagrams, API table review |
| **Phase 3A · Days 6–8** | Auth endpoints, exam engine, admin/audit | Models/repositories, course/question/live/seed, unit tests | React scaffold, auth/landing, dashboards, main UI pages | OpenAPI/Postman, docs alignment, E2E plan |
| **Phase 3B · Days 9–11** | Release/build integration, teacher-control review | Autosave/monitor/extend/force-submit/release, live state/search, new courses + Alex seed, API tests | Search UI, autosave/timer, monitor/release, live controls, PPT download UI, LAN client | 21 E2E flows, 62 screenshots, D-3, 10-min/phase/speaking/Viva |
| **Phase 4 · Days 12–13** | Test-plan review, bug triage, regression, CI | 72 pytest tests, seed/material checks, fixes | Responsive/UI QA, fresh-vs-active UX, PPT/LAN checks | 32 functional cases, E2E evidence, bug log, coverage |
| **Phase 5 · Day 14** | GitHub remote/tags, PDF/ZIP release, demo coordination | Reset/seed & PPT regeneration verification | Final build, 56 PPTX & phone/LAN verification, screenshots | README, final PDFs/decks, speaking script, Viva rehearsal |

More detail: `docs/Project_Report.md` §3 and `docs/Project_Phase_Report.pptx`.

---

## 4. Suggested speaking split for four members (10 minutes)

| Speaker | Slides | Time | Responsibility |
|---|---|---|---|
| **Khattak Naid Khan (Leader)** | 1, 2, 3, 8, 13 (and closing GitHub) | ~3:30 | Opening, problem/solution, project numbers, teacher-controlled exams, wrap-up |
| **Mubashir Ali** | 4 (roles), 5 (architecture), 6 (database), 11 (testing part) | ~2:20 | Team/phase contributions, architecture, 17-table DB, security/testing evidence |
| **Musab Khan** | 7 (student/new courses/PPTs), 9 (live classroom), 10 (search/admin), 12 (demo plan) | ~2:40 | Student + PPT materials, live state sync, search/admin, demo accounts & phone access |
| **Shah Daud** | 11 (documentation/GitHub part) + support during Q&A | ~1:30 | Documentation set, Git/GitHub/CI, speaking guide and question handling |

> If only one person presents, use the full §2 script; if four speak, hand over at the slide boundaries above and keep each transition to one sentence.

---

## 5. If something breaks during the live demo

- **Backend not running:** `cd backend && python run.py`; if it fails show code/tests and `docs/test-evidence/`.
- **Frontend not running:** `cd frontend && npm run preview` (serves `dist/` including 56 PPTX files).
- **Phone cannot connect:** same Wi-Fi? Run `ipconfig`, allow Python/Node through Windows Firewall or run the `netsh` rule in §1; fall back to local laptop.
- **Short on time:** skip optional app clicks; the bright 13-slide deck and script finish in 10:00.

---

## 6. Eight questions classmates may ask (with short answers)

### Q1. Why did you choose this topic and technology stack?
**Answer:** We chose Topic T-08 Online Quiz & Self-Assessment and extended it into a Chaoxing-style learning platform. React 18 + Ant Design + Axios is the course-recommended SPA stack; Flask gives explicit, testable layers; SQLAlchemy + SQLite works locally with no setup and we also included MySQL 8 DDL; JWT + bcrypt satisfies the security requirement. Everything is on **github.com/NaidKhan**.

### Q2. How does the teacher control an exam while students are taking it?
**Answer:** In-progress answers autosave with `PUT /api/exams/{id}/autosave` and the student page polls `/attempt-state` every six seconds. The teacher's attempts page auto-refreshes every six seconds, lists in-progress attempts first with answered progress/deadline, and offers **+5 min extend** and **Force submit** from autosaved answers. Results stay hidden until the teacher clicks **Release results**; all actions enforce ownership and audit-log.

### Q3. How do the live microphone, camera and hand-raise buttons actually work?
**Answer:** Each participant's flags are stored in the `live_participant_states` table (one row per session + user). Clicking Mute, Camera or Raise hand calls `PUT /live-sessions/{id}/me/state`; the room polls state every 3 seconds so every browser sees Muted / Camera off / Hand raised. Hosts use `PUT .../participants/{user_id}/state` or `POST .../mute-all`. Changes are rejected with 409 when not live and 403 for non-participants; screen sharing is clearly simulated because no WebRTC media server is included.

### Q4. Where are the PPTs and course materials in each course?
**Answer:** Every chapter card shows a green **Download PPTX** button. We generated **56 real 5-slide 16:9 PowerPoint decks** (one per chapter of all 13 courses) with `scripts/generate_course_materials.py`, stored in `frontend/public/course_materials/` and served at `/course_materials/<file>.pptx`. The `chapters` table stores `material_file` and `material_title`; each chapter also has written notes and curated links. In addition, `docs/` includes our bright 10-minute deck, phase report, D-4 deck and this speaking guide PDF.

### Q5. How is your database normalized, and why 17 tables?
**Answer:** It is in 3NF: options are rows (1NF); surrogate keys prevent partial dependencies (2NF); facts live in their own tables and are linked by FK (3NF). For example, exam question points depend on the exam+question pair so they live in `exam_questions`; live A/V flags depend on session+user so they live in `live_participant_states`; `results_released` depends only on the exam. `PRAGMA foreign_keys=ON` enforces integrity.

### Q6. Can students cheat or see results before the teacher releases them?
**Answer:** Exam payloads never contain correct answers, option flags or explanations; each student has one attempt per exam. While `results_released=false`, every student endpoint returns null scores/percentages and empty answers, and the result page shows a locked "Results withheld by teacher" status. Local clock changes do not help because deadlines use server time; tab switches are counted as an integrity signal.

### Q7. Why do new students see an empty dashboard while demo accounts are busy?
**Answer:** That is intentional. New registrations start with 0 courses, 0 exams and no live sessions so onboarding and empty states are clear. Seeded accounts simulate a live semester: Elena has 7 courses with results/attempts/live sessions; new teacher Alex Morgan has CS305 + DB230, 21 students, 14 questions, 5 exams and an upcoming live clinic. Both states are verified in tests (72 pytest) and E2E-01.

### Q8. What was the hardest bug, how did you test, and how is GitHub used?
**Answer:** Example: **BUG-011** — the teacher monitor hid a live attempt because in-progress attempts sorted behind completed ones on page 2; we fixed the sort so live attempts come first (E2E-11). **BUG-012** — an admin not participating in a session could create an orphan state row; we added a participant check. Testing: 72 pytest tests (16 unit + 56 API/integration on fresh seeded in-memory DBs), 21 Playwright E2E flows, 32 functional cases, Swagger/Postman checks, 12-bug log. GitHub: repo **github.com/NaidKhan/StarClass-Smart-Learning-Platform**, real authors for all four members (53+ commits before v1.3), tags v1.0–v1.3, `.github/workflows/ci.yml` running pytest + Vite build + 56 PPT sanity check, and `docs/GitHub_Repository_Guide.md`.

---

## 7. One-line elevator pitch

> **"StarClass is a bright, full-stack, role-based learning platform where students learn with real PPT materials and timed exams, teachers monitor live attempts, extend time, force-submit and release results, and live mic/camera/hand state syncs across every device — all documented, tested and ready on github.com/NaidKhan."**

*End of 10-Minute Representation Guide — StarClass v1.3 · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan.*

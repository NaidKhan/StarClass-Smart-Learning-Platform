# Software Requirements Specification (SRS)
## StarClass — Smart Learning Platform (Chaoxing-inspired)

| Field | Value |
|---|---|
| **Deliverable** | D-1 — Software Requirements Specification |
| **Course** | Software Project Development Training (32 academic hours · 16 sessions) |
| **Topic** | T-08 Online Quiz & Self-Assessment Tool — extended to a Chaoxing-style learning platform |
| **Project name** | StarClass — Smart Learning Platform |
| **Version** | 1.3 (team identities, day/phase contributions, GitHub workflow; builds on release 1.2 teacher/PPT/LAN features) |
| **GitHub** | Team Leader: [github.com/NaidKhan](https://github.com/NaidKhan) · Repository: [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform) |
| **Date** | December 23, 2026 |
| **Team** | **Team Leader: Khattak Naid Khan (202353080141)** · Team Members: **Mubashir Ali (202353080133)**, **Musab Khan (202353080123)**, **Shah Daud (202353080169)** |
| **Language** | English |

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines **what** the StarClass learning platform must do, for **whom**, and under **which quality constraints**. It is the requirements baseline for the Design (D-2), Development (D-5 source code), Testing (D-3) and Presentation (D-4) deliverables. Every requirement has a unique, traceable identifier and is written so that it can be verified by a test.

### 1.2 Background and problem statement
University courses increasingly combine four activities: **course content delivery, continuous self-assessment, formal examinations and live online classes**. In many institutions these activities are fragmented across separate tools: slides and PDFs in a chat group, quizzes in a form builder, live classes in a video-conferencing product, and grades in a spreadsheet. This fragmentation causes:

- students to miss deadlines and live sessions because information is scattered;
- teachers to rebuild questions and manually grade objective questions repeatedly;
- administrators to lack a single, auditable view of courses, accounts and academic activity.

The benchmark for this project is **Chaoxing (超星学习通 / SuperStar Learning)**, a widely used Chinese learning platform that combines courses, learning materials, live teaching, assignments, exams and analytics in one role-based experience. StarClass reproduces the essential workflows of that model as a full-stack, REST-driven web application built for this course.

### 1.3 Product vision
> **StarClass is a unified, role-based learning platform where students learn and take exams, teachers create and host, and administrators govern the whole campus from one professional web interface.**

### 1.4 Scope

**In scope (implemented in this release):**

1. **Account and access management** — registration (student/teacher), login/logout, JWT authentication, bcrypt password hashing, profile management, password change, role-based access control (RBAC) for **student, teacher and administrator**.
2. **Course management** — course catalog with search and category filters, enrollment/un-enrollment, chapters with learning notes and resource links, announcements, threaded discussions, and teacher course management.
3. **Question bank** — reusable question bank supporting single-choice, multiple-choice, true/false and short-answer questions, with difficulty levels, explanation, answer keys, search and filters.
4. **Online examinations** — exam creation and scheduling, exam builder (add/remove/reorder questions, set points), publish/close lifecycle, timed student delivery, countdown timer, local auto-save plus **server-side autosave** into `attempt_answers`, tab-switch tracking, auto-submit on expiry, automatic grading of objective questions, manual grading of short answers with feedback, detailed results and analytics.
   - **Teacher-controlled exam monitoring:** live attempts list (auto-refresh every 6 s) with answered progress, last activity and deadline; **+5 minute deadline extension**; **force-submit** from the student's autosaved answers; **release / withhold results** per exam (new exams default to withheld so teachers decide when scores, answer review and feedback become visible to students).
5. **Live virtual classroom** — scheduling live sessions with unique meeting codes, waiting room with countdown, host start/end controls, live stage, participant list, real-time chat, Q&A thread with host answers, read-only history after the session ends, and **synchronised microphone, camera and hand-raise state** for every participant (students toggle their own state; the host can mute/unmute, disable/enable cameras, see raised hands and **mute all**; state is persisted per session and user and polled every 3 seconds).
6. **Dashboards and notifications** — separate student, teacher and administrator dashboards with role-specific statistics and charts; role-aware notification feed that respects withheld results.
7. **Administration** — user management (create, edit, block/unblock, reset password, delete), oversight of all courses, exams, live sessions and questions, platform reports with CSV export, audit log.
8. **Global role-aware search** — a header search box (`GET /api/search?q=…`) that groups matches by courses, exams, live sessions, question bank (teachers/administrators only) and users (administrators only), with click-through links and role/enrolment scoping.
9. **API documentation** — OpenAPI 3.0 contract (57 paths, 79 operations) served through a local Swagger UI and a Postman collection.

**New course catalog (release 1.1):** in addition to the original seven published courses (CS201 Data Structures & Algorithms, CS305 Full-Stack Web Development, DS210 Python for Data Science, MA110 Calculus I, LANG101 Academic Writing, BUS150 Digital Marketing Principles, AI220 Introduction to Machine Learning) and the CS499 draft capstone, the seed now includes **five complete new courses**, each with five chapters of learning material, announcements, discussions, enrolled students, a seven-question bank, a Midterm and a Final exam:
- **SWE301 Software Engineering** (Daniel Chen) — also has a draft project-defence exam for the exam-builder demo;
- **DL310 Deep Learning** (Mei Lin);
- **CS101 Introduction to Computer Science** (Rachel Green);
- **DB230 Database Systems** (Alex Morgan — new teacher in release 1.2, teaches CS305 and DB230);
- **CYB220 Cybersecurity Fundamentals** (Rachel Green).

**New in release 1.2:** a new teacher account **Alex Morgan** (`alex.morgan@starclass.edu`) teaches **CS305 Full-Stack Web Development** and **DB230 Database Systems**, both with chapters, PPT decks, question banks, active Midterm/Final exams, announcements, discussions and live sessions. Every chapter in every course (56 chapters across 13 courses) has a downloadable **5-slide 16:9 PowerPoint lecture deck** plus written notes and optional curated links (`chapters.material_file` / `material_title` / `material_url`). The web app runs on all interfaces so phones/laptops on the same Wi-Fi can open `http://<host-IP>:5173` and derive the API host automatically; newly registered students start with a clean empty dashboard while seeded accounts show ongoing activity.

**Out of scope for this release:**

- real-time audio/video streaming (WebRTC) and screen sharing — no media is transmitted; microphone, camera and hand-raise **state** is fully functional and synchronised, while screen sharing is explicitly labelled as simulated;
- payment, tuition billing and third-party LMS integration (LTI, SCORM);
- cloud deployment (optional bonus not claimed in this baseline);
- mobile native applications (the responsive web UI covers phones and tablets);
- email/SMS notifications;
- automatic grading of free-text short answers using AI.

### 1.5 Intended audience
Course instructor and teaching assistants (evaluators), the two project team members, and future maintainers. The document assumes basic familiarity with web applications and software engineering terminology, which is defined in the glossary (Section 9).

---

## 2. User Roles and Permissions

### 2.1 Role definitions

| Role | Description | Primary goals |
|---|---|---|
| **Student** | A learner enrolled in courses. Self-registers with an optional student number. | Discover and enroll in courses, study chapters, take timed exams, review results and feedback, join live classes and discussions. |
| **Teacher** | An instructor who owns courses. Self-registers. | Create and publish courses and chapters, build a question bank, assemble and schedule exams, grade short answers, host live sessions, moderate discussions. |
| **Administrator** | Platform owner. Created only by seed data or another administrator; never self-registered. | Manage all accounts, oversee all courses/exams/live sessions/questions, export reports, audit key actions. |

### 2.2 Permission matrix

Legend: **✓** = allowed (ownership rules apply where noted); **R** = read-only; **—** = forbidden (HTTP 403).

| Capability | Student | Teacher | Administrator |
|---|---|---|---|
| Register / login / logout / edit own profile | ✓ | ✓ | ✓ |
| Browse published courses, search and filter | ✓ | R (published) | ✓ |
| View draft course | — | ✓ (own only) | ✓ |
| Create / update / delete course | — | ✓ (own only) | ✓ (all) |
| Enroll / un-enroll in published course; view enrolled courses | ✓ | — | — |
| View chapters and announcements of visible course | ✓ | ✓ | ✓ |
| Manage chapters and announcements | — | ✓ (own course) | ✓ |
| Create/reply to discussions | ✓ (enrolled course) | ✓ (own course) | ✓ |
| Delete any discussion/reply in a course | own content only | ✓ (own course) | ✓ |
| Create / update / delete questions in question bank | — | ✓ (own courses) | ✓ (all) |
| View exam list / exam detail | enrolled, published/closed only | own exams | all exams |
| Create / update / delete exam and manage exam questions | — | ✓ (own exams, before attempts) | ✓ |
| Publish / close exam | — | ✓ (own) | ✓ |
| Start / submit own exam attempt; autosave and poll own attempt state | ✓ (enrolled, open window / in progress) | — | — |
| View own attempts / results (scores and answers hidden while results are withheld) | ✓ | — | ✓ (any attempt) |
| View all attempts of an exam, live progress, analytics, grade short answers | — | ✓ (own exams) | ✓ |
| Extend an in-progress attempt or force-submit it from autosaved answers | — | ✓ (own exams) | ✓ |
| Release or withhold exam results for students | — | ✓ (own exams) | ✓ |
| Create / update / delete live session | — | ✓ (own courses) | ✓ |
| Start / end live session | — | ✓ (host) | ✓ |
| Join live room, read chat history, send chat/question | ✓ (enrolled course) | ✓ (host) | ✓ |
| Toggle own microphone / camera / raised hand while live | ✓ (enrolled) | ✓ (host) | — (not a session participant) |
| Moderate a participant's mic/camera; mute all students while live | — | ✓ (host) | ✓ |
| Post official answer in Q&A | — | ✓ (host) | ✓ |
| Use global header search | published courses + enrolled exams/live sessions | own courses/exams/live sessions + own question bank | everything + user directory |
| View dashboard | student dashboard | teacher dashboard | admin dashboard |
| View notifications | own feed | own feed | own feed |
| Manage users (create, edit, block, delete, reset password) | — | — | ✓ |
| View platform reports and audit log | — | — | ✓ |
| Access another user's private data | — | — | ✓ (admin only) |

**Security rule:** every protected API endpoint validates the JWT and role before executing business logic, and every ownership rule is enforced **server-side** — hiding a button in the UI is only a convenience, never the security boundary.

### 2.3 Team roles and day/phase contributions

| Member | Student ID | Role | Primary responsibilities | GitHub |
|---|---|---|---|---|
| **Khattak Naid Khan (Team Leader)** | 202353080141 | Leader · Architecture & Backend Lead · Release Manager | Scope/planning, three-tier architecture & REST contract, auth/security endpoints, exam engine, admin/audit, release scripts, tags, CI/GitHub integration and final submission | [github.com/NaidKhan](https://github.com/NaidKhan) |
| **Mubashir Ali** | 202353080133 | Database & Backend Engineer · QA | 17-table 3NF schema + SQLite/MySQL DDL, repositories, seed data, course/question/live/search/teacher-control backend, 56 PPT material metadata, pytest suite (72 tests) | — |
| **Musab Khan** | 202353080123 | Frontend & UX Engineer | React 18/Ant Design design system, 24 page modules, dashboards, course/question/exam/live/admin UI, global search, PPT download buttons, responsive phone/LAN access, 62 screenshots | — |
| **Shah Daud** | 202353080169 | Documentation, Presentation & QA Engineer | SRS/Design/Test reports, diagrams, Viva guide, E2E evidence (21 flows), 10-minute/phase presentation decks, speaking script + 8 Q&As, PDF builds | — |

| Phase / Days | Khattak Naid Khan (Leader) | Mubashir Ali | Musab Khan | Shah Daud |
|---|---|---|---|---|
| **Phase 1 · Days 1–2** Requirements & planning | Topic selection, scope, roles, repo/plan, permission-matrix review | Data/question/exam requirements and test-strategy input | User journeys, screen list, UX/responsive requirements | Drafted D-1 SRS, use cases, traceability, glossary |
| **Phase 2 · Days 3–5** Design | Architecture, REST API contract, JWT/bcrypt/RBAC + ownership model | 17-table 3NF ER, DDL, seed design, 56 chapter PPT material design | Design system, wireframes, page map, Axios/JWT & LAN client | D-2 design report, architecture/ER/use-case/flow/wireframe diagrams |
| **Phase 3A · Days 6–8** Core implementation | Auth endpoints, exam engine, admin/audit, app factory integration | Models, repositories, course/question/live services, seed, unit tests | React scaffold, landing/auth, dashboards, course/question/exam/live/admin pages | OpenAPI/Postman, docs/test alignment, E2E plan |
| **Phase 3B · Days 9–11** Assessment/live/search/content | Release/build integration, teacher control review, GitHub/OpenAPI support | Autosave/attempt-state/extend/force-submit/release, live state, search service, new courses + Alex Morgan seed, backend tests | Global search, autosave/timer UI, monitor/release UI, live mic/camera/hand controls, PPT download UI, phone/LAN client | Expanded E2E to 21 flows, 62 screenshots, D-3/10-min/phase/speaking/Viva docs |
| **Phase 4 · Days 12–13** Testing & QA | Test-plan review, bug triage, regression, CI workflow | 72 pytest tests, seed/material validation, backend bug fixes | Responsive/UI QA, fresh-vs-active UX, LAN/PPT download verification | 32 functional cases, E2E evidence, bug log, coverage traceability, proofreading |
| **Phase 5 · Day 14** Deployment & GitHub | Remote origin, tags, GitHub repo guide, PDF/ZIP release, demo coordination | Reset/seed and material regeneration verification | Production build, 56 PPTX verification, final screenshots | README, final PDFs/decks, speaking script, Viva rehearsal, submission checklist |

---

## 3. Functional Requirements

Priority uses MoSCoW: **M** = Must have, **S** = Should have. All requirements below are implemented unless stated otherwise.

### 3.1 Authentication and account (FR-AUTH)

| ID | Priority | Requirement |
|---|---|---|
| FR-AUTH-01 | M | A visitor shall be able to register a **student** or **teacher** account with full name, email, password (minimum 8 characters) and optional student number. The role `admin` shall be rejected during self-registration. |
| FR-AUTH-02 | M | Email addresses shall be unique and case-insensitive; duplicate registration shall return HTTP 409 with a clear message. Student numbers, when supplied, shall be unique. |
| FR-AUTH-03 | M | Passwords shall be hashed with **bcrypt** and a unique salt before storage; plaintext passwords shall never be stored or returned by any API. |
| FR-AUTH-04 | M | A registered user shall be able to log in with email and password and receive a signed **JWT** (HS256) containing only non-sensitive claims (`sub`, `role`, `name`, `iat`, `exp`). |
| FR-AUTH-05 | M | Invalid credentials shall return HTTP 401 with the same generic message whether the email exists or not; blocked accounts shall receive HTTP 403 when logging in or calling any protected endpoint. |
| FR-AUTH-06 | M | The JWT shall be sent on protected requests as `Authorization: Bearer <token>`. Missing, malformed, tampered or expired tokens shall return HTTP 401. Expired tokens shall use error code 40102. |
| FR-AUTH-07 | M | A logged-in user shall be able to log out; because JWTs are stateless, the client discards the token and the API logout endpoint records the action. |
| FR-AUTH-08 | S | A user shall be able to update their full name, bio, avatar colour and (for students) student number, and view their profile. |
| FR-AUTH-09 | S | A user shall be able to change their password by supplying the current password and a new password of at least 8 characters; the new password must differ from the old one. |

### 3.2 Courses and learning content (FR-CRS)

| ID | Priority | Requirement |
|---|---|---|
| FR-CRS-01 | M | The catalog shall list **published** courses to students, with keyword search across title/code/description, category filter and pagination (default 12 per page). |
| FR-CRS-02 | M | A teacher shall see all of their own courses (draft, published, archived) by default; an administrator shall see all courses. |
| FR-CRS-03 | M | A teacher (for their own courses) or administrator shall be able to create, update and delete a course with title, unique code (2–24 letters/digits/hyphens), description, category, cover theme, status (`draft`/`published`/`archived`) and, for an administrator, an assigned teacher. |
| FR-CRS-04 | M | A student shall be able to enroll in a published course and leave it later. Duplicate enrollment shall return HTTP 409; enrollment in an unpublished course shall return HTTP 400. |
| FR-CRS-05 | M | Course detail shall show teacher profile, category, status, enrollment state, chapter list, announcements, exam list (role-filtered), live sessions and discussions. Non-participants shall not receive exam or live-session content. |
| FR-CRS-06 | M | Course owners/administrators shall be able to list enrolled students with exam progress and average percentage, and remove a student from the course. |
| FR-CRS-07 | M | Course owners/administrators shall be able to create, update and delete **chapters** with title, notes, optional resource URL (http/https only), optional safe `material_file` (a PPTX/PDF from the course-materials library) + `material_title`, and order index. Seeded chapters include a downloadable lecture PPTX. |
| FR-CRS-08 | M | Course owners/administrators shall be able to post, update and delete **announcements** (title and content); students can read announcements in courses they can access. |
| FR-CRS-09 | S | Enrolled students, the course teacher and administrators shall be able to start discussions and reply. Authors, the course teacher and administrators may delete discussions/replies. |
| FR-CRS-10 | S | Each student course card shall show **exam progress** (completed published exams / total published exams). |

### 3.3 Question bank (FR-QB)

| ID | Priority | Requirement |
|---|---|---|
| FR-QB-01 | M | Teachers and administrators shall have a question bank supporting four types: `single_choice`, `multiple_choice`, `true_false`, `short_answer`. |
| FR-QB-02 | M | Choice questions shall have 2–6 options with keys A–F, stored one option per row (`question_options`). Single-choice must have exactly one correct option; multiple-choice must have at least one correct option (all-or-nothing grading). |
| FR-QB-03 | M | True/false questions shall store the correct answer as `true` or `false`. Short-answer questions may store a reference answer used only by teachers during grading. |
| FR-QB-04 | M | Every question shall have a stem, difficulty (`easy`/`medium`/`hard`) and optional explanation (shown when answers are revealed). |
| FR-QB-05 | M | The bank shall support keyword search plus filters by course, type and difficulty, with pagination (8 per page in the UI, 10 default API page size). |
| FR-QB-06 | M | Teachers shall only manage questions for their own courses and only see their own questions; administrators may view and manage all questions. |
| FR-QB-07 | M | A question used in any exam shall not be deletable (HTTP 409) and its type shall not be changed (HTTP 409); typo/stem and option text edits remain allowed. |
| FR-QB-08 | S | Question responses shall include a `usage_count` showing how many exam-question rows reference the question. |

### 3.4 Exams, delivery and grading (FR-EXM)

| ID | Priority | Requirement |
|---|---|---|
| FR-EXM-01 | M | Teachers (own courses) and administrators shall be able to create an exam with title, description, course, start time, end time, duration (1–600 minutes), pass score (0–100%), question order (fixed/shuffled) and whether to reveal answers after submission. New exams start as `draft`. |
| FR-EXM-02 | M | The end time must be strictly after the start time; invalid schedules shall return HTTP 400. |
| FR-EXM-03 | M | Owners/administrators shall be able to add questions from the same course's question bank, set points per question (1–100), change points/order and remove questions. Duplicate questions in an exam shall return HTTP 409. |
| FR-EXM-04 | M | Exams without questions, or with an end time in the past, shall not be publishable (HTTP 400). |
| FR-EXM-05 | M | An exam shall follow the lifecycle `draft → published → closed`; a closed exam may be reopened if its window has not ended. Closing blocks new attempts but keeps submissions gradable. |
| FR-EXM-06 | M | Once a student has started an exam (an attempt exists), the exam settings and its question list/points/order shall be locked (HTTP 409); an exam with attempts shall not be deletable (HTTP 409). |
| FR-EXM-07 | M | Students shall only see published/closed exams belonging to courses in which they are enrolled; draft exams and other courses' exams shall be inaccessible (HTTP 404/403). |
| FR-EXM-08 | M | A student may start an attempt only while the exam is `published` and the current UTC time is within `[start_at, end_at]`. Starting before the window returns 409 "not started"; after the window or when closed returns 409 "ended"; if already submitted returns 409. |
| FR-EXM-09 | M | The attempt expiry shall be `min(started_at + duration, exam.end_at)`. Refreshing/restarting while an attempt is `in_progress` shall resume the same attempt and questions without creating a duplicate. |
| FR-EXM-10 | M | The student question payload shall never include correct answers, option correctness flags or explanations. Questions may be shuffled deterministically per attempt when `shuffle_questions` is enabled. |
| FR-EXM-11 | M | The exam-taking UI shall show a server-adjusted countdown, one question at a time, a question navigator (answered/current/flagged), flag-for-review, previous/next navigation, an answered/unanswered summary, and a confirmation modal before manual submission. |
| FR-EXM-12 | M | In-progress answers shall be auto-saved to browser local storage per attempt and restored after an accidental refresh; the draft shall be cleared on successful submission. |
| FR-EXM-13 | M | Tab visibility changes during an active attempt shall be counted (`tab_switch_count`) and shown to the teacher in the grading view; a browser `beforeunload` warning shall protect against accidental closing. |
| FR-EXM-14 | M | When the countdown reaches zero, the answers shall be submitted automatically. Unanswered questions score zero. |
| FR-EXM-15 | M | On submission, single-choice, multiple-choice and true/false answers shall be **auto-graded** immediately. Each objective question earns full points or zero (multiple-choice is all-or-nothing). |
| FR-EXM-16 | M | Short-answer responses shall not be auto-graded. If an exam contains at least one short-answer question, the attempt status shall become `submitted` (pending review); otherwise it becomes `graded`. Computed scores and answer rows shall only be returned to the student once results are released (FR-EXM-26). |
| FR-EXM-17 | M | Exam owners/administrators shall see an attempts table with analytics: total/submitted/graded/pending/in-progress counts, average score and percentage, highest/lowest percentage, pass rate and pass count. In-progress attempts shall be listed first with answered progress (`answered_count / questions_count`), `last_activity_at` and current deadline. |
| FR-EXM-18 | M | A teacher/administrator shall grade every short-answer response with `points_awarded` between 0 and the question's maximum (0.5 steps supported) and optional feedback (≤ 2000 characters). Partial credit is allowed; `is_correct` is true only when full points are awarded. |
| FR-EXM-19 | M | Grading shall be atomic per attempt: the API validates all grades first (including that every short-answer row is covered) and rejects incomplete or out-of-range requests with HTTP 400; after grading, the attempt status becomes `graded`, `score = objective_score + subjective_score`, and `graded_by`/`graded_at` are recorded. |
| FR-EXM-20 | M | Result detail shall return the score breakdown, per-question review, the student's answers, teacher feedback and explanation. Correct answers/option correctness shall be shown only when the exam's `show_answers` flag is true (or to staff); otherwise they shall be hidden while still showing the student's own answers and score. |
| FR-EXM-21 | M | Students shall have a Results page listing their attempts with status, score, percentage, pass/fail and links to detailed review when results are released; withheld attempts show a locked "awaiting teacher release" state. A pass is `percentage >= pass_score` for graded attempts. |
| FR-EXM-22 | M | While an attempt is `in_progress`, the UI shall autosave answers to the server (`PUT /api/exams/{id}/autosave`, debounced) as upserts into `attempt_answers` with `graded=false`; resuming the attempt (`POST /start`) shall return `saved_answers` so work survives a cleared browser or a different device. Local storage remains an offline fallback. |
| FR-EXM-23 | M | Students shall be able to poll a lightweight attempt-state endpoint (`GET /api/exams/{id}/attempt-state`) returning status, deadline and saved count. The exam page polls approximately every 6 seconds and reacts immediately when a teacher extends the deadline or force-submits the attempt. |
| FR-EXM-24 | M | The teacher monitoring page shall auto-refresh every 6 seconds while the exam is published and show one row per attempt with status, saved progress for in-progress attempts, and pending/graded scores for completed attempts. |
| FR-EXM-25 | M | Owners/administrators shall be able to extend an in-progress attempt by 1–120 minutes (default 5; deadline becomes `max(expires_at, now) + minutes`) and force-submit an in-progress attempt from its autosaved answers. Both actions return 409 for attempts that are not in progress, 403 for non-owners, and write audit entries. |
| FR-EXM-26 | M | Every exam shall store `results_released` (default `false` for new exams). While it is `false`, student-facing list, card, dashboard, notification and attempt-detail responses shall omit scores, percentages, pass/fail and answer rows (the detail page shows a locked submission-status view). Owners/administrators can release or withhold results at any time (`POST /api/exams/{id}/release-results`); staff views and analytics are never masked. |

### 3.5 Live sessions (FR-LIVE)

| ID | Priority | Requirement |
|---|---|---|
| FR-LIVE-01 | M | Teachers (own courses) and administrators shall be able to schedule a live session with title, description, course, start time and end time; the system shall generate a unique meeting code in the format `SC-XXXXXX`. |
| FR-LIVE-02 | M | A live session shall follow the status lifecycle `scheduled → live → ended`. Starting a session sets the status to `live`, adjusts past times if the host starts early/late, and posts a welcome message. Ending sets `ended`, clamps `end_at`, posts a closing message, and makes chat read-only. Ended sessions cannot be restarted. |
| FR-LIVE-03 | M | Only the host teacher (owner) or an administrator may update, delete, start or end a live session. A live session cannot be deleted until it is ended (HTTP 409). |
| FR-LIVE-04 | M | Only the host teacher, administrators and students enrolled in the session's course may view a live session, read messages or join the live room. |
| FR-LIVE-05 | M | During a `live` session, participants may send chat messages and questions (1–500 characters). Only the host/administrator may post messages of type `answer`. Sending when the session is not live shall return HTTP 409. |
| FR-LIVE-06 | M | The live room UI shall poll new messages (`after_id`) approximately every 2.2 seconds and session status / participant state every 3 seconds, merging messages without duplicates; the chat panel shall support Chat, Q&A and People tabs with counts. |
| FR-LIVE-07 | M | The live room shall show a waiting room with countdown for scheduled sessions, a dark live stage with presenter card and live controls for live sessions, and an ended summary with read-only chat history for ended sessions. Screen sharing remains explicitly simulated. |
| FR-LIVE-08 | S | The People tab shall list the host and all enrolled students, marking the host, students who have posted in chat, and each participant's live audio/video/hand state (Muted, Camera off, Hand raised). |
| FR-LIVE-09 | M | While a session is `live`, participants shall be able to toggle their own microphone, camera and raised hand (`PUT /api/live-sessions/{id}/me/state`); state is persisted in `live_participant_states`, reflected in session counts (`muted_count`, `camera_off_count`, `hand_raised_count`) and rejected with 409 when the session is not live or 403 for non-participants. |
| FR-LIVE-10 | M | While a session is `live`, the host (or an administrator) shall be able to set any enrolled participant's `is_muted`, `is_video_on` or `hand_raised` flags and to **mute all** enrolled students (`POST /api/live-sessions/{id}/mute-all`). Students may unmute themselves again; all moderation actions are audit-logged. |
| FR-LIVE-11 | S | Participants shall be able to copy the meeting code; the host shall be able to start/end the session from the room; students see state changes made by the host within one 3-second polling cycle. |

### 3.6 Dashboards, notifications and administration (FR-ADM / FR-DASH)

| ID | Priority | Requirement |
|---|---|---|
| FR-DASH-01 | M | The student dashboard shall show enrolled courses with progress, pending exams (active/upcoming), live/upcoming sessions, recent results and recent announcements, plus summary cards (enrolled courses, pending exams, completed exams, average score). |
| FR-DASH-02 | M | The teacher dashboard shall show course/student/question/exam counts, pending grading count, average score, enrollments-by-course chart, course performance table, grading queue, recent submissions and live/upcoming sessions. |
| FR-DASH-03 | M | The administrator dashboard shall show total users by role, course counts, exam/question counts, enrollments, pending grading, average score, charts (users by role, enrollments by course, average score by course), recent users and audit activity. |
| FR-DASH-04 | M | The notification feed shall be role-aware: students receive live-now, open/upcoming exam, result, and announcement notifications; teachers receive live/upcoming sessions and pending grading items; administrators receive pending grading, recent audit activity and new accounts. |
| FR-ADM-01 | M | Administrators shall be able to list, search, filter (role, status) and paginate all users. |
| FR-ADM-02 | M | Administrators shall be able to create users of any role with a temporary password, edit profile fields/role/status, optionally reset the password, block or unblock an account, and delete users. |
| FR-ADM-03 | M | An administrator shall not be able to block, demote or delete their own account, and the system shall always keep at least one active administrator. |
| FR-ADM-04 | M | A teacher or administrator who still teaches courses shall not be deletable (HTTP 409) until their courses are removed or reassigned. Deleting a student cascades their enrollments, attempts and messages. |
| FR-ADM-05 | M | Administrators shall have a Reports page with summary metrics, course performance (students, exams, attempts, average percentage, pass rate, pending grading), top students ranked by normalised average percentage, recent audit log, and a **CSV export** of the course performance table. |
| FR-ADM-06 | M | The system shall write audit log entries for key actions (user registration/admin changes, course/question/exam/live creation, updates, deletion, publishing, grading) with actor, action, entity, detail and timestamp; administrators can page through the audit log. |
| FR-ADM-07 | M | Administrators shall be able to view and manage all courses, exams, live sessions and questions through the same management pages used by teachers, with full platform-wide scope. |

### 3.7 Public and system requirements (FR-SYS)

| ID | Priority | Requirement |
|---|---|---|
| FR-SYS-01 | M | The public landing page shall present the product, live platform statistics and featured courses from `GET /api/public/overview` without requiring authentication. |
| FR-SYS-02 | M | `GET /api/health` shall return the API status, service name and version without authentication. |
| FR-SYS-03 | M | All success and error responses shall use the unified JSON envelope `{code, message, data}`; success has `code = 0`; errors have a non-zero numeric code, a human-readable message and `data = null` (or validation details). |
| FR-SYS-04 | M | The API shall be documented with an OpenAPI 3.0 contract (57 paths, 79 operations in release 1.1) served in a local Swagger UI at `/api/docs/` and as raw YAML at `/api/openapi.yaml`. |
| FR-SYS-05 | S | The project shall include a seed script that creates realistic demo data (47 accounts: 40 students, 6 teachers and 1 admin; 12 published + 1 draft courses including the five new courses; 85 questions; 29 exams; 14 live sessions; 56 chapters each with a downloadable 5-slide PPTX lecture deck; 49+ attempts; 219 enrollments; announcements, discussions and audit logs) with dates relative to the current time. |
| FR-SYS-06 | M | The authenticated header shall provide a **global search** (`GET /api/search?q=…`, minimum 2 characters) returning grouped, linked results: courses, exams, live sessions, question bank (teachers/administrators only) and users (administrators only). Students only see published courses plus exams/live sessions from enrolled courses and never draft courses, question-bank or user entries; teachers only see their own courses/exams/live sessions and their own questions; administrators see platform-wide results. |

---

## 4. Non-functional Requirements

| ID | Category | Requirement | Verification |
|---|---|---|---|
| NFR-SEC-01 | Security | Passwords shall be hashed with bcrypt (cost factor 10 by default; 4 in tests); plaintext or reversible passwords shall never be stored or logged. | Unit tests inspect hash prefix, uniqueness and verification; DB inspection. |
| NFR-SEC-02 | Security | Every non-public API route shall require a valid JWT; missing/invalid tokens return 401 and role/ownership violations return 403. | Automated RBAC API tests across roles. |
| NFR-SEC-03 | Security | Role-based access control shall cover student, teacher and administrator; object ownership shall be verified server-side on every mutation. | API tests: student routes, admin routes, cross-teacher mutation. |
| NFR-SEC-04 | Security | All database access shall go through SQLAlchemy parameterised queries/ORM; no raw string-concatenated SQL shall be used. | Code inspection; SQLAlchemy repositories. |
| NFR-SEC-05 | Security | Input validation shall reject malformed emails, short passwords, invalid enums, invalid dates, out-of-range points and oversized text with HTTP 400. | Unit + API validation tests. |
| NFR-SEC-06 | Security | CORS shall be restricted to configured frontend origins (default localhost/127.0.0.1 ports 5173 and 4173); the API does not rely on cookies. | Configuration review, preflight smoke test. |
| NFR-SEC-07 | Security | While an exam's results are withheld, student-facing endpoints (attempt list/detail, exam card, dashboard, notifications) shall never leak scores, percentages, pass/fail or answer rows; only the owning teacher and administrators may release results or see them. | API tests for withheld/released visibility; Playwright E2E-06/E2E-12. |
| NFR-COMP-01 | Compatibility | The frontend and backend shall be fully separated; the frontend is a React SPA consuming only REST/JSON; no server-side template rendering (Jinja) is used. | Architecture review; Flask returns JSON only. |
| NFR-UX-01 | Usability | The UI shall be responsive and usable at **1280 px desktop width** and above, and adapt down to tablet/mobile widths for the landing, auth, dashboard, catalog and live-room pages. | Manual/Playwright checks at 1440, 1280 and 390 px. |
| NFR-UX-02 | Usability | Every asynchronous view shall show loading states, friendly error messages and empty states with a clear next action; forms shall validate before submission and keep user input on error. | UI review + screenshots; Playwright E2E. |
| NFR-UX-03 | Usability | Destructive actions (delete, close/end, leave course, block, force-submit, mute all, withhold results) shall require a confirmation dialog; primary navigation shall be available for every role. | UI review; screenshots. |
| NFR-UX-04 | Usability | Live mic/camera/hand controls and host moderation shall show immediate feedback on the acting client and become visible to other participants within one polling cycle (≤ 4 s); autosave state and withheld-result status shall be clearly indicated in the UI. | Playwright E2E-06/11/12/15; manual checks. |
| NFR-PERF-01 | Performance | API responses for the seeded dataset (47 accounts, 85 questions, 29 exams, 219 enrollments) should complete well under 2 seconds on localhost; the initial landing overview should load within 2 seconds locally. | Manual timing and browser network panel. |
| NFR-PERF-02 | Performance | List endpoints shall be paginated (default 12 items, max 100 per page) to keep responses bounded as data grows. | API parameter validation and tests. |
| NFR-REL-01 | Reliability | Database foreign keys shall be enforced (`PRAGMA foreign_keys=ON` for SQLite); referential actions shall prevent orphan rows. | Schema review; ER diagram; DB inspection. |
| NFR-REL-02 | Reliability | Grading and exam finalisation shall be atomic; invalid/incomplete grading requests shall not partially modify answers. | API tests (missing/extra/invalid grades); transaction handling. |
| NFR-REL-03 | Reliability | Time-dependent logic (exam windows, duration, live status) shall use server-side UTC time; the student timer shall be adjusted with the server clock offset and updated on teacher extensions. | API tests; exam timer implementation. |
| NFR-REL-04 | Reliability | Autosaved in-progress answer rows (`graded=false`, `is_correct=NULL`) shall never be counted as scores or leak into analytics; final submission/force-submit shall overwrite them atomically into graded rows. | API tests in `test_api_exams.py`; manual monitor checks. |
| NFR-MAINT-01 | Maintainability | The backend shall follow a layered structure (controllers → services → repositories → models) with meaningful English names and comments; configuration shall be environment-driven. | Code review; folder structure. |
| NFR-MAINT-02 | Maintainability | The project shall include README, `.env.example`, schema files, seed script, OpenAPI contract, Postman collection and run scripts. | Deliverable checklist. |
| NFR-TEST-01 | Testability | The project shall include at least 15 functional test cases executed with results and at least 5 unit tests; the implemented suite exceeds these minimums (72 automated pytest tests — 16 unit + 56 API/integration — 21 Playwright E2E flows and 32 functional cases — see D-3). | D-3 test report and logs. |
| NFR-TEST-02 | Traceability | Requirements shall be traceable to design, API endpoints, database tables and test cases. | Traceability matrix in this SRS, D-2 and D-3. |
| NFR-DATA-01 | Data integrity | The database schema shall be in Third Normal Form (3NF) with at least 5 related tables and enforced foreign keys; the implementation uses **17 tables** (new `live_participant_states` table plus `exams.results_released`). | ER diagram, 3NF justification, `schema.sql`. |
| NFR-GIT-01 | Process | Development shall use Git/GitHub with at least 20 meaningful commits and all four team members contributing across phases; release tags and CI workflow shall be present. | 53+ commits authored by Khattak Naid Khan (Leader, 10+), Mubashir Ali (14+), Musab Khan (12+), Shah Daud (17+) plus v1.3 commits; `docs/test-evidence/git_contribution_summary.txt`, `git shortlog -sn`, tags `v1.0-test`–`v1.3-test`; `.github/workflows/ci.yml`; remote `origin → github.com/NaidKhan/StarClass-Smart-Learning-Platform`. |

---

## 5. Use Cases

### 5.1 Use case diagram

![StarClass Use Case Diagram](diagrams/use-case.png)

*Figure 5.1 — Use case diagram. The dashed «extend» relationship shows auto-submit on timeout extending "Take timed exam"; release 1.1 labels cover teacher exam controls (monitor/extend/force-submit/release), live A/V/hand moderation and global search; all protected use cases «include» JWT verification and RBAC.*

### 5.2 Use case summary

| ID | Use case | Primary actor(s) | Related requirements |
|---|---|---|---|
| UC-01 | Register / Log in | Visitor, Student, Teacher, Admin | FR-AUTH-01..07 |
| UC-02 | Browse catalog and enroll in a course | Student | FR-CRS-01, 04, 05 |
| UC-03 | Take a timed exam | Student | FR-EXM-07..16, 20..23, 26 |
| UC-04 | Create exam, monitor live attempts, grade and release results | Teacher | FR-QB, FR-EXM-01..06, 17..20, 24..26 |
| UC-05 | Host a live session & moderate participant state | Teacher, Student (participant) | FR-LIVE-01..11 |
| UC-06 | Manage users and view platform reports | Administrator | FR-ADM-01..07, FR-DASH-03, 04 |
| UC-07 | Search courses, exams, live sessions and directories globally | Student, Teacher, Admin | FR-SYS-06 |

### 5.3 UC-01 Register / Log in
- **Actors:** Visitor (primary), Student, Teacher, Administrator.
- **Preconditions:** none.
- **Main flow:**
  1. Visitor opens `/register` and chooses Student or Teacher.
  2. System validates full name, email format, unique email, password ≥ 8 characters and optional unique student number.
  3. System hashes the password with bcrypt, stores the user, writes an audit entry, returns HTTP 201 with a JWT and logs the user in.
  4. Alternatively, a returning user opens `/login`, enters email and password; system verifies the bcrypt hash and returns a JWT.
  5. Frontend stores the token and calls `GET /api/auth/me` on reload to restore the session; the role selects the workspace navigation.
- **Alternate flows:** invalid input → 400 with field-level message; duplicate email/student number → 409; wrong credentials → 401 generic message; blocked account → 403.
- **Postconditions:** authenticated session with role-based access; audit log updated.
- **Includes:** none. **Extends:** blocked-account check when status = blocked.

### 5.4 UC-02 Browse catalog and enroll in a course
- **Actors:** Student (primary).
- **Preconditions:** student is logged in.
- **Main flow:**
  1. Student opens **Course Catalog** (`/app/courses`).
  2. System lists published courses with search, category filter and pagination.
  3. Student opens a course detail page, reviews description, chapters, announcements, teacher and (if enrolled) exams and live sessions.
  4. Student clicks **Enroll in this course**; system creates an enrollment, writes an audit entry and unlocks exams, live sessions and discussions.
  5. Enrolled courses appear under **My Courses** with exam progress.
- **Alternate flows:** duplicate enrollment → 409; unpublished course → 400; student may leave the course (confirmation dialog) — past attempts remain.
- **Postconditions:** enrollment row exists; course now participates in student's dashboards, exam eligibility and live access.

### 5.5 UC-03 Take a timed exam
- **Actors:** Student (primary), System timer (secondary).
- **Preconditions:** student is enrolled in the exam's course; exam is `published`; current time is within the exam window; no submitted attempt exists.
- **Main flow:**
  1. Student opens **Exam Center**, selects an **Open now** exam and clicks **Start exam**.
  2. System creates (or resumes) one attempt with `expires_at = min(started_at + duration, exam.end_at)` and returns questions without answer keys.
  3. UI shows the countdown, one question at a time, answer inputs (single/multiple choice, true/false, short answer), flag toggle and question navigator.
  4. Answers are stored in React state, mirrored to local storage (fallback) and **autosaved to the server** (`PUT /api/exams/{id}/autosave`, debounced ~1.1 s) as draft `attempt_answers` rows; answered count and "Teacher monitor synced" status update. Reloading resumes the attempt with both server `saved_answers` and local drafts.
  5. Student clicks **Submit exam** → confirmation modal summarises answered/unanswered/flagged counts → **Submit now**.
  6. System normalises answers, auto-grades objective questions by upserting the same `attempt_answers` rows, computes `objective_score`, sets status `submitted` if any short-answer question exists, otherwise `graded`, and returns the result detail.
  7. UI navigates to the result page. If the teacher has not yet released results, the student sees a **locked submission-status page**; once the teacher releases results (FR-EXM-26), the score, review and feedback become visible. If short answers exist, the attempt stays pending review until the teacher grades it.
  8. While the exam is in progress the page polls `GET /api/exams/{id}/attempt-state` every ~6 s; a deadline extension updates the countdown, and a teacher force-submit redirects the student to the result page.
- **Alternate flows / extensions:**
  - *Extend A (timeout):* countdown reaches 00:00 → UI automatically submits answers; late manual submissions still accepted for an in-progress attempt.
  - *Extend B (refresh):* reloading resumes the same attempt and restores server-saved and local answers.
  - *Extend C (teacher extension / force-submit):* teacher adds 1–120 minutes or force-submits from the attempts screen; the student UI reacts within one polling cycle.
  - *Extension D (tab switch):* document visibility becomes hidden → tab switch counter increments and a warning is shown; the count is autosaved and submitted with the attempt.
  - Exam not started yet / ended / closed → 409 with explanatory message; already submitted → 409; not enrolled → 403.
- **Postconditions:** attempt row finalized; objective score computed; pending short answers appear in the teacher's grading queue; response/scores hidden from the student while `results_released=false`.
- **Includes:** UC-01 (JWT verification) implicitly on every request.

### 5.6 UC-04 Create exam, monitor live attempts, grade and release results
- **Actors:** Teacher (primary), Administrator (alternate).
- **Preconditions:** teacher is logged in and owns the course.
- **Main flow:**
  1. Teacher creates questions in the **Question Bank** (course, type, difficulty, stem, options/correct answer, explanation).
  2. Teacher opens **Exams & Grading → New exam**, fills title/course/window/duration/pass score/settings; the exam is created as `draft` with `results_released=false` and the builder opens.
  3. In the builder, teacher adds questions from the same course's bank, sets points and order, and removes/reorders as needed.
  4. Teacher clicks **Publish exam**; system verifies at least one question and a future end time, then exposes the exam to enrolled students.
  5. While students are taking the exam, **Attempts & grading** auto-refreshes every 6 s: in-progress attempts appear first with answered progress, last activity and deadline; the teacher can click **+5 min** to extend the deadline or **Force submit** to finalise the attempt from its autosaved answers.
  6. When students submit, pending attempts appear in the grading queue; teacher opens a pending attempt and reviews each answer (correctness, student answer, model answer for short answers).
  7. Teacher enters points (0..max) and feedback for **every** short-answer response; system validates all grades, recomputes total score, marks the attempt `graded`, records grader and timestamp, writes an audit entry.
  8. Teacher clicks **Release results** (or **Withhold results**) on the attempts page or builder; the audit log records the action.
  9. Student sees the updated score, pass/fail, feedback and answer review in **My Results** only after release.
- **Alternate flows:** publish without questions or past end → 400; edit/add/remove question after an attempt exists → 409; grade out of range or missing a short answer → 400; non-owner teacher → 403; extend/force-submit a non-in-progress attempt → 409; invalid release payload → 400.
- **Postconditions:** exam lifecycle and release flag updated; attempts graded or force-submitted; analytics and dashboards refreshed.

### 5.7 UC-05 Host a live session
- **Actors:** Teacher/Host (primary), Student (participant), Administrator (moderator).
- **Preconditions:** teacher owns the course; student is enrolled in the course.
- **Main flow:**
  1. Teacher opens **Live Sessions → Schedule session**, enters title, course, description and time range; system generates a unique code `SC-XXXXXX`.
  2. Students see the scheduled session in **Live Sessions** and may enter the waiting room, which shows a live countdown.
  3. Host opens the room and clicks **Start session now**; status becomes `live`, welcome message posted, host sees the live stage; students' rooms update through polling.
  4. Participants send chat messages; students post questions in the **Q&A** tab; host replies with official answers.
  5. Participants toggle their own microphone and camera buttons and raise/lower their hand in the stage controls; the state is saved through `PUT /api/live-sessions/{id}/me/state`. The host sees live badges (`Muted`, `Camera off`, `Hand raised`) in the **People** tab and can mute/unmute or enable/disable any student's camera, or click **Mute all**.
  6. Host clicks **End session** and confirms; status becomes `ended`, closing message posted, UI switches to ended summary; chat becomes read-only and state controls are disabled.
- **Alternate flows:** non-host attempts to start/end/post answer/moderate/mute-all → 403; toggling state while scheduled or ended → 409; non-participant admin toggling own state → 403; invalid payload → 400; posting while scheduled or ended → 409; deleting a live session → 409; unenrolled user → 403.
- **Postconditions:** session `ended`; full message history and participant states persisted and readable.

### 5.8 UC-06 Manage users and view platform reports
- **Actors:** Administrator.
- **Preconditions:** administrator is logged in.
- **Main flow:**
  1. Administrator opens **User Management**, searches/filters users, creates accounts (any role) with a temporary password, edits profile/role/status, resets passwords, blocks/unblocks or deletes accounts.
  2. Administrator opens **All Courses / Exams Oversight / Live Sessions / Question Bank** to manage any platform content.
  3. Administrator opens **Reports & Audit**, reviews summary cards, course performance, top students, audit log and exports the course table as CSV.
- **Alternate flows:** attempting to block/demote/delete own account or last active admin → 400; deleting a teacher with courses → 409; duplicate email → 409; non-admin access → 403.
- **Postconditions:** account and content changes take effect immediately (blocked user's existing token is rejected on next request); audit log records changes.

### 5.9 UC-07 Global role-aware search
- **Actors:** Student, Teacher, Administrator.
- **Preconditions:** user is authenticated.
- **Main flow:**
  1. User types at least two characters in the header search box; the UI debounces ~260 ms and calls `GET /api/search?q=…`.
  2. Backend searches only within the caller's scope: students → published courses, plus exams/live sessions for enrolled courses; teachers → own courses/exams/live sessions and own questions; administrators → everything plus the user directory.
  3. Results are returned grouped (`courses`, `exams`, `live_sessions`, `questions`, `users`) with counts, subtitles and links; the UI renders the panel and navigates when a result is clicked.
- **Alternate flows:** fewer than two characters → empty result without an API call; no matches → "No matches" guidance; API error → panel fails silently without breaking navigation.
- **Postconditions:** none persisted; draft courses, other teachers' content and admin-only directories never appear for unauthorised roles.

---

## 6. Data Dictionary (summary)

A complete physical data dictionary for all **17 tables** is provided in D-2 (Section 4.5). The core structures are summarised here.

### 6.1 Data stores

| Table | Purpose | Key relationships |
|---|---|---|
| `users` | All accounts (student, teacher, admin) | 1:N courses (teacher), enrollments, questions, exams, live sessions, announcements, discussions, messages, audit logs |
| `courses` | Course catalogue and ownership | FK `teacher_id → users.id`; 1:N chapters, enrollments, questions, exams, live sessions, announcements, discussions |
| `enrollments` | Student ↔ course membership | FK `course_id → courses.id`, `student_id → users.id`; UNIQUE(course_id, student_id) |
| `chapters` | Ordered learning material per course, incl. optional downloadable PPT/PDF material | FK `course_id → courses.id` |
| `questions` | Reusable question bank entries | FK `course_id → courses.id`, `teacher_id → users.id`; 1:N question_options, exam_questions, attempt_answers |
| `question_options` | One row per choice option | FK `question_id → questions.id`; UNIQUE(question_id, option_key) |
| `exams` | Exam definition and schedule | FK `course_id → courses.id`, `teacher_id → users.id`; includes `results_released` release gate; 1:N exam_questions, exam_attempts |
| `exam_questions` | Exam ↔ question join with points/order | FK `exam_id → exams.id`, `question_id → questions.id`; UNIQUE(exam_id, question_id) |
| `exam_attempts` | One attempt per student per exam | FK `exam_id → exams.id`, `student_id → users.id`, `graded_by → users.id`; UNIQUE(exam_id, student_id) |
| `attempt_answers` | Per-question answer and grade | FK `attempt_id → exam_attempts.id`, `question_id → questions.id`; UNIQUE(attempt_id, question_id) |
| `live_sessions` | Scheduled/live/ended virtual classes | FK `course_id → courses.id`, `teacher_id → users.id`; 1:N live_messages, live_participant_states |
| `live_participant_states` | Per-session microphone, camera and hand-raise state for a participant | FK `session_id → live_sessions.id`, `user_id → users.id`; UNIQUE(session_id, user_id) |
| `live_messages` | Chat, questions and host answers | FK `session_id → live_sessions.id`, `user_id → users.id` |
| `announcements` | Course news posts | FK `course_id → courses.id`, `author_id → users.id` |
| `discussions` | Course discussion threads | FK `course_id → courses.id`, `author_id → users.id`; 1:N discussion_replies |
| `discussion_replies` | Replies to discussions | FK `discussion_id → discussions.id`, `author_id → users.id` |
| `audit_logs` | Traceable record of key actions | FK `user_id → users.id` (SET NULL) |

### 6.2 Example: `users` data dictionary

| Field | Meaning | Type | Length | Constraints |
|---|---|---|---|---|
| `id` | Unique user identifier | INTEGER | — | PK, auto-increment |
| `email` | Login email (normalised lowercase) | VARCHAR | 120 | UNIQUE, NOT NULL, indexed |
| `password_hash` | bcrypt hash (`$2b$...`) | VARCHAR | 255 | NOT NULL; never serialized |
| `full_name` | Display name | VARCHAR | 80 | NOT NULL, 2–80 chars |
| `role` | Account role | VARCHAR | 20 | CHECK IN (`student`,`teacher`,`admin`), indexed |
| `status` | Account state | VARCHAR | 20 | CHECK IN (`active`,`blocked`), default `active` |
| `student_no` | Student number | VARCHAR | 40 | UNIQUE, NULL for teachers/admins |
| `bio` | Short biography | VARCHAR | 300 | NOT NULL, default `''` |
| `avatar_color` | Avatar gradient theme key | VARCHAR | 20 | NOT NULL, default `indigo` |
| `created_at` | Creation timestamp (UTC) | DATETIME | — | NOT NULL, default now |
| `updated_at` | Last update timestamp (UTC) | DATETIME | — | NOT NULL, updated on change |

### 6.3 Example: `exam_attempts` data dictionary

| Field | Meaning | Type | Constraints |
|---|---|---|---|
| `id` | Attempt identifier | INTEGER | PK, auto-increment |
| `exam_id` | Exam being attempted | INTEGER | FK → `exams.id` ON DELETE CASCADE, NOT NULL |
| `student_id` | Student who owns the attempt | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL |
| `started_at` | Attempt start (UTC) | DATETIME | NOT NULL |
| `expires_at` | Server-computed deadline | DATETIME | NOT NULL |
| `submitted_at` | Submission timestamp | DATETIME | NULL until submitted |
| `status` | `in_progress` / `submitted` / `graded` | VARCHAR(20) | CHECK, NOT NULL, indexed |
| `objective_score` | Auto-graded points | DOUBLE | NOT NULL, default 0 |
| `subjective_score` | Manually awarded short-answer points | DOUBLE | NOT NULL, default 0 |
| `score` | Total points (objective + subjective) | DOUBLE | NOT NULL, default 0 |
| `tab_switch_count` | Integrity signal from focus mode | INTEGER | NOT NULL, default 0 |
| `graded_by` | Teacher/admin who finalized grading | INTEGER | FK → `users.id` ON DELETE SET NULL |
| `graded_at` | Finalization timestamp | DATETIME | NULL |
| — | Uniqueness rule | — | UNIQUE(`exam_id`, `student_id`) — one attempt per student per exam |

### 6.4 Example: `live_participant_states` data dictionary (new in 1.1)

| Field | Meaning | Type | Constraints |
|---|---|---|---|
| `id` | State row identifier | INTEGER | PK, auto-increment |
| `session_id` | Live session the participant is in | INTEGER | FK → `live_sessions.id` ON DELETE CASCADE, NOT NULL, indexed |
| `user_id` | Participant (host teacher or enrolled student) | INTEGER | FK → `users.id` ON DELETE CASCADE, NOT NULL, indexed |
| `is_muted` | Microphone muted state (default `false`) | BOOLEAN | NOT NULL |
| `is_video_on` | Camera enabled state (default `true`) | BOOLEAN | NOT NULL |
| `hand_raised` | Raised-hand flag (default `false`) | BOOLEAN | NOT NULL |
| `updated_at` | Last state change timestamp (UTC) | DATETIME | NOT NULL |
| — | Uniqueness rule | — | UNIQUE(`session_id`, `user_id`) — one state row per participant per session |

The `exams` table also gains `results_released BOOLEAN NOT NULL DEFAULT false`; while false, student-facing serializers suppress scores and answer review for that exam.

---

## 7. Assumptions, Constraints and Dependencies

### 7.1 Assumptions
- A single institution uses one StarClass deployment; email addresses are unique campus-wide.
- Students have a modern browser (Chrome/Edge/Firefox/Safari) with local storage enabled.
- Server time is authoritative for all exam and live-session windows; clients may have skewed clocks and the UI compensates using `server_now`.
- The demo runs locally on one machine (backend port 5050, frontend port 5173). The backend default port is 5050 to avoid conflicts with other local services.

### 7.2 Constraints
- **Course rules:** full-stack separation with REST/JSON, JWT + bcrypt, relational database in 3NF with ≥ 5 linked tables and enforced FKs, ≥ 12 documented endpoints, ≥ 3 core modules with CRUD, ≥ 5 frontend pages, ≥ 15 functional cases, ≥ 5 unit tests, English documentation, ≥ 20 Git commits by all four members.
- **Implementation stack chosen:** React 18 + Vite + Ant Design + Axios + Recharts (frontend); Flask 3.1 + SQLAlchemy + bcrypt + PyJWT + Flasgger (backend); SQLite for zero-configuration demo with MySQL 8 reference DDL; pytest and Playwright for testing.
- **Time:** project training runs across 16 sessions; the delivered application represents the complete baseline scope.

### 7.3 Dependencies
- Python 3.11+, pip packages in `backend/requirements.txt`.
- Node.js 18+ (tested on Node 20.18.1) and npm for the frontend build.
- Chrome/Edge for Playwright E2E evidence (optional for running the app).
- No external CDN, cloud service, email provider or payment provider is required at runtime.

---

## 8. Traceability Matrix (summary)

| Requirement group | Backend module / endpoints | Data tables | UI screens | Primary verification |
|---|---|---|---|---|
| FR-AUTH-01..09 | `controllers/auth_controller.py`, `services/auth_service.py`, `security.py` — `/api/auth/*` | `users`, `audit_logs` | Login, Register, Profile | `test_api_auth.py`, `test_unit_security.py`, E2E-01/02 |
| FR-CRS-01..10 | `courses_controller.py`, `course_service.py` — `/api/courses*`, `/api/chapters*`, `/api/announcements*`, `/api/discussions*` | `courses`, `enrollments`, `chapters`, `announcements`, `discussions`, `discussion_replies` | Landing, Catalog, My Courses, Course Detail, Manage Courses, Manage Course | `test_api_courses.py`, `test_api_rbac.py`, E2E-03..05 |
| FR-QB-01..08 | `questions_controller.py`, `question_service.py`, `/api/questions*` | `questions`, `question_options`, `exam_questions` | Question Bank + drawer | `test_api_questions.py`, E2E-07 |
| FR-EXM-01..26 | `exams_controller.py`, `exam_service.py`, `grading.py` — `/api/exams*`, `/api/attempts*` | `exams` (incl. `results_released`), `exam_questions`, `exam_attempts`, `attempt_answers` | Exam Center, Take Exam, Results, Attempt Result (incl. withheld lock), Manage Exams, Exam Builder, Exam Attempts (monitor / release) | `test_api_exams.py`, `test_unit_grading.py`, E2E-06, E2E-09..12 |
| FR-LIVE-01..11 | `live_controller.py`, `live_service.py` — `/api/live-sessions*` | `live_sessions`, `live_messages`, `live_participant_states` | Live Sessions, Live Room (stage controls, People moderation), Manage Live | `test_api_live_admin.py`, E2E-13..15 |
| FR-DASH-01..04 | `public_controller.py`, `dashboard_service.py` — `/api/dashboard`, `/api/notifications`, `/api/public/overview` | aggregates over all tables (withheld results masked) | Landing, three dashboards, Notifications | `test_api_dashboard.py`, E2E-02/19 |
| FR-ADM-01..07 | `admin_controller.py`, `admin_service.py` — `/api/admin/*` | `users`, `courses`, `exam_attempts`, `audit_logs` | Admin Users, Admin Reports, Manage pages | `test_api_live_admin.py`, `test_api_rbac.py`, E2E-17/18/20 |
| FR-SYS-01..06 | `docs.py`, `responses.py`, `errors.py`, `seed.py`, `search_service.py`, `public_controller.py` | all tables | Swagger UI, error pages, global header search, seed demo | `test_api_dashboard.py`, `test_api_search_and_catalog.py`, pytest health, E2E-16/21 |

---

## 9. Glossary

| Term | Meaning |
|---|---|
| **API** | Application Programming Interface — here, the REST/JSON endpoints under `/api`. |
| **Attempt** | One student's run through an exam; unique per (exam, student). |
| **Autosave** | Debounced server persistence of in-progress exam answers as draft `attempt_answers` rows so work survives refresh/device changes and teachers can monitor or force-submit. |
| **Force submit** | Teacher control that finalises an in-progress attempt immediately from its autosaved answers. |
| **Results withheld / released** | Per-exam `results_released` flag; while withheld, students only see that their submission was received, not scores or answers. |
| **Global search** | Header search returning grouped results scoped to the caller's role and enrolment. |
| **Participant state** | Synchronised microphone, camera and raised-hand flags stored per live session and participant in `live_participant_states`. |
| **Auto-grading** | Immediate server-side scoring of objective questions (single/multiple choice, true/false). |
| **bcrypt** | Adaptive password-hashing function with a unique salt per password. |
| **CRUD** | Create, Read, Update, Delete. |
| **CORS** | Cross-Origin Resource Sharing — browser policy allowing the SPA on port 5173 to call the API on port 5050. |
| **Draft / Published / Closed** | Exam lifecycle states; a draft is invisible to students. |
| **Envelope** | Unified response shape `{code, message, data}`. |
| **ER diagram** | Entity-Relationship diagram showing tables, keys and cardinalities. |
| **FK / PK** | Foreign Key / Primary Key. |
| **JWT** | JSON Web Token — signed (HS256) stateless bearer token containing user id, role, name and expiry. |
| **Live session** | Scheduled virtual classroom with waiting room, live stage, chat and Q&A. |
| **Owner** | The teacher who created a course/exam/live session; administrators override ownership. |
| **RBAC** | Role-Based Access Control — student, teacher, admin. |
| **REST** | Representational State Transfer — resource URLs + HTTP verbs + JSON. |
| **Short answer** | Free-text question manually graded by the teacher with optional feedback. |
| **3NF** | Third Normal Form — 1NF + no partial dependency + no transitive dependency. |
| **UTC** | Coordinated Universal Time; stored in DB, rendered in local time by the browser. |

---

## 10. Approval

| Role | Name | Student ID | Signature | Date |
|---|---|---|---|---|
| **Team Leader — Architecture, Backend & Release** | **Khattak Naid Khan** | **202353080141** | ______________ | 2026-12-23 |
| Team Member — Database & Backend QA | Mubashir Ali | 202353080133 | ______________ | 2026-12-23 |
| Team Member — Frontend & UX | Musab Khan | 202353080123 | ______________ | 2026-12-23 |
| Team Member — Documentation, Presentation & QA | Shah Daud | 202353080169 | ______________ | 2026-12-23 |
| Course Instructor | ______________________ | — | ______________ | ______________ |

*End of D-1 Software Requirements Specification — StarClass v1.3 · Team Leader Khattak Naid Khan (202353080141) · github.com/NaidKhan*

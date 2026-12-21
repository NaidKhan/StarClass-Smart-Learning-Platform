# Software Requirements Specification (SRS)
## StarClass — Smart Learning Platform (Chaoxing-inspired)

| Field | Value |
|---|---|
| **Deliverable** | D-1 — Software Requirements Specification |
| **Course** | Software Project Development Training (32 academic hours · 16 sessions) |
| **Topic** | T-08 Online Quiz & Self-Assessment Tool — extended to a Chaoxing-style learning platform |
| **Project name** | StarClass — Smart Learning Platform |
| **Version** | 1.0 (Requirements baseline) |
| **Date** | December 23, 2026 |
| **Team** | StudentID1 — Member A (Backend, Database, Testing) · StudentID2 — Member B (Frontend, UX, Documentation) *(replace placeholders with your real names and IDs before submission)* |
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
4. **Online examinations** — exam creation and scheduling, exam builder (add/remove/reorder questions, set points), publish/close lifecycle, timed student delivery, countdown timer, auto-save draft, tab-switch tracking, auto-submit on expiry, automatic grading of objective questions, manual grading of short answers with feedback, detailed results and analytics.
5. **Live virtual classroom** — scheduling live sessions with unique meeting codes, waiting room with countdown, host start/end controls, live stage, participant list, real-time chat, Q&A thread with host answers, read-only history after the session ends.
6. **Dashboards and notifications** — separate student, teacher and administrator dashboards with role-specific statistics and charts; role-aware notification feed.
7. **Administration** — user management (create, edit, block/unblock, reset password, delete), oversight of all courses, exams, live sessions and questions, platform reports with CSV export, audit log.
8. **API documentation** — OpenAPI 3.0 contract (48 paths, 70 operations) served through a local Swagger UI and a Postman collection.

**Out of scope for this release:**

- real-time video/audio streaming (WebRTC) and screen sharing — the live stage is a simulated classroom with real chat/Q&A; audio/video controls are clearly labelled as simulated;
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
| Start / submit exam attempt | ✓ (enrolled, open window) | — | — |
| View own attempts / results | ✓ | — | ✓ (any attempt) |
| View all attempts of an exam, analytics, grade short answers | — | ✓ (own exams) | ✓ |
| Create / update / delete live session | — | ✓ (own courses) | ✓ |
| Start / end live session | — | ✓ (host) | ✓ |
| Join live room, read chat history, send chat/question | ✓ (enrolled course) | ✓ (host) | ✓ |
| Post official answer in Q&A | — | ✓ (host) | ✓ |
| View dashboard | student dashboard | teacher dashboard | admin dashboard |
| View notifications | own feed | own feed | own feed |
| Manage users (create, edit, block, delete, reset password) | — | — | ✓ |
| View platform reports and audit log | — | — | ✓ |
| Access another user's private data | — | — | ✓ (admin only) |

**Security rule:** every protected API endpoint validates the JWT and role before executing business logic, and every ownership rule is enforced **server-side** — hiding a button in the UI is only a convenience, never the security boundary.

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
| FR-CRS-07 | M | Course owners/administrators shall be able to create, update and delete **chapters** with title, notes, optional resource URL (http/https only) and order index. |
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
| FR-EXM-16 | M | Short-answer responses shall not be auto-graded. If an exam contains at least one short-answer question, the attempt status shall become `submitted` (pending review) with the objective score visible; otherwise it becomes `graded`. |
| FR-EXM-17 | M | Exam owners/administrators shall see an attempts table with analytics: total/submitted/graded/pending/in-progress counts, average score and percentage, highest/lowest percentage, pass rate and pass count. |
| FR-EXM-18 | M | A teacher/administrator shall grade every short-answer response with `points_awarded` between 0 and the question's maximum (0.5 steps supported) and optional feedback (≤ 2000 characters). Partial credit is allowed; `is_correct` is true only when full points are awarded. |
| FR-EXM-19 | M | Grading shall be atomic per attempt: the API validates all grades first (including that every short-answer row is covered) and rejects incomplete or out-of-range requests with HTTP 400; after grading, the attempt status becomes `graded`, `score = objective_score + subjective_score`, and `graded_by`/`graded_at` are recorded. |
| FR-EXM-20 | M | Result detail shall return the score breakdown, per-question review, the student's answers, teacher feedback and explanation. Correct answers/option correctness shall be shown only when the exam's `show_answers` flag is true (or to staff); otherwise they shall be hidden while still showing the student's own answers and score. |
| FR-EXM-21 | M | Students shall have a Results page listing their attempts with status, score, percentage, pass/fail and links to detailed review; a pass is `percentage >= pass_score` for graded attempts. |

### 3.5 Live sessions (FR-LIVE)

| ID | Priority | Requirement |
|---|---|---|
| FR-LIVE-01 | M | Teachers (own courses) and administrators shall be able to schedule a live session with title, description, course, start time and end time; the system shall generate a unique meeting code in the format `SC-XXXXXX`. |
| FR-LIVE-02 | M | A live session shall follow the status lifecycle `scheduled → live → ended`. Starting a session sets the status to `live`, adjusts past times if the host starts early/late, and posts a welcome message. Ending sets `ended`, clamps `end_at`, posts a closing message, and makes chat read-only. Ended sessions cannot be restarted. |
| FR-LIVE-03 | M | Only the host teacher (owner) or an administrator may update, delete, start or end a live session. A live session cannot be deleted until it is ended (HTTP 409). |
| FR-LIVE-04 | M | Only the host teacher, administrators and students enrolled in the session's course may view a live session, read messages or join the live room. |
| FR-LIVE-05 | M | During a `live` session, participants may send chat messages and questions (1–500 characters). Only the host/administrator may post messages of type `answer`. Sending when the session is not live shall return HTTP 409. |
| FR-LIVE-06 | M | The live room UI shall poll new messages (`after_id`) approximately every 2.2 seconds and session status every 5 seconds, merging messages without duplicates; the chat panel shall support Chat, Q&A and People tabs with counts. |
| FR-LIVE-07 | M | The live room shall show a waiting room with countdown for scheduled sessions, a dark live stage with presenter card and simulated controls for live sessions, and an ended summary with read-only chat history for ended sessions. |
| FR-LIVE-08 | S | The People tab shall list the host and all enrolled students, marking the host and students who have posted in chat as active. |
| FR-LIVE-09 | S | Students shall be able to raise/lower a hand (simulated) and copy the meeting code; the host shall be able to start/end the session from the room. |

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
| FR-SYS-04 | M | The API shall be documented with an OpenAPI 3.0 contract served in a local Swagger UI at `/api/docs/` and as raw YAML at `/api/openapi.yaml`. |
| FR-SYS-05 | S | The project shall include a seed script that creates realistic demo data (accounts, 7 published + 1 draft courses, 50 questions, 10 exams, 9 live sessions, attempts, announcements, discussions and audit logs) with dates relative to the current time. |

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
| NFR-COMP-01 | Compatibility | The frontend and backend shall be fully separated; the frontend is a React SPA consuming only REST/JSON; no server-side template rendering (Jinja) is used. | Architecture review; Flask returns JSON only. |
| NFR-UX-01 | Usability | The UI shall be responsive and usable at **1280 px desktop width** and above, and adapt down to tablet/mobile widths for the landing, auth, dashboard, catalog and live-room pages. | Manual/Playwright checks at 1440, 1280 and 390 px. |
| NFR-UX-02 | Usability | Every asynchronous view shall show loading states, friendly error messages and empty states with a clear next action; forms shall validate before submission and keep user input on error. | UI review + screenshots; Playwright E2E. |
| NFR-UX-03 | Usability | Destructive actions (delete, close/end, leave course, block) shall require a confirmation dialog; primary navigation shall be available for every role. | UI review; screenshots. |
| NFR-PERF-01 | Performance | API responses for the seeded dataset (45 accounts, 50 questions, 10 exams, 133 enrollments) should complete well under 2 seconds on localhost; the initial landing overview should load within 2 seconds locally. | Manual timing and browser network panel. |
| NFR-PERF-02 | Performance | List endpoints shall be paginated (default 12 items, max 100 per page) to keep responses bounded as data grows. | API parameter validation and tests. |
| NFR-REL-01 | Reliability | Database foreign keys shall be enforced (`PRAGMA foreign_keys=ON` for SQLite); referential actions shall prevent orphan rows. | Schema review; ER diagram; DB inspection. |
| NFR-REL-02 | Reliability | Grading and exam finalisation shall be atomic; invalid/incomplete grading requests shall not partially modify answers. | API tests (missing/extra/invalid grades); transaction handling. |
| NFR-REL-03 | Reliability | Time-dependent logic (exam windows, duration, live status) shall use server-side UTC time; the student timer shall be adjusted with the server clock offset. | API tests; exam timer implementation. |
| NFR-MAINT-01 | Maintainability | The backend shall follow a layered structure (controllers → services → repositories → models) with meaningful English names and comments; configuration shall be environment-driven. | Code review; folder structure. |
| NFR-MAINT-02 | Maintainability | The project shall include README, `.env.example`, schema files, seed script, OpenAPI contract, Postman collection and run scripts. | Deliverable checklist. |
| NFR-TEST-01 | Testability | The project shall include at least 15 functional test cases executed with results and at least 5 unit tests; the implemented suite exceeds these minimums (57 automated tests + Playwright E2E). | D-3 test report and logs. |
| NFR-TEST-02 | Traceability | Requirements shall be traceable to design, API endpoints, database tables and test cases. | Traceability matrix in this SRS, D-2 and D-3. |
| NFR-DATA-01 | Data integrity | The database schema shall be in Third Normal Form (3NF) with at least 5 related tables and enforced foreign keys; the implementation uses 16 tables. | ER diagram, 3NF justification, `schema.sql`. |
| NFR-GIT-01 | Process | Development shall use Git with at least 20 meaningful commits and both team members contributing. | `git log --stat` (see README for the author placeholder note). |

---

## 5. Use Cases

### 5.1 Use case diagram

![StarClass Use Case Diagram](diagrams/use-case.png)

*Figure 5.1 — Use case diagram. The dashed «extend» relationship shows auto-submit on timeout extending "Take timed exam"; all protected use cases «include» JWT verification and RBAC.*

### 5.2 Use case summary

| ID | Use case | Primary actor(s) | Related requirements |
|---|---|---|---|
| UC-01 | Register / Log in | Visitor, Student, Teacher, Admin | FR-AUTH-01..07 |
| UC-02 | Browse catalog and enroll in a course | Student | FR-CRS-01, 04, 05 |
| UC-03 | Take a timed exam | Student | FR-EXM-07..16, 20, 21 |
| UC-04 | Create exam and grade short answers | Teacher | FR-QB, FR-EXM-01..06, 17..19 |
| UC-05 | Host a live session | Teacher, Student (participant) | FR-LIVE-01..09 |
| UC-06 | Manage users and view platform reports | Administrator | FR-ADM-01..07, FR-DASH-03, 04 |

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
  4. Answers are stored in React state and mirrored to local storage; answered count updates.
  5. Student clicks **Submit exam** → confirmation modal summarises answered/unanswered/flagged counts → **Submit now**.
  6. System normalises answers, auto-grades objective questions, stores one `attempt_answers` row per exam question, computes `objective_score`, sets status `submitted` if any short-answer question exists, otherwise `graded`, and returns the result detail.
  7. UI navigates to the result page; if short answers exist, the result is marked pending review until the teacher grades it.
- **Alternate flows / extensions:**
  - *Extend A (timeout):* countdown reaches 00:00 → UI automatically submits answers; late manual submissions still accepted for an in-progress attempt.
  - *Extend B (refresh):* reloading resumes the same attempt and restores local answers.
  - *Extension C (tab switch):* document visibility becomes hidden → tab switch counter increments and a warning is shown; count is submitted with the attempt.
  - Exam not started yet / ended / closed → 409 with explanatory message; already submitted → 409; not enrolled → 403.
- **Postconditions:** attempt row finalized; objective score computed; pending short answers appear in the teacher's grading queue.
- **Includes:** UC-01 (JWT verification) implicitly on every request.

### 5.6 UC-04 Create exam and grade short answers
- **Actors:** Teacher (primary), Administrator (alternate).
- **Preconditions:** teacher is logged in and owns the course.
- **Main flow:**
  1. Teacher creates questions in the **Question Bank** (course, type, difficulty, stem, options/correct answer, explanation).
  2. Teacher opens **Exams & Grading → New exam**, fills title/course/window/duration/pass score/settings; the exam is created as `draft` and the builder opens.
  3. In the builder, teacher adds questions from the same course's bank, sets points and order, and removes/reorders as needed.
  4. Teacher clicks **Publish exam**; system verifies at least one question and a future end time, then exposes the exam to enrolled students.
  5. When students submit, pending attempts appear in the grading queue; teacher opens **Attempts & grading**, selects a pending attempt and reviews each answer (correctness, student answer, model answer for short answers).
  6. Teacher enters points (0..max) and feedback for **every** short-answer response; system validates all grades, recomputes total score, marks the attempt `graded`, records grader and timestamp, writes an audit entry.
  7. Student sees the updated score, pass/fail and feedback in **My Results**.
- **Alternate flows:** publish without questions or past end → 400; edit/add/remove question after an attempt exists → 409; grade out of range or missing a short answer → 400; non-owner teacher → 403.
- **Postconditions:** exam lifecycle updated; attempt graded; analytics and dashboards refreshed.

### 5.7 UC-05 Host a live session
- **Actors:** Teacher/Host (primary), Student (participant), Administrator (moderator).
- **Preconditions:** teacher owns the course; student is enrolled in the course.
- **Main flow:**
  1. Teacher opens **Live Sessions → Schedule session**, enters title, course, description and time range; system generates a unique code `SC-XXXXXX`.
  2. Students see the scheduled session in **Live Sessions** and may enter the waiting room, which shows a live countdown.
  3. Host opens the room and clicks **Start session now**; status becomes `live`, welcome message posted, host sees the live stage; students' rooms update through polling.
  4. Participants send chat messages; students post questions in the **Q&A** tab; host replies with official answers.
  5. Host clicks **End session** and confirms; status becomes `ended`, closing message posted, UI switches to ended summary; chat becomes read-only.
- **Alternate flows:** non-host attempts to start/end/post answer/delete → 403; posting while scheduled or ended → 409; deleting a live session → 409; unenrolled user → 403.
- **Postconditions:** session `ended`; full message history persisted and readable.

### 5.8 UC-06 Manage users and view platform reports
- **Actors:** Administrator.
- **Preconditions:** administrator is logged in.
- **Main flow:**
  1. Administrator opens **User Management**, searches/filters users, creates accounts (any role) with a temporary password, edits profile/role/status, resets passwords, blocks/unblocks or deletes accounts.
  2. Administrator opens **All Courses / Exams Oversight / Live Sessions / Question Bank** to manage any platform content.
  3. Administrator opens **Reports & Audit**, reviews summary cards, course performance, top students, audit log and exports the course table as CSV.
- **Alternate flows:** attempting to block/demote/delete own account or last active admin → 400; deleting a teacher with courses → 409; duplicate email → 409; non-admin access → 403.
- **Postconditions:** account and content changes take effect immediately (blocked user's existing token is rejected on next request); audit log records changes.

---

## 6. Data Dictionary (summary)

A complete physical data dictionary for all 16 tables is provided in D-2 (Section 4.5). The core structures are summarised here.

### 6.1 Data stores

| Table | Purpose | Key relationships |
|---|---|---|
| `users` | All accounts (student, teacher, admin) | 1:N courses (teacher), enrollments, questions, exams, live sessions, announcements, discussions, messages, audit logs |
| `courses` | Course catalogue and ownership | FK `teacher_id → users.id`; 1:N chapters, enrollments, questions, exams, live sessions, announcements, discussions |
| `enrollments` | Student ↔ course membership | FK `course_id → courses.id`, `student_id → users.id`; UNIQUE(course_id, student_id) |
| `chapters` | Ordered learning material per course | FK `course_id → courses.id` |
| `questions` | Reusable question bank entries | FK `course_id → courses.id`, `teacher_id → users.id`; 1:N question_options, exam_questions, attempt_answers |
| `question_options` | One row per choice option | FK `question_id → questions.id`; UNIQUE(question_id, option_key) |
| `exams` | Exam definition and schedule | FK `course_id → courses.id`, `teacher_id → users.id`; 1:N exam_questions, exam_attempts |
| `exam_questions` | Exam ↔ question join with points/order | FK `exam_id → exams.id`, `question_id → questions.id`; UNIQUE(exam_id, question_id) |
| `exam_attempts` | One attempt per student per exam | FK `exam_id → exams.id`, `student_id → users.id`, `graded_by → users.id`; UNIQUE(exam_id, student_id) |
| `attempt_answers` | Per-question answer and grade | FK `attempt_id → exam_attempts.id`, `question_id → questions.id`; UNIQUE(attempt_id, question_id) |
| `live_sessions` | Scheduled/live/ended virtual classes | FK `course_id → courses.id`, `teacher_id → users.id`; 1:N live_messages |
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

---

## 7. Assumptions, Constraints and Dependencies

### 7.1 Assumptions
- A single institution uses one StarClass deployment; email addresses are unique campus-wide.
- Students have a modern browser (Chrome/Edge/Firefox/Safari) with local storage enabled.
- Server time is authoritative for all exam and live-session windows; clients may have skewed clocks and the UI compensates using `server_now`.
- The demo runs locally on one machine (backend port 5050, frontend port 5173). The backend default port is 5050 to avoid conflicts with other local services.

### 7.2 Constraints
- **Course rules:** full-stack separation with REST/JSON, JWT + bcrypt, relational database in 3NF with ≥ 5 linked tables and enforced FKs, ≥ 12 documented endpoints, ≥ 3 core modules with CRUD, ≥ 5 frontend pages, ≥ 15 functional cases, ≥ 5 unit tests, English documentation, ≥ 20 Git commits by both members.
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
| FR-EXM-01..21 | `exams_controller.py`, `exam_service.py`, `grading.py` — `/api/exams*`, `/api/attempts*` | `exams`, `exam_questions`, `exam_attempts`, `attempt_answers` | Exam Center, Take Exam, Results, Attempt Result, Manage Exams, Exam Builder, Exam Attempts | `test_api_exams.py`, `test_unit_grading.py`, E2E-06, E2E-08..11 |
| FR-LIVE-01..09 | `live_controller.py`, `live_service.py` — `/api/live-sessions*` | `live_sessions`, `live_messages` | Live Sessions, Live Room, Manage Live | `test_api_live_admin.py`, E2E-12/13 |
| FR-DASH-01..04 | `public_controller.py`, `dashboard_service.py` — `/api/dashboard`, `/api/notifications`, `/api/public/overview` | aggregates over all tables | Landing, three dashboards, Notifications | `test_api_dashboard.py`, E2E-04/14/18 |
| FR-ADM-01..07 | `admin_controller.py`, `admin_service.py` — `/api/admin/*` | `users`, `courses`, `exam_attempts`, `audit_logs` | Admin Users, Admin Reports, Manage pages | `test_api_live_admin.py`, `test_api_rbac.py`, E2E-15..17 |
| FR-SYS-01..05 | `docs.py`, `responses.py`, `errors.py`, `seed.py` | all tables | Swagger UI, error pages, seed demo | `test_api_dashboard.py`, pytest health, OpenAPI check |

---

## 9. Glossary

| Term | Meaning |
|---|---|
| **API** | Application Programming Interface — here, the REST/JSON endpoints under `/api`. |
| **Attempt** | One student's run through an exam; unique per (exam, student). |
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

| Role | Name (placeholder) | Signature | Date |
|---|---|---|---|
| Team Member A — Backend/Database | Student A (StudentID1) | ______________ | 2026-12-23 |
| Team Member B — Frontend/UX | Student B (StudentID2) | ______________ | 2026-12-23 |
| Course Instructor | ______________________ | ______________ | ______________ |

*End of D-1 Software Requirements Specification — StarClass v1.0.*

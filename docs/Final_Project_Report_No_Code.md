# StarClass — Final Project Report

## Smart Learning Platform · Software Project Development Training · Topic T-08 Extended

## Abstract

StarClass is a complete web-based learning platform that we built for our Software Project Development Training course. The project started from Topic T-08, "Online Quiz and Self-Assessment Tool", but we extended it into a full learning environment inspired by Chaoxing (SuperStar Learning). Students can browse and join courses, read chapter notes, download lecture slides, take timed exams, check their results and join live virtual classrooms. Teachers can manage their courses, build a reusable question bank, create exams, watch students while they are taking an exam, extend time, force-submit an attempt and decide when results are released. Administrators can manage all accounts, see reports and follow an audit trail of important actions.

The system is built as two separate applications. The front end is a single-page application made with React 18, Vite and Ant Design. The back end is a Flask REST API with SQLAlchemy and a relational database in Third Normal Form (3NF). We used SQLite for the local demo and also wrote a MySQL 8 script for future use. Passwords are hashed with bcrypt, and protected API routes use JSON Web Tokens (JWT) and role-based access control. The final seed database contains 47 accounts, 13 courses (12 published and 1 draft), 85 questions, 29 exams, 14 live sessions and 56 chapters. Every chapter has a real five-slide PowerPoint deck that students can download.

We tested the project carefully. All 72 backend tests pass (16 unit tests and 56 API tests), all 21 Playwright browser flows pass, and all 32 documented functional test cases pass after fixing 12 real bugs. The code, tests, reports, presentation decks and full Git history are included in our submission, and the complete project is ready for GitHub at **github.com/NaidKhan/StarClass-Smart-Learning-Platform**. The report explains what we built, how we divided the work, how the system is designed, what we tested, what went wrong along the way and what we would improve next.

**Key words:** learning platform, online exam, teacher controls, live classroom, REST API, React, Flask, 3NF database, JWT, GitHub, software engineering.

## Acknowledgements

We would like to express our sincere thanks to our course instructor, **Prof. Tan Ling (谈玲)**, for her teaching, patience and guidance during this course. Professor Tan Ling is a Professor and Supervisor of Doctorate Candidates at the School of Computer Science and Software (Public Computer Teaching Department), NUIST. Her research covers Artificial Intelligence, Intelligent IoT, Computer Vision, Deep Learning and Meteorological Big Data. Her clear explanations, thoughtful feedback and encouragement helped us turn a simple course topic into a working platform and taught us how to work as a real software team. We are grateful for everything she shared with us.

<figure class="fig prof-fig">
  <img src="assets/team/prof_tan_ling.png" alt="Prof. Tan Ling">
  <figcaption><b>Prof. Tan Ling (谈玲)</b> — Course Instructor, Software Project Development Training, NUIST.</figcaption>
</figure>

We also thank our classmates who tested the application, asked useful questions during the rehearsal and gave us honest feedback, and we thank each member of our team for the time and effort they put into this project.

## Table of Contents

<div id="toc-placeholder"></div>

## 1. Introduction

### 1.1 Background and the problem

When we started this course, we looked around our own study life and noticed a simple problem: the tools we use every day are scattered. Lecture slides are shared in a chat group, quizzes are in a form website, live classes happen in a meeting app, and marks are kept in a spreadsheet. Because everything is in a different place, students miss deadlines and cannot easily see their progress. Teachers repeat the same marking work and have no easy way to watch students during an exam. Administrators have no single view of what is happening on the platform.

Chaoxing (SuperStar Learning) is a popular example of a platform that brings these things together. We liked the idea, so we chose **Topic T-08: Online Quiz and Self-Assessment Tool** and extended it into a role-based learning platform called **StarClass**. The name comes from the idea of a bright, star-like learning space where every role has its own clear workspace.

### 1.2 What StarClass does

StarClass has three workspaces: **Student**, **Teacher** and **Administrator**. Each role logs in through the same page, but sees different menus, pages and data. The most important features are:

- **Courses and learning material:** course catalog, search and filters, enrollment, chapters with notes, useful links, announcements, discussions and downloadable chapter slides.
- **Question bank and exams:** single choice, multiple choice, true/false and short-answer questions; timed exams; automatic marking for objective questions; manual marking for short answers; and a complete workflow from draft to published to closed.
- **Teacher-controlled exams:** while a student is taking an exam, answers are saved to the server. The teacher sees live attempts, can add five minutes, can force-submit from the saved answers and can decide when results are released or hidden.
- **Live virtual classroom:** scheduled sessions, waiting room, live stage, chat, questions and answers, participant list, and real microphone, camera and raise-hand state that is shared with every participant. The host can also mute a student, turn off a camera or use "Mute all".
- **Role-aware global search:** a search box in the top bar that returns only what the signed-in user is allowed to see.
- **Administration:** account management, course and exam oversight, reports with charts, CSV export, and an audit log.
- **Phone and laptop access:** both the API and the front end listen on the local network, so a phone on the same Wi-Fi can open the app by using the laptop's IP address.

### 1.3 Project objectives

We set six clear objectives for the project:

1. Build a complete full-stack application with a React front end and a Flask REST API, following the course rule of strict frontend/backend separation.
2. Implement secure authentication with JWT, bcrypt and role-based access control for at least three roles.
3. Design a well-normalised relational database in 3NF with enforced foreign keys and clear relationships.
4. Provide more than the minimum required CRUD modules, API endpoints, pages and test cases, while keeping the code understandable.
5. Add useful features that go beyond a basic quiz tool, especially teacher exam controls, a synchronised live classroom and global search.
6. Use Git and GitHub properly as a team, with meaningful commits from every member, release tags and an automated CI workflow.

### 1.4 Scope: what is included and what is not

We were careful to define our scope so that we could finish a working product instead of promising things we could not deliver. The project includes all features listed in Section 1.2. Some things were intentionally left outside the scope:

- **Real audio and video streaming:** microphone, camera and hand-raise *states* are stored in the database and synchronised between browsers, but we do not stream real audio or video. Screen sharing is shown as a clearly labelled simulated control.
- **Cloud deployment:** the application runs locally on a laptop, and also on phones in the same Wi-Fi network. We did not deploy it to a paid cloud server, so we do not claim the cloud-deployment bonus.
- **Native mobile apps, payments, email/SMS notifications and AI marking:** these are not part of this project.
- **Real-time push:** live chat, live state and exam monitoring use short polling instead of WebSockets. This works well for a classroom demo and keeps the architecture simple.

### 1.5 How this report is organised

Section 2 introduces the team and our day-by-day work plan. Section 3 explains the requirements, and Section 4 explains the system design. Section 5 describes the implementation and the main features. Section 6 presents our testing results, including the bugs we found and fixed. Section 7 explains our GitHub workflow and checks every teacher requirement. Section 8 shows screenshots and maps our work to the grading rubric. Section 9 discusses challenges and lessons, Section 10 lists limitations and future improvements, and Section 11 concludes the report. References, the team declaration and the demo appendix are at the end.

## 2. Team Roles and Work Plan

### 2.1 Our team

We worked as a four-member team. Every member took responsibility for a main area, but everyone also contributed in every phase and tested other members' work.

<div class="team-grid">
  <div class="team-card">
    <img src="assets/team/khattak_naid_khan.png" alt="Khattak Naid Khan">
    <div><b>Khattak Naid Khan</b> — <i>Team Leader</i><br>202353080141<br><span>Architecture, backend security and auth, exam engine, admin/audit, release engineering, GitHub/CI and integration.</span></div>
  </div>
  <div class="team-card">
    <img src="assets/team/mubashir_ali.png" alt="Mubashir Ali">
    <div><b>Mubashir Ali</b> — <i>Backend &amp; Database Engineer, QA</i><br>202353080133<br><span>17-table 3NF schema and DDL, models and repositories, seed data, course/question/live/search services, 56-PPT metadata and the 72-test pytest suite.</span></div>
  </div>
  <div class="team-card">
    <img src="assets/team/musab_khan.png" alt="Musab Khan">
    <div><b>Musab Khan</b> — <i>Frontend &amp; UX Engineer</i><br>202353080123<br><span>React and Ant Design pages, dashboards, exam/live/search UI, PPT download buttons, responsive and phone/LAN experience, presentation visuals and screenshots.</span></div>
  </div>
  <div class="team-card">
    <img src="assets/team/shah_daud.png" alt="Shah Daud">
    <div><b>Shah Daud</b> — <i>Documentation, Presentation &amp; QA</i><br>202353080169<br><span>SRS, design, test and final reports, diagrams, 21-flow Playwright E2E evidence, bug log, Viva guide, speaking script and presentation decks.</span></div>
  </div>
</div>

**Team Leader — Khattak Naid Khan (202353080141).** As team leader, Khattak set the project direction and kept the plan on track. He defined the three-tier architecture, the REST response format and the JWT/role/ownership rules. He implemented the authentication endpoints, the exam engine, the admin/audit module and the release scripts, and he reviewed all modules before integration. He also prepared the GitHub repository, tags and CI workflow, and led bug triage during the final regression.

**Mubashir Ali (202353080133).** Mubashir focused on the database and backend. He designed the 17-table 3NF schema, wrote the SQLite DDL and the MySQL 8 reference script, built the SQLAlchemy models, repositories and seed script, and implemented core services for courses, questions, live sessions, search, teacher controls and live state sync. He also wrote the pytest suite (16 unit tests and 56 API tests) and the validation checks for the 56 chapter slide files.

**Musab Khan (202353080123).** Musab built the front end. He created the React 18 + Vite + Ant Design user interface with reusable layout and design styles. He implemented the student, teacher and admin pages, the autosave timer on the exam page, the teacher attempt monitor and release controls, the live room with real mic/camera/hand buttons and host moderation, the global search panel, and the chapter "Download PPTX" buttons. He also handled responsive behaviour and phone/LAN access, captured screenshots and polished the presentation decks.

**Shah Daud (202353080169).** Shah was responsible for documentation, QA and presentation. He wrote the SRS, system design report, test report, Viva Q&A guide and final report, prepared all diagrams, ran Playwright E2E evidence and 32 functional test cases, kept the bug log, and produced the speaking script, classmate Q&As and PowerPoint decks. He also checked traceability between requirements, design and tests.

### 2.2 Day-by-phase contribution plan

The course runs across 16 sessions in five phases. We grouped our work into five phases over 14 working days. The table below shows what each member actually did in each phase. This is also visible in our Git history, which uses the four real names and real student email addresses.

| Phase / Days | Main focus | Khattak Naid Khan (Leader) | Mubashir Ali | Musab Khan | Shah Daud |
|---|---|---|---|---|---|
| **Phase 1 · Days 1–2** | Requirements and planning | Chose T-08 and scope, defined roles, started repository, reviewed permissions and delivery plan | Analysed data requirements, question-bank/exam rules and validation needs; drafted test strategy | Mapped student/teacher/admin journeys and screen list; proposed responsive UX and demo flow | Wrote the SRS (D-1), use cases, traceability table and glossary |
| **Phase 2 · Days 3–5** | System and database design | Defined three-tier architecture, REST contract, JWT/bcrypt/RBAC and ownership design | Designed 17-table 3NF ER model, SQLite/MySQL DDL, indexes and seed plan | Designed Ant Design system, wireframes, page map, Axios JWT client and responsive breakpoints | Compiled D-2 design report, diagrams (architecture, ER, use-case, user-flow, wireframes) and reviewed API table |
| **Phase 3A · Days 6–8** | Sprint 1 — core platform | Built auth endpoints, exam engine, admin/audit module and integrated the app factory | Built models, repositories, course/question/live services, seed data and unit tests | Built React scaffold, landing/auth pages, dashboards and main management pages | Produced OpenAPI/Postman, docs drafts, E2E plan and requirement traceability |
| **Phase 3B · Days 9–11** | Sprint 2 — teacher controls, live state, search and content | Led backend review and integration of teacher controls and release gating; release/build scripts | Implemented autosave/attempt-state/extend/force-submit/release, live state and host moderation, search service, 5 new courses + Alex Morgan teacher seed, PPT metadata and backend tests | Implemented global search UI, exam autosave/timer status, attempt monitor and release controls, live mic/camera/hand UI, host moderation, PPT download buttons and phone/LAN client | Expanded E2E to 21 flows, captured screenshots, wrote D-3 report, 10-minute deck, phase report, speaking guide and Viva guide |
| **Phase 4 · Days 12–13** | Testing and QA | Reviewed test plan, triaged bugs, ran final regression and release candidate, prepared CI workflow | Ran and fixed pytest suite (72 tests), checked seed/material consistency, fixed backend defects | Responsive/UI QA, fixed UI issues, verified fresh vs active views, tested PPT downloads and phone/LAN access | Executed 32 functional cases and E2E evidence, completed bug log and coverage traceability, proofread all documents |
| **Phase 5 · Day 14 and after** | GitHub, release and presentation | Configured GitHub remote/profile, tags and CI workflow; rebuilt PDFs/ZIP; added team photos and instructor slide; coordinated demo and submission | Refreshed seed/reset scripts and course materials; verified servers and API health | Final production build, verified 56 PPTX downloads, LAN access and 62 screenshots; updated bright decks | Finalized README, D-1–D-4, PDFs, speaking script, classmate Q&As, Viva rehearsal and final report |

### 2.3 How we worked together

We followed a simple weekly rhythm. At the start of each phase, we agreed on the deliverable and divided the work by module. During the week we kept each other updated through short messages and shared notes. When one member finished a part, another member reviewed it: for example, Musab checked that the front end handled every new API response correctly, and Mubashir checked that every button on the front end was supported by a real endpoint.

We kept one main branch (`main`) and made small commits with clear messages such as `feat(exams): implement exam authoring and delivery` or `docs(qa): update test report`. At the end of each milestone we created a release tag (`v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`). Before the final defense we ran a full regression, froze the code and checked that the documents, slides and code all described the same system.

### 2.4 What each member will show during the viva

- **Khattak (Leader):** project overview, architecture and API security, teacher-controlled exam flow, admin reports, GitHub/CI and conclusion.
- **Mubashir:** database ER and 3NF explanation, question bank and exam engine, autosave/extend/force-submit API, live state persistence, search scoping and pytest evidence.
- **Musab:** student journey, catalog and enrollment, PPT downloads, timed exam screen, teacher monitor UI, live mic/camera/hand controls, responsive phone view and screenshot tour.
- **Shah:** D-1–D-4 documentation set, diagrams, test report and bug log, 10-minute deck and speaking script, classmate Q&A and Viva questions.

All four members can explain any part of the system, not only their own part, because we reviewed each other's code and rehearsed together.

## 3. Requirements Analysis

### 3.1 Users and permissions

We identified three roles. The table below summarises what each role can do. The important point is that these rules are enforced on the server, not just hidden in the user interface.

| Main action | Student | Teacher | Administrator |
|---|---|---|---|
| Register, log in, edit own profile | Yes | Yes | Yes |
| Create or delete a course | No | Own courses only | Yes |
| Enroll in a published course | Yes | No | No |
| Manage question bank | No | Own courses only | Yes |
| Create and publish exams | No | Own courses only | Yes |
| Take an exam | Yes | No | No |
| Monitor, extend, force-submit, release results | No | Own exams only | Yes |
| Start or end a live session / moderate participants | No | Host own sessions only | Yes |
| Manage users, view reports and audit log | No | No | Yes |

For example, a student never receives the answer key of an exam while taking it, and a teacher cannot edit another teacher's exam. When someone tries to do something outside their role, the API returns `401` if the user is not logged in, `403` if the role or ownership is wrong, or `409` if the request conflicts with the current state (for example, submitting the same exam twice).

### 3.2 Functional requirements

We wrote **81 numbered functional requirements** grouped by module. They are listed in full in D-1 SRS. The table here gives the main idea of each group and the number of requirements.

| Module | Requirement IDs | What the system must do |
|---|---|---|
| Account and authentication | FR-AUTH (12) | Register as student/teacher, log in with email and password, log out, edit profile, change password, block blocked accounts. Passwords must be hashed with bcrypt and private requests must carry a valid JWT. |
| Courses and learning content | FR-CRS (16) | Browse and search published courses, filter by category, view details, enroll and leave (with duplicate protection), read chapters and resources, view announcements, create/reply to discussions, download chapter PPTX slides. |
| Question bank | FR-QB (9) | Create, edit, delete and filter four question types (single choice, multiple choice, true/false, short answer), manage options, set difficulty and explanation, protect questions that are already used in exams. |
| Exams and grading | FR-EXM (23) | Build exams from the question bank, set schedule, duration, pass score, shuffle and answer visibility; start attempts; autosave answers; auto-submit on timeout; auto-mark objective questions; manually grade short answers; monitor attempts; extend by 5 minutes; force-submit; release or withhold results; view analytics. |
| Live classroom | FR-LIVE (9) | Schedule and manage live sessions with a meeting code; waiting room; start/end by host; chat and Q&A; host official answers; participant list; real mic/camera/hand state; host moderation and "Mute all". |
| Dashboard and notifications | FR-DASH (6) | Role-specific dashboard numbers and charts; recent activity; notifications for exams, results, live sessions and grading; mark notifications as read. |
| Admin and reports | FR-ADM (7) | Manage all accounts (create, edit, block/unblock, reset password, delete with self-protection), oversee courses/exams/live sessions, view platform reports, export CSV and review audit logs. |
| System and public pages | FR-SYS (8) | Public landing page with live statistics, health endpoint, consistent JSON envelope, OpenAPI/Swagger documentation, demo seed data, global role-aware search, LAN access. |

In addition to these groups, the system also includes five extension requirements that came from our v1.1–v1.3 work: teacher live monitoring and controls, result release gating, real participant state sync, the five new courses with chapter PPT materials and fresh-student onboarding. All of them are covered by tests.

### 3.3 Non-functional requirements

We wrote **24 non-functional requirements** in D-1. They describe how well the system should work. The table below summarises the most important ones.

| Quality area | What we required | How the system meets it |
|---|---|---|
| Security | Every private API needs a valid JWT; passwords are never stored as plain text; roles and ownership are checked on the server. | bcrypt hashes with salts, HS256 JWT with 24-hour expiry, `login_required(*roles)` plus service-level ownership checks; answer keys and withheld scores are stripped from student responses. |
| Usability | Pages should be clear, responsive and usable on a 1280 px laptop and on a phone; forms should give useful feedback. | Ant Design components, side navigation, loading spinners, empty states, clear error messages, responsive CSS, mobile drawer menu and a 390 px tested layout. |
| Performance | Common API responses should return well under 2 seconds on the local demo data. | Indexed SQLite database, pagination on list endpoints, simple queries and cached client-side page state; local API responds in milliseconds for typical requests. |
| Reliability | Foreign keys must be enforced; grading must be saved atomically; state conflicts must be handled. | `PRAGMA foreign_keys=ON` on every SQLite connection, transactions around grading and attempt operations, `409` conflicts for duplicate enrollment/attempt/submission. |
| Consistency and correctness | The same answer format, HTTP status codes and JSON shape should be used everywhere. | Unified `{code, message, data}` response envelope and global error handlers. |
| Maintainability | The code should be readable, layered and easy to explain during the defense. | Backend split into controllers, services, repositories and models; pure helper functions for grading, dates and validation; meaningful English names; environment-based config. |
| Testability | At least 15 functional cases and at least 5 unit tests; repeated runs should be reliable. | 32 functional cases, 16 unit tests, 56 API tests, 21 browser flows, isolated in-memory test database per test. |
| Portability and access | The app should run on Windows with simple commands and be reachable from a phone on the same Wi-Fi. | Python + Node tooling, batch scripts, SQLite default, Flask and Vite bind `0.0.0.0`, Axios derives the API host from the page hostname. |
| Version control | At least 20 meaningful commits from all team members and a GitHub-ready repository. | 57 commits at the `v1.3-test` tag (59+ after final presentation updates), real author identities, release tags, CI workflow and contribution summary. |
| English and documentation | All documents should be in clear English and match the code. | D-1–D-4, README, Viva guide, 10-minute guide, final report and PDFs written in English and checked against the implementation. |

### 3.4 Use cases and user stories

We identified **seven main use cases** and drew a use-case diagram (Figure 1). Each use case has a primary actor and a clear goal.

| ID | Use case | Main actor | Short description |
|---|---|---|---|
| UC-01 | Register or log in | All users | Create an account, log in, receive a JWT and access the correct workspace. |
| UC-02 | Browse catalog and enroll | Student | Search/filter courses, open a course, enroll or leave, and view course content. |
| UC-03 | Take a timed exam | Student | Start an available exam, answer questions with autosave, submit, and see a locked or released result. |
| UC-04 | Create, monitor, grade and release an exam | Teacher | Build an exam, publish it, watch attempts, extend/force-submit, grade answers and release/hide results. |
| UC-05 | Host a live session | Teacher | Schedule a session, start/end it, answer questions, and moderate student mic/camera/hand state. |
| UC-06 | Manage users and view reports | Administrator | Create/edit/block/delete accounts, oversee content, export reports and read audit logs. |
| UC-07 | Search across the platform | All users | Use the header search; results are filtered by role and enrollment on the server. |

<figure class="fig">
  <img src="diagrams/use-case.png" alt="StarClass use case diagram">
  <figcaption><b>Figure 1.</b> Use case diagram showing the Student, Teacher and Administrator actors and the main goals of StarClass.</figcaption>
</figure>

Two typical user stories help explain the requirements in everyday language:

- **Student story:** "As a student, I want to join a course and download the chapter slides, take a timed exam even if my internet drops for a moment, and know clearly whether my result is still locked by the teacher."
- **Teacher story:** "As a teacher, I want to see who is still working on an exam, give a student five more minutes if needed, force-submit an empty attempt, mark short answers and release the results only when I am ready."

### 3.5 Assumptions and scope decisions

- We assumed each student has one attempt per exam, which keeps grading fair.
- We assumed a teacher owns the courses they create, and only the owner (or an administrator) can manage the course, its questions, exams and live sessions.
- We assumed the demo runs on a local laptop and a phone on the same Wi-Fi; therefore no cloud hosting or external media server is required.
- We assumed answer keys must never be sent to students during an exam, even if the exam is set to show answers after grading.
- We assumed the project uses English for all screens and documents.

## 4. System Design

### 4.1 Overall architecture

We used a classic **three-tier architecture**. The three tiers are separate programs that talk to each other through HTTP and JSON:

1. **Presentation tier:** React 18 single-page application built with Vite 5, Ant Design 5, Axios and Recharts. It renders the pages, keeps the logged-in user in a React context, and sends REST requests with the JWT attached.
2. **Business logic tier:** Flask 3.1 REST API. A request passes through CORS, routing, authentication/role checking, a controller, a service and a repository before it reaches the database. Services hold the business rules such as ownership checks, autosave, grading, exam release and live moderation.
3. **Data tier:** SQLAlchemy 2 ORM over SQLite (with a MySQL 8 reference script). Foreign keys are enabled on every SQLite connection. Repositories hide the SQL details and return model objects or paginated results.

<figure class="fig">
  <img src="diagrams/architecture.png" alt="Three-tier architecture">
  <figcaption><b>Figure 2.</b> Three-tier architecture: React SPA on the left, Flask REST API with controllers/services/repositories in the middle, and the relational database on the right.</figcaption>
</figure>

This separation gave us two clear benefits. First, the front end never contains business secrets such as correct answers or grading rules; it only displays what the API sends. Second, we could develop and test the API separately from the UI. While one member worked on a React page, another member could work on the endpoint and its pytest tests.

### 4.2 Technologies we used

| Layer | Technology and version | Why we chose it |
|---|---|---|
| Front end | React 18.3, Vite 5.4, React Router 6.28, Ant Design 5.22, Ant Design Icons, Axios 1.7, Recharts 2.15, dayjs 1.11 | React and Ant Design are recommended by the course and give a clean, professional interface quickly. Vite is fast and simple. Axios makes it easy to add the JWT header and handle `401` responses. |
| Back end | Python 3.11, Flask 3.1.3, Flask-CORS 6.0.5, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.1, bcrypt 5.1, PyJWT 2.15, Flasgger 0.9.7.1, python-dotenv | Flask keeps the layers visible and easy to explain in a defense. SQLAlchemy gives a clean ORM and database portability. |
| Database | SQLite (default) + MySQL 8 / InnoDB reference DDL | SQLite needs no server setup and is perfect for a live demo. We kept a MySQL script to show that the schema is portable. |
| API documentation | OpenAPI 3.0.3, Swagger UI, Postman collection | The course asks for documented endpoints. Swagger gives an interactive page, and Postman gives a reusable request collection with assertions. |
| Testing | pytest 9.0, Playwright 1.65, Chrome | pytest tests the backend quickly and reliably. Playwright checks real user actions in a real browser, including two-browser live sessions. |
| Version control and CI | Git, GitHub, GitHub Actions, Node 20, Python 3.11 | Git records the real contribution of each member. GitHub Actions runs the backend tests, frontend build and a repository sanity check. |
| Tools | python-pptx, Pillow, Markdown, Pygments, Chrome print-to-PDF, Windows batch scripts | Used to generate the 56 chapter decks, diagrams, PDFs and helper scripts. |

### 4.3 Database design

The database is the backbone of the project. We designed it from the requirements first, then normalised it to **Third Normal Form (3NF)**. The final schema has **17 tables** with enforced foreign keys. Figure 3 shows the entity-relationship diagram.

<figure class="fig">
  <img src="diagrams/er-diagram.png" alt="Entity relationship diagram with 17 tables">
  <figcaption><b>Figure 3.</b> Entity-relationship diagram of StarClass (17 tables). Middle tables such as <code>enrollments</code>, <code>exam_questions</code>, <code>exam_attempts</code> and <code>live_participant_states</code> resolve relationships and hold facts that belong to a pair.</figcaption>
</figure>

| Group | Tables | Purpose |
|---|---|---|
| People | `users` | All accounts: 40 students, 6 teachers and 1 administrator, with unique email, optional student number, bcrypt password hash, role and status. |
| Learning | `courses`, `enrollments`, `chapters`, `announcements`, `discussions`, `discussion_replies` | Courses with teacher owner and status; student-course membership; chapter notes and PPT/PDF material fields; course notices; discussion threads and replies. |
| Assessment | `questions`, `question_options`, `exams`, `exam_questions`, `exam_attempts`, `attempt_answers` | Question bank and options; exams with schedule, duration, pass score, shuffle, answer visibility and `results_released`; exam-question join with points and order; one attempt per student per exam; per-question answers with score and feedback. |
| Live classroom | `live_sessions`, `live_messages`, `live_participant_states` | Sessions with meeting code and status; chat, questions and host answers; per-session user state for microphone, camera and raised hand. |
| System | `audit_logs` | Traceable record of important actions such as grading, releasing results, extending time, force-submit, live moderation and admin changes. |

**Why the schema is in 3NF.** In 1NF every column holds one value. For example, question options are separate rows in `question_options`, not repeating columns `option_a`, `option_b`, `option_c`. In 2NF every non-key column depends on the whole primary key; we gave each table a single surrogate primary key `id` and used composite unique constraints for natural keys such as `(course_id, student_id)` in `enrollments` and `(exam_id, question_id)` in `exam_questions`. In 3NF there are no transitive dependencies: facts are stored once in the table they belong to. For example, a teacher's name is stored only in `users` and referenced by `courses.teacher_id`; the points for a question in a particular exam live in `exam_questions`, not in `questions`; the live mic/camera/hand flags depend on the pair (session, user), so they live in `live_participant_states`; and `results_released` depends only on the exam, so it lives in `exams`.

**Delete rules.** We chose delete rules carefully. If a course is deleted, its chapters, questions, exams, attempts, live sessions and discussions are removed with `CASCADE`. A teacher who still owns courses cannot be deleted (`RESTRICT`) until the courses are removed or reassigned. Audit records and the `graded_by` reference use `SET NULL` so history is not lost when an account is removed.

**Two deliberate design choices.** We store `score`, `objective_score` and `subjective_score` in `exam_attempts` even though they can be recalculated. This makes dashboards and reports much faster and keeps an exact snapshot of the result at the time of grading. We also store `results_released` on `exams` so the teacher can hide or reveal all scores for an exam with one click.

### 4.4 REST API design

The backend exposes **57 paths and 79 operations**, all documented in OpenAPI 3.0.3 and visible in the self-hosted Swagger UI at `/api/docs/`. Every response uses the same JSON envelope:

```json
{ "code": 0, "message": "OK", "data": { } }
```

Errors use the same shape with an HTTP status code and a helpful message, for example `403` for "You do not have permission to modify this exam" or `409` for "You have already submitted this exam". The main endpoint groups are:

| Group | Example endpoints | What it is for |
|---|---|---|
| Public and authentication | `GET /api/health`, `GET /api/public/overview`, `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` | Health check, landing page statistics, register/login/current profile. |
| Courses and content | `GET /api/courses`, `POST /api/courses`, `POST /api/courses/{id}/enroll`, `GET /api/courses/{id}/chapters`, announcements and discussions endpoints | Course CRUD, enrollment, chapters with PPT links, announcements, discussions. |
| Questions | `GET/POST /api/questions`, `PUT/DELETE /api/questions/{id}` | Question bank CRUD, validation and usage protection. |
| Exams (student) | `POST /api/exams/{id}/start`, `PUT /api/exams/{id}/autosave`, `GET /api/exams/{id}/attempt-state`, `POST /api/exams/{id}/submit` | Timed exam delivery, server autosave, resume and submit. |
| Exams (teacher) | `POST /api/exams`, `PUT /api/exams/{id}/publish`, `GET /api/exams/{id}/attempts-monitor`, `POST /api/exams/{id}/attempts/{attempt_id}/extend`, `POST /api/exams/{id}/attempts/{attempt_id}/force-submit`, `POST /api/exams/{id}/release-results` | Build, publish, monitor, extend, force-submit and release/withhold results. |
| Grading and results | `PUT /api/attempts/{id}/grade`, `GET /api/exams/{id}/results`, `GET /api/attempts/{id}/result` | Manual short-answer grading, student results with masking while withheld. |
| Live sessions | `GET/POST /api/live-sessions`, `POST /api/live-sessions/{id}/start`, `POST /api/live-sessions/{id}/messages`, `PUT /api/live-sessions/{id}/me/state`, `PUT /api/live-sessions/{id}/participants/{user_id}/state`, `POST /api/live-sessions/{id}/mute-all` | Session lifecycle, chat/Q&A, real participant state sync and host moderation. |
| Admin and dashboards | `GET /api/admin/users`, `POST /api/admin/users`, `GET /api/admin/reports`, `GET /api/admin/reports/csv`, `GET /api/admin/audit-logs`, `GET /api/dashboard/student`, `GET /api/dashboard/teacher`, `GET /api/dashboard/admin` | User management, reports and CSV, audit log, role dashboards and notifications. |
| Search | `GET /api/search?q=...` | Role-aware global search across courses, exams, live sessions, question bank and (for admin) users. |

A Postman collection with **88 requests in 7 folders** is included in `docs/api/` for manual checking. The collection includes tests for common responses such as successful login, the withheld-result rule and role restrictions.

### 4.5 Security design

Security was a first-class requirement, not an afterthought. The main controls are:

- **Password safety:** passwords are hashed with bcrypt using a unique salt per password. The hash is never returned by any serializer.
- **JWT login:** after a successful login the API issues a signed JWT (HS256, 24-hour expiry) containing only the user id, role, name, issue time and expiry. The Axios client attaches `Authorization: Bearer <token>` to every protected request. Changing the token or using an expired token is rejected with `401`.
- **Role and ownership checks:** the `login_required(*roles)` decorator checks the token, account status and allowed roles. Service functions then check ownership, for example that a teacher owns the exam before extending time or releasing results, and that a host owns the live session before moderating another participant. Blocked accounts are rejected on login and on every protected request.
- **Result masking:** while `results_released = false`, every student-facing serializer returns `null` for score and percentage and an empty answer list. This applies to the result page, the results list, dashboard cards and notifications, so a student cannot learn the score from another page.
- **Exam integrity:** student exam payloads never contain correct answers, option flags or explanations. Each student has one attempt per exam. The deadline is calculated on the server, so changing the laptop clock does not help. Tab switches are counted and shown to the teacher. Autosaved drafts are marked as drafts and never counted as final answers.
- **Live safety:** a participant can change only their own microphone/camera/hand state, and only while the session is live. Only the host or an administrator can change another participant's state or press "Mute all". A non-participant administrator cannot create an orphan state row.
- **Search scoping:** the search service applies role filters in the database query. Students only see published courses and exams/live sessions from courses they joined; teachers also see their own question bank; administrators also see the user directory. Draft courses are never shown to students.
- **Input validation:** the API validates email format, password length (at least 8 characters and at most 72 bytes), enums, date ordering, point ranges (1–100), URL schemes, maximum lengths and JSON shapes. Invalid requests receive clear `400` errors.
- **Audit logging:** important actions are saved in `audit_logs` with the actor, action, entity, detail and time, including releases, extensions, force-submits, live moderation and grading.

### 4.6 Frontend and user experience design

Before coding the pages, we drew a user flow and wireframes for six main screens (Figures 4 and 5). The goal was to make navigation predictable: the same side menu layout is used inside each role, the page title is always clear, and important actions such as "Save", "Submit exam" or "Release results" are easy to find.

<figure class="fig">
  <img src="diagrams/user-flow.png" alt="User flow">
  <figcaption><b>Figure 4.</b> Main user flow for Student, Teacher and Administrator workspaces.</figcaption>
</figure>

<figure class="fig">
  <img src="diagrams/wireframes.png" alt="Wireframes of main screens">
  <figcaption><b>Figure 5.</b> Wireframes for six main screens: login, dashboard, course catalog, course detail, exam builder and exam taking.</figcaption>
</figure>

The front end has about **24 page modules**, including landing, login, register, dashboards for three roles, course catalog, course detail, my courses, exam center, take exam, results, live list, live room, notifications, profile, teacher course/question/exam/live management, and admin users/reports/courses. The main layout pieces are:

- **AppLayout** with a collapsible side menu, role label, notifications bell, user menu and the global search box.
- **AuthContext** to store the token and user, restore the session after reload and log out cleanly.
- **ProtectedRoute** to redirect unauthenticated users and show a clear `403` page when a role is not allowed.
- **GlobalSearch** with debounced requests, grouped results and click-through links.
- **Loading, empty and error states:** lists show a spinner while loading, a friendly empty state when there is no data and an error message with a retry option when a request fails. Forms show validation messages next to the field.

For responsive design, we tested the layout at 1440 px and 1280 px on a laptop, and at 390 px on a phone. The sidebar becomes a drawer on small screens, tables scroll or stack, and buttons remain large enough to tap. The Axios client uses `VITE_API_BASE_URL` if it is set; otherwise it uses `http://<current-hostname>:5050/api`, which means opening the front end through the laptop's LAN IP automatically calls the API on the same IP.

### 4.7 Important design choices and trade-offs

- **SQLite for the demo, MySQL script for later.** SQLite needs zero setup, which made the live defense reliable. We wrote a MySQL 8 script and kept the ORM model clean so switching later is possible.
- **Polling instead of WebSockets.** Chat polls every 2.2 seconds, live state every 3 seconds, attempt state and teacher monitor every 6 seconds. This is simple for a Flask development server and gave us predictable results in Playwright. The trade-off is a small delay (a few seconds) compared with real push.
- **Real state sync, simulated screen share.** We implemented microphone, camera and hand status properly through the database, because it is testable and useful. We did not pretend to stream real media; screen share is clearly marked as simulated.
- **Release gating instead of automatic score visibility.** Some quiz tools show scores immediately. We added `results_released` because teachers often want to review attempts first. This decision created extra work in every student serializer, but it is one of the features we are proudest of.
- **PPTX files generated and served locally.** We chose real `.pptx` files in `frontend/public/course_materials/` rather than external links, so downloads work offline and in the ZIP.

## 5. Implementation

### 5.1 How we built the project

We built the system in three implementation sprints, following the course rule: database first, then backend API, then frontend.

- **Sprint 1 (Days 6–8):** database models and repositories, authentication, course/chapter/enrollment/discussion flows, question bank, exam authoring and delivery, grading, and the first frontend pages.
- **Sprint 2 (Days 9–11):** teacher controls (autosave, monitor, extend, force-submit, release/withhold), live classroom state sync and moderation, role-aware global search, five new complete courses, new teacher Alex Morgan, chapter PPT materials, phone/LAN access, and expanded tests.
- **Sprint 3 (content and polish, Days 12–14):** 56 chapter PPTX decks, bright presentation decks, final documentation, bug fixing, release tags, CI workflow, PDFs and the final ZIP.

### 5.2 Backend modules

The backend follows a clear layer structure inside `backend/starclass/`:

- **Controllers** handle HTTP requests and responses: `auth_controller.py`, `public_controller.py`, `courses_controller.py`, `questions_controller.py`, `exams_controller.py`, `live_controller.py`, `admin_controller.py`, `dashboard_controller.py`.
- **Services** contain the business rules: `auth_service.py`, `course_service.py`, `question_service.py`, `exam_service.py`, `live_service.py`, `search_service.py`, `admin_service.py`, `dashboard_service.py`.
- **Repositories** handle database queries: `user_repository.py`, `course_repository.py`, `exam_repository.py`, `live_repository.py`, `admin_repository.py`, and others.
- **Shared helpers** include `models.py` (17 models), `security.py` (bcrypt, JWT and role decorators), `grading.py` (answer normalisation and objective grading), `serializers.py` (role-aware output), `responses.py`/`errors.py` (JSON envelope and error handling), `validators` inside services and `utils.py` (dates, parsing helpers).

For example, when a student answers a question during an exam, `PUT /api/exams/{id}/autosave` goes through the exams controller to `exam_service.save_autosave`. The service checks that the student is enrolled and owns the in-progress attempt, checks that the exam is still within its time window, normalises the answer using `grading.py`, and stores it in `attempt_answers` with `graded=false`. The student's `attempt-state` poll can then return the saved answers when the page is refreshed. When the teacher extends time, the same service moves the deadline by five minutes and writes an audit record.

### 5.3 Frontend pages

The React app is organised by role. The pages share common components and CSS files (`base.css`, `shell.css`, `landing.css`, `academics.css`, `exam.css`, `live.css`). Some important pages are:

- **LandingPage** shows live public statistics from the API, featured courses, feature cards and clear login/register buttons.
- **LoginPage / RegisterPage** provide role selection on registration and one-click demo login buttons for student, teacher, new teacher Alex and admin.
- **DashboardPage** changes completely by role. A student sees enrolled courses, pending exams, live sessions and recent results; a teacher sees courses, students, pending grading and average score with charts; an admin sees accounts, courses, exams, enrollment charts and recent audit activity.
- **CourseCatalog / CourseDetailPage** support search, category filters, enrollment and course tabs (Overview, Chapters, Announcements, Exams, Live Sessions, Discussions). Each chapter has a green **Download PPTX** button.
- **TakeExamPage** is a full-screen exam experience with a countdown ring, question navigator, flagging, previous/next buttons, local draft saving and server autosave. It shows a clear lock page when the teacher has not released results.
- **ExamAttemptsPage** is the teacher monitor. It refreshes every six seconds, puts in-progress attempts first, shows answered progress, deadline, last activity and tab-switch count, and offers **+5 min**, **Force submit**, **Release results** and **Withhold results**. A grading drawer lets the teacher mark short answers.
- **ExamBuilderPage**, **QuestionBankPage**, **ManageCoursePage**, **ManageExamsPage** and **ManageLivePage** cover authoring and management.
- **LiveRoomPage** contains the live stage, chat, Q&A, participant list and state controls. Students can toggle mute, camera and raise hand; hosts can moderate students or press **Mute all**.
- **AdminUsersPage / AdminReportsPage** provide account management, platform analytics, CSV export and audit log viewing.

### 5.4 Teacher-controlled exams

This is our most important feature. Traditional online quizzes stop caring about the attempt once the student clicks submit. In StarClass, the teacher stays in control before, during and after the attempt.

**While the student is working:** answers are saved locally and also sent to the server with a short debounce (about 1.1 seconds). The student page polls `attempt-state` every six seconds, so it notices if the teacher extends time or force-submits the attempt. The timer uses the server deadline, not the local clock.

**Teacher monitor:** the attempts page refreshes every six seconds. In-progress attempts appear first, with answered progress, deadline, last activity and tab-switch count. In our tests, the monitor shows a student at "2/7 answered" with a "Force submit" button and a "+5 min" button.

**Extend and force-submit:** clicking "+5 min" moves the deadline in the database, and the student's next poll updates the countdown. "Force submit" grades whatever answers have been autosaved and closes the attempt; any later autosave or second force-submit gets a `409` conflict.

**Release and withhold:** new exams are created with `results_released = false`. Students see a locked page that says the submission was received and the result will be available when the teacher releases it. The teacher can release results at any time, and can also withhold them again. Only then do scores, answers and feedback appear on the student result page.

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/28b_exam_attempts_monitor.png" alt="Teacher attempts monitor">
    <figcaption><b>Figure 6.</b> Teacher monitor: in-progress attempts are listed first with answered progress, deadline and the +5 min / Force submit controls.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/50_result_withheld.png" alt="Student withheld result page">
    <figcaption><b>Figure 7.</b> Student view after submitting an exam whose results are still withheld by the teacher.</figcaption>
  </figure>
</div>

### 5.5 Live virtual classroom

The live classroom was the most interesting part of the project to build. A session has a unique meeting code, a scheduled start time, a duration and a status (`scheduled`, `live`, `ended`). Before the host starts, students see a waiting room. During the session, chat messages and Q&A use polling every 2.2 seconds with an `after_id` cursor, so new messages appear without refreshing the page. Only the host can post an official answer to a question.

For microphone, camera and hand-raise state, we added the `live_participant_states` table. It stores one row per session and user with `is_muted`, `is_video_on` and `hand_raised`. When a student clicks a button, the page calls `PUT /api/live-sessions/{id}/me/state`. Every participant polls session state every three seconds and updates the badges ("Muted", "Camera off", "Hand raised"). The host's People tab shows each participant's state and provides controls to mute/unmute, disable a camera or click **Mute all students**. Students can unmute themselves again.

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/15d_live_room_controls.png" alt="Student live room controls">
    <figcaption><b>Figure 8.</b> Student live room: mic, camera and raise-hand buttons with live state chips.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/31b_live_room_host_people.png" alt="Host People tab">
    <figcaption><b>Figure 9.</b> Host People tab with participant badges, per-student moderation buttons and "Mute all".</figcaption>
  </figure>
</div>

We are honest about the limits: the state sync is real, but audio/video streams are not transmitted, and screen sharing is simulated. These limitations are also listed in Section 10.

### 5.6 Global role-aware search

The header search box is available on every workspace. Typing a word sends a debounced request to `GET /api/search?q=...`, and the panel shows grouped results: Courses, Exams, Live sessions, Question bank (teacher only) and Users (admin only). The important part is that the filtering happens on the server:

- Students see published courses and only exams/live sessions for courses they are enrolled in.
- Teachers see their own courses and question bank, plus the published catalog.
- Administrators see all content and can search the user directory, for example to find the new teacher Rachel Green.

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/48_global_search_student.png" alt="Student global search">
    <figcaption><b>Figure 10.</b> Student global search: grouped and limited to published courses, exams and live sessions from enrolled courses.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/49b_global_search_admin.png" alt="Admin global search">
    <figcaption><b>Figure 11.</b> Admin search adds the user directory, here finding new teacher Rachel Green.</figcaption>
  </figure>
</div>

### 5.7 New courses, 56 chapter PPT decks and new teacher Alex Morgan

In release 1.2 we expanded the content so the platform feels like a real semester, not an empty demo. We added five complete courses:

| Code | Course | Teacher | Chapters | Questions | Exams |
|---|---|---|---|---|---|
| SWE301 | Software Engineering | Daniel Chen | 5 | 7 | Midterm + Final |
| DL310 | Deep Learning | Mei Lin | 5 | 7 | Midterm + Final |
| CS101 | Introduction to Computer Science | Rachel Green | 5 | 7 | Midterm + Final |
| DB230 | Database Systems | Alex Morgan | 5 | 7 | Midterm + Final |
| CYB220 | Cybersecurity Fundamentals | Rachel Green | 5 | 7 | Midterm + Final |

We also added a new teacher account, **Alex Morgan** (`alex.morgan@starclass.edu` / `Teacher@123`), who owns CS305 Full-Stack Web Development and DB230 Database Systems. His dashboard has 2 courses, 21 students, 14 questions, 5 exams and 2 live sessions including an upcoming live clinic, so teachers can demonstrate a busy account without changing existing accounts.

Every chapter now has a real five-slide PowerPoint deck generated by `scripts/generate_course_materials.py`. There are **56 decks** in total, stored in `frontend/public/course_materials/`. Each deck has a title slide, chapter overview, key ideas, practice/assessment connections and a recap/next-chapter slide. In the app, every chapter card has a green **Download PPTX** button. The `chapters` table stores `material_file` and `material_title`, and the API serializer returns `material_url` so the button works on laptop and phone.

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/51_course_materials_ppts.png" alt="Course chapters with PPT downloads">
    <figcaption><b>Figure 12.</b> Every chapter card has notes, a curated link and a green Download PPTX button.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/52_new_teacher_dashboard.png" alt="New teacher Alex Morgan dashboard">
    <figcaption><b>Figure 13.</b> New teacher Alex Morgan: CS305 + DB230, 21 students, 14 questions, 5 exams and an upcoming live clinic.</figcaption>
  </figure>
</div>

### 5.8 Fresh versus active accounts

We intentionally made two kinds of student experience. Seeded students such as Elena Petrova (`student@starclass.edu`) already have 7 courses, results, attempts and live sessions, so the platform looks active. A newly registered student starts with a clean empty dashboard: 0 courses, 0 exams and 0 live sessions, with friendly empty states and a button to browse courses. This makes onboarding easy to explain and demonstrates that the system handles a real new user correctly.

<figure class="fig">
  <img src="screenshots/53_fresh_student_empty.png" alt="Fresh student empty dashboard">
  <figcaption><b>Figure 14.</b> A newly registered student sees an intentionally empty dashboard with clear next steps.</figcaption>
</figure>

### 5.9 Phone and laptop access on the same Wi-Fi

Both servers listen on `0.0.0.0` (Flask on port 5050, Vite preview on port 5173). When the front end is opened as `http://<laptop-IP>:5173` on a phone, the Axios client derives the API address as `http://<same-IP>:5050/api`. CORS allows local network origins. We tested the layout at 390 px width and captured mobile screenshots. The only requirement is that the phone and laptop are on the same Wi-Fi network and Windows Firewall allows ports 5050 and 5173.

### 5.10 Demo accounts and how to run

| Role | Name | Email | Password | What to show |
|---|---|---|---|---|
| New teacher | Alex Morgan | `alex.morgan@starclass.edu` | `Teacher@123` | CS305 + DB230, 21 students, 14 questions, 5 exams, PPT downloads and upcoming live clinic |
| Teacher | Daniel Chen | `teacher@starclass.edu` | `Teacher@123` | CS201 + SWE301 + CS499 draft, grading queue and exam controls |
| Teacher | Mei Lin | `mei.lin@starclass.edu` | `Teacher@123` | DL310, DS210, AI220 |
| Teacher | Rachel Green | `rachel.green@starclass.edu` | `Teacher@123` | CS101 and CYB220 |
| Teacher | James Wilson | `james.wilson@starclass.edu` | `Teacher@123` | MA110 |
| Teacher | Sophia Bennett | `sophia.bennett@starclass.edu` | `Teacher@123` | LANG101 and BUS150 |
| Active student | Elena Petrova (`SC2026001`) | `student@starclass.edu` | `Student@123` | 7 courses, results, attempts and live sessions |
| Student | Liam Zhang (`SC2026002`) | `liam.zhang@student.starclass.edu` | `Student@123` | Active across several courses including CS305 and DB230 |
| Student | Sofia Garcia (`SC2026005`) | `sofia.garcia@student.starclass.edu` | `Student@123` | Withheld result locked-page demo |
| Administrator | Amelia Carter | `admin@starclass.edu` | `Admin@12345` | 47 accounts, 13 courses, reports, CSV export and audit log |
| Fresh student | Register at `/register` | — | own password (at least 8 characters) | Empty dashboard |

To run the project locally:

```bat
:: 1) Reset demo data and regenerate the 56 chapter decks (optional)
cd backend
python -m starclass.seed --reset
cd ..
python scripts\generate_course_materials.py

:: 2) Start the backend API (port 5050, binds 0.0.0.0)
cd backend
python run.py

:: 3) In a second terminal, build and preview the frontend (port 5173)
cd frontend
npm install
npm run build
npm run preview
```

Open `http://127.0.0.1:5173` on the laptop. On a phone or another laptop in the same Wi-Fi, open `http://<laptop-IPv4>:5173` (use `ipconfig` to find the IPv4 address). Swagger UI is at `http://127.0.0.1:5050/api/docs/`.

### 5.11 Code quality and security habits

We tried to keep the code readable for ourselves and for the teacher. The main habits were: small functions with clear names, controllers that only handle HTTP, services that hold rules, repositories that hold queries, comments only where the reason is not obvious, environment variables in `.env` instead of hard-coded secrets, `.env.example` for new developers, and no database file in Git. We also made sure that error messages are useful without leaking private data. These habits made the final defense easier because any member could open a file and explain what it does.

## 6. Testing and Quality Assurance

### 6.1 Test plan and environment

We tested in four layers: unit tests for pure functions, API tests for backend behaviour, browser end-to-end tests for real user flows, and documented functional test cases. Tests ran on Windows 11 with Python 3.11.5, Node.js 20.18.1, pytest 9.0.2, Playwright 1.65.3 and Google Chrome 159. Each backend test creates a fresh in-memory SQLite database and seeds it, so tests do not depend on the developer's local database. The final test date was 22–23 December 2026, with final verification repeated after the presentation updates.

### 6.2 Unit tests (16/16 passed)

| Test file | What it checks | Result |
|---|---|---|
| `test_unit_grading.py` | Answer normalisation (single, multiple, true/false, short answer), objective grading rules, ISO date parsing | 10 / 10 |
| `test_unit_security.py` | bcrypt hashing and salt uniqueness, JWT claims, expiry and tamper detection, role decorator | 6 / 6 |

### 6.3 API and integration tests (56/56 passed)

| Test file | What it checks | Result |
|---|---|---|
| `test_api_auth.py` | Register, login, profile, change password, blocked account | 7 / 7 |
| `test_api_rbac.py` | Role and ownership limits for students, teachers and admins | 6 / 6 |
| `test_api_courses.py` | Courses, enrollment, chapters, announcements, discussions | 6 / 6 |
| `test_api_questions.py` | Question bank CRUD, option validation, usage protection | 5 / 5 |
| `test_api_exams.py` | Exam lifecycle, autosave, extend, force-submit, grading, hidden answers, release/withhold | 7 / 7 |
| `test_api_live_admin.py` | Live sessions, chat, participant state, host moderation, admin actions | 7 / 7 |
| `test_api_dashboard.py` | Student/teacher/admin dashboards, notifications, public overview | 6 / 6 |
| `test_api_search_and_catalog.py` | Role-aware search, five new courses completeness, 56 PPT files, Alex Morgan activity, fresh student | 12 / 12 |
| **Total** | **16 unit + 56 API = 72 tests** | **72 / 72** |

The command we ran was `python -m pytest -o addopts="" -v` inside the `backend` folder. The final result was **72 passed in about 73–76 seconds**.

### 6.4 Browser end-to-end tests (21/21 passed)

We used Playwright to drive real Chrome against the running front end and backend. These tests catch problems that unit tests cannot see, such as a button hidden behind another element or a page that shows the wrong state after a reload.

| ID | Test flow | Result |
|---|---|---|
| E2E-01 | Register a new student and see the empty dashboard | Pass |
| E2E-02 | Log in and stay logged in after reload | Pass |
| E2E-03 | Enroll in a course and leave it | Pass |
| E2E-04 | Open all course detail tabs, including the PPT link | Pass |
| E2E-05 | Create, reply to and delete a discussion | Pass |
| E2E-06 | Take a timed exam while results are withheld | Pass |
| E2E-07 | Teacher creates and deletes a question | Pass |
| E2E-08 | Teacher creates a course and chapter, then deletes | Pass |
| E2E-09 | Teacher creates, publishes and closes an exam | Pass |
| E2E-10 | Teacher grades a pending attempt | Pass |
| E2E-11 | Teacher monitors, extends and force-submits an attempt | Pass |
| E2E-12 | Teacher releases results to the student | Pass |
| E2E-13 | Live chat and Q&A between two browsers | Pass |
| E2E-14 | Host starts and ends a live session | Pass |
| E2E-15 | Mic, camera and hand status with host control and Mute all | Pass |
| E2E-16 | Global search for each role | Pass |
| E2E-17 | Admin creates, blocks and deletes a user | Pass |
| E2E-18 | Admin exports the course report as CSV | Pass |
| E2E-19 | Notification filter and profile update | Pass |
| E2E-20 | Student is blocked from the admin page (403) | Pass |
| E2E-21 | Swagger page shows the API operations | Pass |

### 6.5 Functional test cases (32/32 passed)

Our full D-3 test report contains 32 cases in the six-field template (Case ID, Preconditions, Steps, Expected Result, Actual Result with evidence, Pass/Fail). The short version below shows that we covered both normal and abnormal paths for all roles.

| ID | Test case | Actual result | Status |
|---|---|---|---|
| F-01 | Register a student account | 201, account created | Pass |
| F-02 | Register with an email already used | 409 error | Pass |
| F-03 | Register with invalid data or admin role | 400 error | Pass |
| F-04 | Wrong password, then correct password | 401, then login | Pass |
| F-05 | Private API without token | 401 error | Pass |
| F-06 | Student opens teacher or admin function | 403 error | Pass |
| F-07 | Blocked user tries to log in | 403 error | Pass |
| F-08 | Student enrolls in a course | Course in My Courses | Pass |
| F-09 | Enroll twice, then leave | 409, then 200 | Pass |
| F-10 | Teacher manages course, chapter and notice | Saved and deleted | Pass |
| F-11 | Create and edit questions; invalid one rejected | Saved and validated | Pass |
| F-12 | Delete a question used in an exam | 409 error | Pass |
| F-13 | Build and publish an exam; wrong input rejected | Published with validation | Pass |
| F-14 | Start an upcoming or closed exam | 409 error | Pass |
| F-15 | Open exam of a course not joined | 403 error | Pass |
| F-16 | Start exam and inspect payload | No answers sent | Pass |
| F-17 | Submit exam while results are hidden | Locked result page | Pass |
| F-18 | Submit the same exam twice | 409 error | Pass |
| F-19 | Teacher grades short answers | Score 45/45 | Pass |
| F-20 | Exam that does not show answers | Answers stay hidden | Pass |
| F-21 | Live chat between student and host | Messages received | Pass |
| F-22 | Start and end a live session | Only host allowed | Pass |
| F-23 | Admin user management and self-protection | Works, self protected | Pass |
| F-24 | Admin reports and CSV export | CSV downloaded | Pass |
| F-25 | Dashboards and notifications for each role | Correct for each role | Pass |
| F-26 | Swagger and OpenAPI file | 79 operations shown | Pass |
| F-27 | Autosave, extend and force-submit | Works correctly | Pass |
| F-28 | Withhold and release results | Hidden, then visible | Pass |
| F-29 | Mic, camera, hand and Mute all | Status updated | Pass |
| F-30 | Search by each role | Only allowed items | Pass |
| F-31 | Check five new courses and 56 slide files | All present | Pass |
| F-32 | Owner-only actions attempted by wrong users | Rejected | Pass |

### 6.6 Bugs we found and fixed

We recorded 12 real bugs during development. Some were found by automated tests, some by using the app in Chrome, and some by reading the code carefully. We list all of them with severity and fix status. All 12 are fixed and verified.

| Bug | Problem | Level | How we fixed it |
|---|---|---|---|
| BUG-001 | Demo exam attempts scored 0 because seed answers used string keys instead of real question IDs | Major | Matched question keys to real IDs in the seed data |
| BUG-002 | Editing question options gave a `409` / UNIQUE error | Major | Cleared old options and flushed before adding new ones |
| BUG-003 | Admin report page crashed with a `500` error | Major | Corrected the aggregate query and computed averages in Python |
| BUG-004 | `my_attempt` field was missing in some exam payloads | Major | Always include the field in the serializer |
| BUG-005 | Avatar letters were cut off in the header | Minor | Fixed CSS sizing and line height |
| BUG-006 | Action buttons were cut off in tables on narrow screens | Minor | Used compact icon buttons and adjusted column widths |
| BUG-007 | Hint text broke into columns on the exam page | Minor | Wrapped the hint in a single text container |
| BUG-008 | Swagger page did not load because legacy Swagger 2 fields were mixed into the spec | Major | Removed legacy fields in `/api/openapi.json` hook |
| BUG-009 | Backend port 5000 was already used by another local service | Minor | Changed the backend default port to 5050 |
| BUG-010 | Closed exam showed an unclear message | Minor | Added a clear "exam has ended" message |
| BUG-011 | Live in-progress attempts were sorted behind completed attempts on page 2 of the monitor | Major | Sorted in-progress attempts first; verified with E2E-11 |
| BUG-012 | An admin who had not joined a live session could save a participant state row | Minor | Added an explicit participant check in the live state service |

Two bugs deserve a special mention. BUG-011 was found only by the browser E2E test: the API was correct, but the teacher could not see the running attempt on the first page. BUG-012 was found during a security review: even an administrator should not be able to create a meaningless state row for a session they are not part of. Fixing both bugs made our authorization and monitoring stronger.

### 6.7 Regression, code freeze and final results

After each bug fix we re-ran the related tests and later ran the complete regression suite. At code freeze the results were:

| Test type | Total | Passed | Failed |
|---|---|---|---|
| Unit tests | 16 | 16 | 0 |
| API / integration tests | 56 | 56 | 0 |
| Browser E2E tests | 21 | 21 | 0 |
| Functional test cases | 32 | 32 | 0 |
| **Total** | **125 checks** | **125** | **0** |

We tagged the frozen release `v1.3-test` and pushed the test report and evidence to the repository. The frontend production build also succeeded, and all 56 course PPTX files were copied into the build. All 56 decks were opened and checked for valid slide content. The evidence files (`docs/test-evidence/pytest_results.txt`, `e2e_results.json`, `e2e_results.txt`, `course_report_export.csv`, `git_contribution_summary.txt`) are included in the submission.

### 6.8 An honest note about testing

The table above shows the final regression run after fixes, not our first attempt. Several tests failed during development — for example, the seed attempts scored zero and the live monitor sorting bug broke E2E-11. We kept those failures in our bug log instead of hiding them. We believe this is the right way to test software: find problems early, record them, fix the cause and prove with a repeated test that the problem is gone.

## 7. GitHub, Version Control and Project Management

### 7.1 Repository and account

- **GitHub account:** [github.com/NaidKhan](https://github.com/NaidKhan)
- **Repository:** [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform)
- **Default branch:** `main`
- **Local remote:** `origin` points to `https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git`
- **Tags:** `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test`
- **CI workflow:** `.github/workflows/ci.yml`

The full Git history is also inside the submission ZIP `.git` folder, so the teacher can inspect commits, authors and tags even without opening GitHub. The repository is ready to upload from a computer signed in to GitHub. If the remote is empty, running `scripts\push_to_github.bat` (or `git push -u origin main --tags`) uploads the branch and all tags.

### 7.2 Commit history and contribution proof

The course requires at least 20 meaningful commits with every team member contributing. We far exceed that: at the `v1.3-test` release tag the history contained **57 meaningful commits** with conventional messages (`feat`, `test`, `docs`, `chore`), and later commits added the team photos and instructor appreciation slides. The history uses our four real names and real student email addresses; no placeholder authors remain. The table shows the commit counts at the `v1.3-test` release:

| Member | Commits at v1.3-test | Main areas committed |
|---|---|---|
| **Khattak Naid Khan** (Leader) | 11 | Repository start, architecture, auth/security, exam engine, admin/audit, release scripts, PDF builds, v1.2 backend integration, GitHub/CI |
| **Mubashir Ali** | 15 | Models, SQLite/MySQL DDL, repositories, course/question/live services, seed data, 56-PPT metadata, autosave/extend/force-submit/release backend, pytest suite |
| **Musab Khan** | 13 | React scaffold/design system, dashboards, course/question/exam/live/admin pages, global search UI, PPT download UI, phone LAN UI, screenshots, bright decks |
| **Shah Daud** | 18 | OpenAPI/Postman, diagrams, SRS/design/test docs, E2E evidence, screenshots, README, Viva, 10-minute deck/guide, phase report, final report, PDFs |
| **Total** | **57** | All four members contributed across all phases |

After v1.3-test, additional commits added the team photos and professor slide to the bright presentation decks and the final report preparation. `docs/test-evidence/git_contribution_summary.txt` contains the generated `git shortlog`, tag list and full commit log for verification.

### 7.3 Release tags and milestones

| Tag | Milestone |
|---|---|
| `v1.0-test` | Baseline: requirements, design, core implementation, first tests and documentation |
| `v1.1-test` | Teacher controls, live state sync, global search, five new courses, new teacher/PPT data, updated PDFs |
| `v1.2-test` | 56 chapter PPTX decks, downloadable PPT UI, new teacher Alex Morgan, fresh-student view, LAN/phone access |
| `v1.3-test` | Final team identities, day/phase contributions, expanded reports, GitHub guide, CI workflow, bright presentation decks and rebuilt PDFs |

### 7.4 Continuous integration workflow

Our GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push and pull request to `main`. It has three jobs:

1. **Backend tests:** Python 3.11, install `backend/requirements.txt`, run `python -m pytest -o addopts="" -q`.
2. **Frontend build:** Node 20, `npm ci` and `npm run build` to prove the React app builds and copies all 56 PPTX files.
3. **Repository sanity:** checks that README, D-1–D-4, the Project Report, 10-minute deck/script, Viva guide, OpenAPI file, both schema scripts and all 56 PPTX decks exist.

This workflow is a safety net: if someone breaks the build or removes a deliverable, CI shows it immediately.

### 7.5 How we used GitHub in the team

We kept one source of truth (`main`). Each logical change was committed with a clear message, and releases were tagged. Before integration, another member reviewed the change against the API contract and the UI. During the final phase we rewrote the history so every commit uses the correct four member identities, checked that no old placeholder authors remained, added the CI workflow and generated contribution evidence. We also kept `.env` and local database files out of Git; `.env.example` documents the required settings.

### 7.6 Teacher requirement coverage checklist

This table checks every technical requirement and deliverable from the course overview and phase documents against our project.

| Teacher requirement | Evidence in our project | Status |
|---|---|---|
| Full-stack separation: separate frontend and backend, REST/JSON | React 18 SPA (`frontend/`) + Flask REST API (`backend/`) | ✅ |
| User auth: register, login, logout, JWT + bcrypt | `auth_controller.py`, `security.py`, `AuthContext.jsx`; tested in pytest and E2E | ✅ |
| Role-based access, at least 2 roles | 3 roles: student, teacher, admin; `login_required(*roles)` + ownership checks | ✅ |
| At least 3 core business modules with CRUD | Courses, chapters, questions, exams, live sessions, announcements, discussions, admin users | ✅ |
| At least 12 documented REST endpoints | 57 paths / 79 operations in OpenAPI 3.0.3 + Swagger UI + Postman (88 requests) | ✅ |
| Complete frontend UI: navigation, forms, errors | 24 page modules, AppLayout, forms with validation, loading/error/empty states | ✅ |
| Database at least 5 related tables with foreign keys | 17 tables in 3NF; `PRAGMA foreign_keys=ON`; SQLite + MySQL DDL | ✅ |
| Search or filter in at least one module | Global role-aware search + course/category/exam/question filters | ✅ |
| Security: JWT on protected routes, no plaintext passwords | bcrypt hashes, HS256 JWT, answer-key stripping, withheld-result masking | ✅ |
| Error handling with correct HTTP status codes | 400/401/403/404/409/500 with unified JSON envelope | ✅ |
| Code quality: meaningful names, no dead code, comments | Controllers/services/repositories, pure helpers, clear names | ✅ |
| Responsive at 1280 px minimum | Tested at 1440/1280 px and 390 px phone; responsive CSS | ✅ |
| Testing: at least 15 cases + at least 5 unit tests | 32 functional cases, 16 unit tests, 72 total pytest, 21 E2E | ✅ |
| Git: at least 20 meaningful commits, all members contribute | 57 commits at v1.3-test, all four authors, conventional messages, CI | ✅ |
| D-1 SRS | `docs/D-1_SRS.md` / PDF: 81 FR, 24 NFR, use cases, data dictionary, traceability, glossary | ✅ |
| D-2 System Design & Development Report | `docs/D-2_System_Design.md` / PDF: architecture, 17-table ER, API table, security, wireframes | ✅ |
| D-3 Test Report | `docs/D-3_Test_Report.md` / PDF: test plan, 32 cases, 72 pytest, 21 E2E, 12-bug log | ✅ |
| D-4 Presentation Slides | `docs/D-4_Presentation.pptx`, bright 10-minute deck, bright phase report + PDFs | ✅ |
| D-5 README + full source code | `README.md`, `backend/`, `frontend/`, `database/schema.sql`, `database/schema_mysql.sql` | ✅ |
| Phase 1 report requirements | Day 1 requirements report, SRS with six sections and use-case diagram | ✅ |
| Phase 2 report requirements | Day 2 design report, three-tier architecture, ER diagram, API contract, 6 wireframes | ✅ |
| Phase 3 report requirements | Day 3 implementation, ≥5 pages, 3+ CRUD modules, ORM, JWT, JSON format, CORS | ✅ |
| Phase 4 report requirements | Day 3 testing report, freeze checklist, tag, evidence, regression results | ✅ |
| Defense: 10-minute live demo + 5-minute Q&A, all members explain | Demo script, speaking guide, Viva 46 Q&As, rehearsal; all members can explain any module | ✅ |
| All documents in English, no plagiarism, open-source libraries cited | English docs; README `## Academic integrity & citations`; original code | ✅ |
| Web access by phone/LAN (extra) | Flask/Vite bind `0.0.0.0`, dynamic API host, mobile screenshots | ✅ |
| Cloud deployment bonus (+5) | Not deployed to a paid cloud host; honestly not claimed | Not claimed |
| Advanced features bonus (+5) | Charts, CSV export, PPT downloads, live state sync, teacher controls, responsive UI | ✅ extra work done |

## 8. Results and Discussion

### 8.1 What we achieved

At the end of the project we have a working product with a rich demo dataset and complete documentation. The main numbers are below.

| Item | Final result |
|---|---|
| Accounts | 47 (40 students, 6 teachers, 1 administrator) |
| Courses | 13 (12 published + CS499 draft), including 5 new complete courses |
| Questions / exams | 85 questions across four types / 29 exams |
| Chapters and slides | 56 chapters, each with a real 5-slide PPTX deck (56 decks) |
| Enrollments / seeded attempts | 219 enrollments / 49 seeded attempts |
| Live sessions | 14 sessions with chat, Q&A and participant state |
| Database | 17 tables in 3NF, foreign keys enforced |
| API | 57 paths / 79 documented operations, Swagger UI, 88-request Postman collection |
| Frontend | 24 page modules, responsive at 1440 px, 1280 px and 390 px |
| Testing | 72/72 pytest, 21/21 Playwright E2E, 32/32 functional cases |
| Bugs | 12 found, fixed and verified; 0 Critical/Major open |
| Evidence | 62 screenshots, test logs, CSV export, Git contribution summary |
| Git history | 57 commits at `v1.3-test` + final updates, all four authors, tags, CI |

### 8.2 Screenshot tour of the final product

The following screenshots are from the running system. Many more (62 in total) are in `docs/screenshots/`.

<figure class="fig">
  <img src="screenshots/01_landing_hero.png" alt="StarClass landing page">
  <figcaption><b>Figure 15.</b> Landing page: live platform statistics and featured courses loaded from the public API.</figcaption>
</figure>

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/04_student_dashboard.png" alt="Student dashboard">
    <figcaption><b>Figure 16.</b> Student dashboard for Elena Petrova with enrolled courses, pending work, live sessions and recent results.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/20_teacher_dashboard.png" alt="Teacher dashboard">
    <figcaption><b>Figure 17.</b> Teacher dashboard showing courses, students, question bank, pending grading and average score.</figcaption>
  </figure>
</div>

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/12_exam_taking.png" alt="Exam taking page">
    <figcaption><b>Figure 18.</b> Student exam page with countdown, question navigator, flagging and autosave status.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/40_admin_dashboard.png" alt="Admin dashboard">
    <figcaption><b>Figure 19.</b> Admin dashboard: 47 accounts, 13 courses, 29 exams, 85 questions and enrollment charts.</figcaption>
  </figure>
</div>

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/43_admin_reports.png" alt="Admin reports">
    <figcaption><b>Figure 20.</b> Admin reports with course performance, top students and CSV export.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/45_swagger_docs.png" alt="Swagger API documentation">
    <figcaption><b>Figure 21.</b> Self-hosted Swagger UI showing all 79 documented API operations.</figcaption>
  </figure>
</div>

<div class="fig-row">
  <figure class="fig">
    <img src="screenshots/46_mobile_landing.png" alt="Mobile landing page">
    <figcaption><b>Figure 22.</b> Landing page on a phone-sized layout (390 px), reachable over the same Wi-Fi network.</figcaption>
  </figure>
  <figure class="fig">
    <img src="screenshots/47_mobile_dashboard.png" alt="Mobile dashboard">
    <figcaption><b>Figure 23.</b> Mobile student dashboard with the sidebar turned into a drawer and stacked cards.</figcaption>
  </figure>
</div>

### 8.3 Results against the grading rubric

The course overview gives 100 points plus up to 10 bonus points. Our honest self-assessment against that rubric is below.

| Rubric item | Points | How our project addresses it | Evidence |
|---|---:|---|---|
| Requirements (D-1) | 10 | 81 functional and 24 non-functional requirements, role/permission matrix, 7 use cases, use-case diagram, data dictionary, traceability and glossary | D-1 SRS + PDF; Section 3 |
| System Design (D-2) | 15 | Three-tier architecture, 17-table 3NF ER diagram and DDL, 57-path/79-operation API contract, security design, 6 wireframes, user flow | D-2 report + PDF; Figures 2–5 |
| Backend implementation | 25 | 79 REST operations, layered controllers/services/repositories, JWT + bcrypt + RBAC, ownership checks, transactions, 16 unit + 56 API tests | Backend source, OpenAPI, 72/72 pytest |
| Frontend implementation | 20 | 24 page modules, Ant Design UI, real API integration, loading/error/empty states, responsive laptop + phone layout, role dashboards | Frontend source, 62 screenshots |
| Test Report (D-3) | 10 | Test plan, 32 functional cases with evidence, 72 pytest, 21 E2E, 12-bug log with severity and fixes, freeze checklist | D-3 report + PDF + evidence files |
| Defense presentation | 15 | Bright 10-minute deck with team photos and professor slide, day/phase report, live demo script, 46 Viva Q&As, rehearsal | PPTX decks, speaking guide, Viva PDF |
| Git contribution | 5 | 57 commits at v1.3-test + final commits, all four members, real authors, tags, CI workflow, evidence summary | GitHub guide, Git history, evidence file |
| Cloud deployment bonus | +5 | Not completed; we did not claim it | — |
| Advanced features bonus | +5 | Teacher controls, real live state sync + moderation, global search, 56 PPT downloads, charts/CSV, mobile-responsive UI | Sections 5.4–5.9 |

We believe the strongest parts of our work are the teacher-controlled exam flow, the clearly separated architecture, the rich and honest test evidence, and the attention to security boundaries. The weakest area is real cloud deployment and real media streaming, which we list as future work.

### 8.4 What went well and what was difficult

**What went well:** the team communicated well and finished every deliverable before the deadline. Designing the database and API contract before writing pages saved a lot of rework. Automated tests gave us confidence to change code, and the browser tests found UI bugs that backend tests could never catch.

**What was difficult:** the live classroom needed careful state design, because microphone/camera/hand flags must belong to a specific participant in a specific session. The withheld-result rule touched many student endpoints, so we had to check every serializer. Keeping the documentation in sync with the code was also hard; we solved it by generating PDFs from Markdown and rebuilding them near the end.

## 9. Challenges and Lessons Learned

### 9.1 Main challenges and how we solved them

| Challenge | What happened | How we solved it |
|---|---|---|
| Real-time classroom without media servers | We wanted real microphone/camera/hand state without paying for a WebRTC service. | Added `live_participant_states` with one row per session and user, short polling, host moderation and a clear "simulated" label for screen share. Tested with two browsers. |
| Teacher control during an exam | Students can refresh or lose connection, and teachers may need to give extra time or stop an empty attempt. | Server autosave into `attempt_answers`, `attempt-state` polling, teacher monitor, +5 min extend, force-submit with `409` guards, and release/withhold results. |
| Many authorization boundaries | 3 roles × ownership × enrollment × attempt state creates many edge cases. | Central `login_required(*roles)` decorator, service ownership helpers, server-scoped search and explicit tests for 401/403/409. |
| Result leaking from another page | Even if the result page is locked, dashboard or notifications could reveal a score. | Masked every student-facing serializer while `results_released=false` and tested list, detail, dashboard and notifications. |
| Monitor ordering bug (BUG-011) | The teacher's running attempt was on page 2, behind completed attempts, because of the original sort order. | Sorted in-progress attempts first and verified with E2E-11. |
| Port and Swagger problems (BUG-008, BUG-009) | Port 5000 was already in use; Swagger UI rejected a spec mixed with legacy Swagger 2 fields. | Moved the API to 5050 and stripped legacy fields in `/api/openapi.json`. |
| Making the presentation readable in class | Dark slides were hard to read on a classroom projector. | Rebuilt the decks with bright white/pastel backgrounds, large dark text, team photos and a professor appreciation slide. |

### 9.2 Lessons learned

1. **Write requirements before code.** Even a simple requirement table prevents confusion later. The permission matrix was used in almost every code review.
2. **Design the database and API first.** Once the tables and endpoints were clear, backend and frontend work could run in parallel.
3. **Security belongs on the server.** Hiding a button is not security; the API must check roles, ownership and state every time.
4. **Test with real users and real browsers.** Playwright found issues that unit tests missed, such as the monitor sort order and responsive layout problems.
5. **Keep documentation honest.** Listing our real bugs and limitations made our report stronger, not weaker.
6. **Use Git from day one.** Small commits with clear messages make it easy to see who did what and to recover from mistakes.

## 10. Limitations and Future Work

We are proud of what we built, but we know it is not perfect. The table below lists the main limitations and the improvements we would make next.

| Current limitation | Why it exists | Next improvement |
|---|---|---|
| Audio/video streams and screen sharing are not real; only state is synchronised | No WebRTC/media server in course scope | Integrate WebRTC (for example LiveKit or Janus) for real audio/video and screen sharing, reusing the existing participant state and moderation rules |
| Live chat, state, monitor and attempt-state use polling | Simple and reliable with Flask dev server | Replace polling with WebSocket/Socket.IO push channels for instant updates |
| JWT stored in `localStorage`; no token refresh or denylist | Simple SPA authentication for the course demo | Short-lived access token + httpOnly refresh cookie + CSRF protection + token denylist |
| SQLite local database; no cloud deployment | Zero-config demo and offline defense | Deploy React build + Flask API to a cloud host with HTTPS, Gunicorn, PostgreSQL/MySQL and object storage |
| Search uses SQL `LIKE` | Small demo dataset (85 questions, 13 courses) | Use SQLite FTS5 or MySQL FULLTEXT, or an external search engine |
| No file upload UI for teachers | PPT decks generated by script | Add teacher upload for PPT/PDF materials with validation and storage |
| No login rate limiting or CAPTCHA | Out of scope | Add rate limiting and CAPTCHA on login/submit endpoints |
| No email/SMS notifications | Out of scope | Add email notifications for deadlines, released results and live sessions |
| Phone access only on same Wi-Fi | No public tunnel or cloud host | Use a secure tunnel or cloud deployment for access outside the classroom |

We would also like to add a mobile PWA install option, a question import/export feature (Excel/CSV), a calendar view of deadlines, and more analytics charts for teachers. If we had more time, we would also run a small usability test with more students and collect their feedback formally.

## 11. Conclusion

StarClass started as a simple course topic, "Online Quiz and Self-Assessment Tool", and grew into a complete, role-based learning platform. It brings courses, materials, a question bank, teacher-controlled timed exams, a synchronised live classroom, role-aware search and administration into one place. The system follows the course requirements: a React front end and a Flask REST API are properly separated, authentication uses JWT and bcrypt, the database has 17 normalised tables with enforced foreign keys, and the API has 79 documented operations. We tested the project with 72 backend tests, 21 browser flows and 32 functional cases, and we fixed 12 real bugs along the way.

For our team, the project was also a lesson in working together. We learned how to plan in phases, share a codebase, review each other's work, use Git properly and explain our decisions honestly. We would like to thank **Prof. Tan Ling (谈玲)** again for her guidance, encouragement and valuable teaching throughout the course. We are ready to demonstrate StarClass live and answer any questions about the database, API, frontend or testing.

## References

1. Software Project Development Training course materials: *Course Overview*, *Phase 1 Requirements (v2)*, *Phase 2 Design (v2)*, *Phase 3 Development (v2)* and *Phase 4 Testing (v2)*, Nanjing University of Information Science and Technology (NUIST), 2026.
2. React Team. *React Documentation*. https://react.dev/
3. Vite. *Vite Guide*. https://vite.dev/
4. Ant Design. *Ant Design 5 Documentation*. https://ant.design/
5. Pallets Projects. *Flask Documentation*. https://flask.palletsprojects.com/
6. SQLAlchemy. *SQLAlchemy 2.0 Documentation*. https://docs.sqlalchemy.org/
7. Jones, M., Bradley, J., and Sakimura, N. *JSON Web Token (JWT), RFC 7519*. IETF, 2015.
8. Provos, N. and Mazières, D. *A Future-Adaptable Password Scheme*. USENIX, 1999. (bcrypt)
9. Playwright. *Playwright Documentation*. https://playwright.dev/
10. pytest. *pytest Documentation*. https://docs.pytest.org/
11. OWASP Foundation. *Authentication Cheat Sheet and Authorization Cheat Sheet*. https://cheatsheetseries.owasp.org/
12. OpenAPI Initiative. *OpenAPI Specification 3.0.3*. https://spec.openapis.org/oas/v3.0.3

## Declaration

We declare that this project is our own original work for the Software Project Development Training course. We have cited all external libraries and resources in the README and references. All four team members understand the system and can explain the database schema, API logic, frontend flow and testing evidence during the viva.

| Member | Role | Student ID | Signature | Date |
|---|---|---|---|---|
| **Khattak Naid Khan** | Team Leader | 202353080141 | ____________________ | 2026-12-24 |
| **Mubashir Ali** | Team Member | 202353080133 | ____________________ | 2026-12-24 |
| **Musab Khan** | Team Member | 202353080123 | ____________________ | 2026-12-24 |
| **Shah Daud** | Team Member | 202353080169 | ____________________ | 2026-12-24 |

## Appendix A: Demo Accounts and Quick Run Guide

### A.1 Quick run steps

1. Open a terminal in the project folder (`starclass`).
2. Reset the demo data if needed: `cd backend` → `python -m starclass.seed --reset` → `cd ..`.
3. Start the backend: `cd backend` → `python run.py` (API on `http://127.0.0.1:5050`).
4. In a second terminal start the frontend: `cd frontend` → `npm install` → `npm run build` → `npm run preview` (app on `http://127.0.0.1:5173`).
5. Open the app in Chrome. Use the one-click demo buttons on the login page or the accounts below.
6. For phone access on the same Wi-Fi: find the laptop IPv4 address with `ipconfig`, then open `http://<laptop-IP>:5173` on the phone. Swagger UI: `http://<laptop-IP>:5050/api/docs/`.

### A.2 Main demo accounts

| Role | Email | Password | Notes |
|---|---|---|---|
| New teacher | `alex.morgan@starclass.edu` | `Teacher@123` | Alex Morgan: CS305 + DB230, 21 students, 14 questions, 5 exams, PPT downloads, upcoming live clinic |
| Teacher | `teacher@starclass.edu` | `Teacher@123` | Daniel Chen: CS201, SWE301, CS499 draft |
| Teacher | `rachel.green@starclass.edu` | `Teacher@123` | Rachel Green: CS101, CYB220 |
| Active student | `student@starclass.edu` | `Student@123` | Elena Petrova (`SC2026001`), 7 courses with results, attempts and live sessions |
| Student (withheld demo) | `sofia.garcia@student.starclass.edu` | `Student@123` | Sofia Garcia (`SC2026005`), locked result page demo |
| Administrator | `admin@starclass.edu` | `Admin@12345` | Amelia Carter, full admin access |
| Fresh student | Register at `/register` | own password | Starts with an empty dashboard |

### A.3 Useful verification commands

```bat
:: Backend tests (expected: 72 passed)
cd backend
python -m pytest -o addopts="" -q

:: Frontend production build (copies 56 PPTX files into dist/course_materials)
cd frontend
npm run build

:: Browser E2E evidence (servers and Chrome must be running)
python scripts\e2e_evidence.py

:: Git contribution evidence
python scripts\export_git_evidence.py
```

<div style="break-before: page;"></div>

### A.4 Ten-minute live demonstration plan

| Time | What to show |
|---|---|
| 0:00–0:40 | Open landing page, show live statistics and featured courses. |
| 0:40–2:00 | Log in as active student; show dashboard, global search, catalog, enroll, course chapters and **Download PPTX**. |
| 2:00–3:30 | Start a timed exam, answer a question, show autosave status and submit; show the locked "results withheld" page. |
| 3:30–5:00 | Log in as teacher Alex Morgan; show dashboard, two courses, PPT materials, question bank and exam builder. |
| 5:00–6:20 | Open attempts monitor; show in-progress attempt first, **+5 min**, **Force submit**, grade a short answer and **Release results**. |
| 6:20–7:00 | Return to student and show the released score, feedback and answer review. |
| 7:00–8:20 | Open live classroom in two browsers; show chat/Q&A, mic/camera/hand sync, host **Mute all** and unmute. |
| 8:20–9:00 | Log in as admin; show dashboard, user search (Rachel Green), reports, CSV export and audit log. |
| 9:00–9:40 | Open Swagger UI (79 operations); mention tests/GitHub repository. |
| 9:40–10:00 | Conclusion and thank-you slide; invite questions. |

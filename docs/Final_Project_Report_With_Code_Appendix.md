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

## Appendix B: Core Source Code

The complete source code — every backend module, every frontend page, styles, tests, scripts and database scripts — is included in the submitted ZIP archive and in the GitHub repository. This appendix prints the core files that best explain how StarClass works: the database schema, security and grading helpers, the main exam and live services, the exam controller, and the most important frontend modules. Each listing is a complete file copied from the final project, not a shortened excerpt.

<table class="code-summary"><thead><tr><th>Listing</th><th>File</th><th>Lines</th><th>Purpose</th></tr></thead><tbody>
<tr><td>B.1</td><td><code>database/schema.sql</code></td><td>410</td><td>Complete 17-table SQLite schema with indexes and constraints</td></tr>
<tr><td>B.2</td><td><code>backend/starclass/security.py</code></td><td>120</td><td>bcrypt hashing, JWT issuing/validation and role decorator</td></tr>
<tr><td>B.3</td><td><code>backend/starclass/grading.py</code></td><td>133</td><td>Answer normalisation and objective grading rules</td></tr>
<tr><td>B.4</td><td><code>backend/starclass/services/auth_service.py</code></td><td>101</td><td>Registration, login, profile and password service</td></tr>
<tr><td>B.5</td><td><code>backend/starclass/services/exam_service.py</code></td><td>724</td><td>Exam authoring, delivery, autosave, monitor, extend, force-submit, release and grading</td></tr>
<tr><td>B.6</td><td><code>backend/starclass/services/live_service.py</code></td><td>307</td><td>Live sessions, chat, participant state sync and host moderation</td></tr>
<tr><td>B.7</td><td><code>backend/starclass/services/search_service.py</code></td><td>102</td><td>Role-scoped global search queries</td></tr>
<tr><td>B.8</td><td><code>backend/starclass/controllers/exams_controller.py</code></td><td>146</td><td>REST endpoints for exam and attempt actions</td></tr>
<tr><td>B.9</td><td><code>frontend/src/api/client.js</code></td><td>67</td><td>Axios client, JWT header and LAN API host detection</td></tr>
<tr><td>B.10</td><td><code>frontend/src/context/AuthContext.jsx</code></td><td>122</td><td>Login session persistence and role-aware auth context</td></tr>
<tr><td>B.11</td><td><code>frontend/src/App.jsx</code></td><td>137</td><td>Application routes and protected route mapping</td></tr>
<tr><td>B.12</td><td><code>frontend/src/components/GlobalSearch.jsx</code></td><td>128</td><td>Header search UI with grouped results</td></tr>
<tr><td>B.13</td><td><code>frontend/src/pages/TakeExamPage.jsx</code></td><td>627</td><td>Timed exam page with local/server autosave and state polling</td></tr>
</tbody></table>

<h3 class="file-title">B.1 database/schema.sql</h3>
<p class="file-meta">File: <code>database/schema.sql</code> · 410 lines · complete listing</p>

```sql
-- ============================================================================
-- StarClass Learning Platform - SQLite schema (Third Normal Form, 16 tables)
-- Auto-exported from the SQLAlchemy metadata. Run with: sqlite3 starclass.db < schema.sql
-- Foreign keys are enforced by SQLite when PRAGMA foreign_keys = ON (set by the app).
-- ============================================================================
PRAGMA foreign_keys = ON;

-- TABLE: users
CREATE TABLE users (
	id INTEGER NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	full_name VARCHAR(80) NOT NULL, 
	role VARCHAR(20) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	student_no VARCHAR(40), 
	bio VARCHAR(300) NOT NULL, 
	avatar_color VARCHAR(20) NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_users_role CHECK (role IN ('student','teacher','admin')), 
	CONSTRAINT ck_users_status CHECK (status IN ('active','blocked')), 
	UNIQUE (student_no)
);

-- TABLE: courses
CREATE TABLE courses (
	id INTEGER NOT NULL, 
	title VARCHAR(140) NOT NULL, 
	code VARCHAR(24) NOT NULL, 
	description TEXT NOT NULL, 
	category VARCHAR(60) NOT NULL, 
	cover_color VARCHAR(20) NOT NULL, 
	teacher_id INTEGER NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_courses_status CHECK (status IN ('draft','published','archived')), 
	FOREIGN KEY(teacher_id) REFERENCES users (id) ON DELETE RESTRICT
);

-- TABLE: audit_logs
CREATE TABLE audit_logs (
	id INTEGER NOT NULL, 
	user_id INTEGER, 
	action VARCHAR(80) NOT NULL, 
	entity_type VARCHAR(40) NOT NULL, 
	entity_id INTEGER, 
	detail VARCHAR(500) NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE SET NULL
);

-- TABLE: enrollments
CREATE TABLE enrollments (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	student_id INTEGER NOT NULL, 
	enrolled_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_enrollments_course_student UNIQUE (course_id, student_id), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
	FOREIGN KEY(student_id) REFERENCES users (id) ON DELETE CASCADE
);

-- TABLE: chapters
CREATE TABLE chapters (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	title VARCHAR(160) NOT NULL, 
	content TEXT NOT NULL, 
	resource_url VARCHAR(500) NOT NULL, 
	material_file VARCHAR(255) NOT NULL, 
	material_title VARCHAR(160) NOT NULL, 
	order_index INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE
);

-- TABLE: questions
CREATE TABLE questions (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	teacher_id INTEGER NOT NULL, 
	type VARCHAR(24) NOT NULL, 
	difficulty VARCHAR(12) NOT NULL, 
	stem TEXT NOT NULL, 
	correct_answer TEXT NOT NULL, 
	explanation TEXT NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_questions_type CHECK (type IN ('single_choice','multiple_choice','true_false','short_answer')), 
	CONSTRAINT ck_questions_difficulty CHECK (difficulty IN ('easy','medium','hard')), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
	FOREIGN KEY(teacher_id) REFERENCES users (id) ON DELETE RESTRICT
);

-- TABLE: exams
CREATE TABLE exams (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	teacher_id INTEGER NOT NULL, 
	title VARCHAR(160) NOT NULL, 
	description TEXT NOT NULL, 
	start_at DATETIME NOT NULL, 
	end_at DATETIME NOT NULL, 
	duration_minutes INTEGER NOT NULL, 
	pass_score INTEGER NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	shuffle_questions BOOLEAN NOT NULL, 
	show_answers BOOLEAN NOT NULL, 
	results_released BOOLEAN NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_exams_status CHECK (status IN ('draft','published','closed')), 
	CONSTRAINT ck_exams_duration CHECK (duration_minutes > 0), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
	FOREIGN KEY(teacher_id) REFERENCES users (id) ON DELETE RESTRICT
);

-- TABLE: live_sessions
CREATE TABLE live_sessions (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	teacher_id INTEGER NOT NULL, 
	title VARCHAR(160) NOT NULL, 
	description TEXT NOT NULL, 
	start_at DATETIME NOT NULL, 
	end_at DATETIME NOT NULL, 
	meeting_code VARCHAR(24) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_live_sessions_status CHECK (status IN ('scheduled','live','ended')), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
	FOREIGN KEY(teacher_id) REFERENCES users (id) ON DELETE RESTRICT, 
	UNIQUE (meeting_code)
);

-- TABLE: announcements
CREATE TABLE announcements (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	title VARCHAR(180) NOT NULL, 
	content TEXT NOT NULL, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
	FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE CASCADE
);

-- TABLE: discussions
CREATE TABLE discussions (
	id INTEGER NOT NULL, 
	course_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	title VARCHAR(180) NOT NULL, 
	content TEXT NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(course_id) REFERENCES courses (id) ON DELETE CASCADE, 
	FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE CASCADE
);

-- TABLE: question_options
CREATE TABLE question_options (
	id INTEGER NOT NULL, 
	question_id INTEGER NOT NULL, 
	option_key VARCHAR(4) NOT NULL, 
	option_text VARCHAR(500) NOT NULL, 
	is_correct BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_question_options_key UNIQUE (question_id, option_key), 
	FOREIGN KEY(question_id) REFERENCES questions (id) ON DELETE CASCADE
);

-- TABLE: exam_questions
CREATE TABLE exam_questions (
	id INTEGER NOT NULL, 
	exam_id INTEGER NOT NULL, 
	question_id INTEGER NOT NULL, 
	points INTEGER NOT NULL, 
	order_index INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_exam_questions_exam_question UNIQUE (exam_id, question_id), 
	CONSTRAINT ck_exam_questions_points CHECK (points > 0), 
	FOREIGN KEY(exam_id) REFERENCES exams (id) ON DELETE CASCADE, 
	FOREIGN KEY(question_id) REFERENCES questions (id) ON DELETE CASCADE
);

-- TABLE: exam_attempts
CREATE TABLE exam_attempts (
	id INTEGER NOT NULL, 
	exam_id INTEGER NOT NULL, 
	student_id INTEGER NOT NULL, 
	started_at DATETIME NOT NULL, 
	expires_at DATETIME NOT NULL, 
	submitted_at DATETIME, 
	status VARCHAR(20) NOT NULL, 
	objective_score FLOAT NOT NULL, 
	subjective_score FLOAT NOT NULL, 
	score FLOAT NOT NULL, 
	tab_switch_count INTEGER NOT NULL, 
	graded_by INTEGER, 
	graded_at DATETIME, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_exam_attempts_exam_student UNIQUE (exam_id, student_id), 
	CONSTRAINT ck_exam_attempts_status CHECK (status IN ('in_progress','submitted','graded')), 
	FOREIGN KEY(exam_id) REFERENCES exams (id) ON DELETE CASCADE, 
	FOREIGN KEY(student_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(graded_by) REFERENCES users (id) ON DELETE SET NULL
);

-- TABLE: live_messages
CREATE TABLE live_messages (
	id INTEGER NOT NULL, 
	session_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	content TEXT NOT NULL, 
	message_type VARCHAR(16) NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_live_messages_type CHECK (message_type IN ('chat','question','answer')), 
	FOREIGN KEY(session_id) REFERENCES live_sessions (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- TABLE: discussion_replies
CREATE TABLE discussion_replies (
	id INTEGER NOT NULL, 
	discussion_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	content TEXT NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(discussion_id) REFERENCES discussions (id) ON DELETE CASCADE, 
	FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE CASCADE
);

-- TABLE: attempt_answers
CREATE TABLE attempt_answers (
	id INTEGER NOT NULL, 
	attempt_id INTEGER NOT NULL, 
	question_id INTEGER NOT NULL, 
	answer_text TEXT, 
	is_correct BOOLEAN, 
	points_awarded FLOAT NOT NULL, 
	graded BOOLEAN NOT NULL, 
	teacher_feedback TEXT NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_attempt_answers_attempt_question UNIQUE (attempt_id, question_id), 
	FOREIGN KEY(attempt_id) REFERENCES exam_attempts (id) ON DELETE CASCADE, 
	FOREIGN KEY(question_id) REFERENCES questions (id) ON DELETE CASCADE
);

-- TABLE: live_participant_states
CREATE TABLE live_participant_states (
	id INTEGER NOT NULL, 
	session_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	is_muted BOOLEAN NOT NULL, 
	is_video_on BOOLEAN NOT NULL, 
	hand_raised BOOLEAN NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_live_participant_states_session_user UNIQUE (session_id, user_id), 
	FOREIGN KEY(session_id) REFERENCES live_sessions (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- INDEX: ix_users_role
CREATE INDEX ix_users_role ON users (role);

-- INDEX: ix_users_email
CREATE UNIQUE INDEX ix_users_email ON users (email);

-- INDEX: ix_courses_title
CREATE INDEX ix_courses_title ON courses (title);

-- INDEX: ix_courses_teacher_id
CREATE INDEX ix_courses_teacher_id ON courses (teacher_id);

-- INDEX: ix_courses_category
CREATE INDEX ix_courses_category ON courses (category);

-- INDEX: ix_courses_code
CREATE UNIQUE INDEX ix_courses_code ON courses (code);

-- INDEX: ix_courses_status
CREATE INDEX ix_courses_status ON courses (status);

-- INDEX: ix_audit_logs_action
CREATE INDEX ix_audit_logs_action ON audit_logs (action);

-- INDEX: ix_audit_logs_user_id
CREATE INDEX ix_audit_logs_user_id ON audit_logs (user_id);

-- INDEX: ix_audit_logs_created_at
CREATE INDEX ix_audit_logs_created_at ON audit_logs (created_at);

-- INDEX: ix_enrollments_student_id
CREATE INDEX ix_enrollments_student_id ON enrollments (student_id);

-- INDEX: ix_enrollments_course_id
CREATE INDEX ix_enrollments_course_id ON enrollments (course_id);

-- INDEX: ix_chapters_course_id
CREATE INDEX ix_chapters_course_id ON chapters (course_id);

-- INDEX: ix_questions_type
CREATE INDEX ix_questions_type ON questions (type);

-- INDEX: ix_questions_difficulty
CREATE INDEX ix_questions_difficulty ON questions (difficulty);

-- INDEX: ix_questions_course_id
CREATE INDEX ix_questions_course_id ON questions (course_id);

-- INDEX: ix_questions_teacher_id
CREATE INDEX ix_questions_teacher_id ON questions (teacher_id);

-- INDEX: ix_exams_course_id
CREATE INDEX ix_exams_course_id ON exams (course_id);

-- INDEX: ix_exams_title
CREATE INDEX ix_exams_title ON exams (title);

-- INDEX: ix_exams_status
CREATE INDEX ix_exams_status ON exams (status);

-- INDEX: ix_exams_teacher_id
CREATE INDEX ix_exams_teacher_id ON exams (teacher_id);

-- INDEX: ix_live_sessions_status
CREATE INDEX ix_live_sessions_status ON live_sessions (status);

-- INDEX: ix_live_sessions_teacher_id
CREATE INDEX ix_live_sessions_teacher_id ON live_sessions (teacher_id);

-- INDEX: ix_live_sessions_title
CREATE INDEX ix_live_sessions_title ON live_sessions (title);

-- INDEX: ix_live_sessions_course_id
CREATE INDEX ix_live_sessions_course_id ON live_sessions (course_id);

-- INDEX: ix_announcements_course_id
CREATE INDEX ix_announcements_course_id ON announcements (course_id);

-- INDEX: ix_announcements_author_id
CREATE INDEX ix_announcements_author_id ON announcements (author_id);

-- INDEX: ix_discussions_course_id
CREATE INDEX ix_discussions_course_id ON discussions (course_id);

-- INDEX: ix_discussions_author_id
CREATE INDEX ix_discussions_author_id ON discussions (author_id);

-- INDEX: ix_question_options_question_id
CREATE INDEX ix_question_options_question_id ON question_options (question_id);

-- INDEX: ix_exam_questions_exam_id
CREATE INDEX ix_exam_questions_exam_id ON exam_questions (exam_id);

-- INDEX: ix_exam_questions_question_id
CREATE INDEX ix_exam_questions_question_id ON exam_questions (question_id);

-- INDEX: ix_exam_attempts_student_id
CREATE INDEX ix_exam_attempts_student_id ON exam_attempts (student_id);

-- INDEX: ix_exam_attempts_status
CREATE INDEX ix_exam_attempts_status ON exam_attempts (status);

-- INDEX: ix_exam_attempts_exam_id
CREATE INDEX ix_exam_attempts_exam_id ON exam_attempts (exam_id);

-- INDEX: ix_live_messages_user_id
CREATE INDEX ix_live_messages_user_id ON live_messages (user_id);

-- INDEX: ix_live_messages_session_id
CREATE INDEX ix_live_messages_session_id ON live_messages (session_id);

-- INDEX: ix_discussion_replies_author_id
CREATE INDEX ix_discussion_replies_author_id ON discussion_replies (author_id);

-- INDEX: ix_discussion_replies_discussion_id
CREATE INDEX ix_discussion_replies_discussion_id ON discussion_replies (discussion_id);

-- INDEX: ix_attempt_answers_attempt_id
CREATE INDEX ix_attempt_answers_attempt_id ON attempt_answers (attempt_id);

-- INDEX: ix_attempt_answers_question_id
CREATE INDEX ix_attempt_answers_question_id ON attempt_answers (question_id);

-- INDEX: ix_live_participant_states_session_id
CREATE INDEX ix_live_participant_states_session_id ON live_participant_states (session_id);

-- INDEX: ix_live_participant_states_user_id
CREATE INDEX ix_live_participant_states_user_id ON live_participant_states (user_id);
```

<h3 class="file-title">B.2 backend/starclass/security.py</h3>
<p class="file-meta">File: <code>backend/starclass/security.py</code> · 120 lines · complete listing</p>

```python
"""Password hashing (bcrypt), JWT issuing/validation and RBAC decorators."""
from datetime import datetime, timedelta, timezone
from functools import wraps

import bcrypt
import jwt
from flask import current_app, g, request

from .errors import ApiError
from .extensions import db
from .models import User


def hash_password(password):
    """Hash a plaintext password with bcrypt using a unique per-password salt."""
    rounds = int(current_app.config.get("BCRYPT_ROUNDS", 12)) if current_app else 12
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=rounds)).decode("utf-8")


def verify_password(password, password_hash):
    """Verify a password against a stored bcrypt hash without leaking errors."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(user):
    """Create a signed HS256 JWT containing only non-sensitive claims."""
    now = datetime.now(timezone.utc)
    hours = int(current_app.config.get("JWT_EXPIRES_HOURS", 24))
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "name": user.full_name,
        "iat": now,
        "exp": now + timedelta(hours=hours),
    }
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config.get("JWT_ALGORITHM", "HS256"),
    )
    return token, now + timedelta(hours=hours)


def decode_access_token(token):
    """Decode and validate a JWT, raising 401 ApiErrors for invalid/expired tokens."""
    try:
        return jwt.decode(
            token,
            current_app.config["JWT_SECRET_KEY"],
            algorithms=[current_app.config.get("JWT_ALGORITHM", "HS256")],
        )
    except jwt.ExpiredSignatureError:
        raise ApiError("Your session has expired. Please log in again.", 401, 40102)
    except jwt.InvalidTokenError:
        raise ApiError("Invalid authentication token.", 401, 40101)


def extract_bearer_token():
    header = request.headers.get("Authorization", "")
    if not header:
        raise ApiError("Authentication required. Please log in.", 401, 40101)
    parts = header.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise ApiError("Invalid authorization header.", 401, 40101)
    return parts[1].strip()


def get_current_user():
    """Resolve and return the active user for the current request (or raise 401/403)."""
    payload = decode_access_token(extract_bearer_token())
    subject = payload.get("sub")
    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        raise ApiError("Invalid authentication token.", 401, 40101)
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("Account no longer exists.", 401, 40101)
    if user.status == "blocked":
        raise ApiError("Your account has been blocked. Please contact the administrator.", 403, 40302)
    return user


def login_required(*roles):
    """Protect a route with JWT authentication and optional role-based access control."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if roles and user.role not in roles:
                raise ApiError("You do not have permission to perform this action.", 403, 40301)
            g.current_user = user
            return view(*args, **kwargs)

        return wrapper

    return decorator


def is_admin(user):
    return user is not None and user.role == "admin"


def is_teacher(user):
    return user is not None and user.role == "teacher"


def is_student(user):
    return user is not None and user.role == "student"


def ensure_owner_or_admin(user, owner_id, resource="resource"):
    """Raise 403 unless the user is an administrator or owns the resource."""
    if user.role == "admin" or owner_id == user.id:
        return
    raise ApiError(f"You do not have permission to modify this {resource}.", 403, 40301)
```

<h3 class="file-title">B.3 backend/starclass/grading.py</h3>
<p class="file-meta">File: <code>backend/starclass/grading.py</code> · 133 lines · complete listing</p>

```python
"""Pure answer normalization and objective grading helpers.

Keeping grading logic in pure functions makes it easy to unit test and guarantees
that seed data, automatic submission grading and manual re-grading agree.
"""

OBJECTIVE_TYPES = ("single_choice", "multiple_choice", "true_false")


def is_objective(question_type):
    return question_type in OBJECTIVE_TYPES


def is_true(value):
    return bool(value)


def normalize_true_false(value):
    """Normalize true/false inputs to 'true' or 'false' (or None when blank)."""
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value).strip().lower()
    if text in ("true", "t", "1", "yes"):
        return "true"
    if text in ("false", "f", "0", "no"):
        return "false"
    return None


def normalize_choice(value):
    """Normalize single/multiple choice answers into a sorted list of unique keys."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        raw_items = list(value)
    else:
        text = str(value).strip()
        if not text:
            return []
        raw_items = text.replace(";", ",").replace("|", ",").split(",")
    keys = []
    for item in raw_items:
        key = str(item).strip().upper()
        if key and key not in keys:
            keys.append(key)
    return sorted(keys)


def normalize_answer(question, raw_answer):
    """Normalize a raw student answer according to the question type."""
    qtype = question.type
    if qtype in ("single_choice", "multiple_choice"):
        keys = normalize_choice(raw_answer)
        if not keys:
            return None
        if qtype == "single_choice":
            return keys[0]
        return ",".join(keys)
    if qtype == "true_false":
        return normalize_true_false(raw_answer)
    if qtype == "short_answer":
        if raw_answer is None:
            return None
        text = str(raw_answer).strip()
        return text[:5000] if text else None
    return None


def correct_keys(question):
    """Return the sorted list of correct option keys for a choice question."""
    return sorted(option.option_key.upper() for option in question.options if option.is_correct)


def correct_answer_text(question):
    """Human readable canonical correct answer for display and reporting."""
    if question.type in ("single_choice", "multiple_choice"):
        return ",".join(correct_keys(question))
    if question.type == "true_false":
        return normalize_true_false(question.correct_answer) or ""
    return (question.correct_answer or "").strip()


def grade_objective(question, raw_answer):
    """Grade an objective question.

    Returns (normalized_answer, is_correct, canonical_correct_answer).
    For short-answer questions is_correct is None because manual grading is needed.
    """
    normalized = normalize_answer(question, raw_answer)
    canonical = correct_answer_text(question)

    if question.type == "single_choice":
        selected = normalize_choice(normalized)
        expected = correct_keys(question)
        return normalized, len(expected) == 1 and selected == expected, canonical

    if question.type == "multiple_choice":
        selected = normalize_choice(normalized)
        expected = correct_keys(question)
        return normalized, bool(expected) and selected == expected, canonical

    if question.type == "true_false":
        return normalized, normalized is not None and normalized == canonical, canonical

    return normalized, None, canonical


def question_public_dict(question, include_answer=False):
    """Serialize a question safely for exam delivery (answers stripped by default)."""
    data = {
        "id": question.id,
        "type": question.type,
        "difficulty": question.difficulty,
        "stem": question.stem,
        "options": [
            {"key": option.option_key, "text": option.option_text}
            for option in sorted(question.options, key=lambda item: item.option_key)
        ],
    }
    if include_answer:
        data["correct_answer"] = correct_answer_text(question)
        data["explanation"] = question.explanation
        data["options"] = [
            {
                "key": option.option_key,
                "text": option.option_text,
                "is_correct": bool(option.is_correct),
            }
            for option in sorted(question.options, key=lambda item: item.option_key)
        ]
    return data
```

<h3 class="file-title">B.4 backend/starclass/services/auth_service.py</h3>
<p class="file-meta">File: <code>backend/starclass/services/auth_service.py</code> · 101 lines · complete listing</p>

```python
"""Authentication and personal profile business logic."""
from ..errors import ApiError
from ..extensions import db
from ..models import User
from ..repositories import UserRepository
from ..security import create_access_token, hash_password, verify_password
from ..utils import (
    AVATAR_COLORS,
    choice,
    optional_text,
    required_text,
    validate_email,
    validate_password,
)
from .common import record_audit


def _avatar_for(email):
    return AVATAR_COLORS[sum(ord(char) for char in email) % len(AVATAR_COLORS)]


class AuthService:
    @staticmethod
    def register(data):
        full_name = required_text(data, "full_name", "Full name", 2, 80)
        email = validate_email(data.get("email"))
        password = validate_password(data.get("password"))
        role = choice(data.get("role", "student"), ("student", "teacher"), "role", "Role")

        student_no = optional_text(data, "student_no", "Student number", 40) or None
        if role == "teacher":
            student_no = None
        if UserRepository.get_by_email(email):
            raise ApiError("An account with this email already exists.", 409, 40901)
        if student_no and UserRepository.get_by_student_no(student_no):
            raise ApiError("This student number is already registered.", 409, 40902)

        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role=role,
            status="active",
            student_no=student_no,
            avatar_color=_avatar_for(email),
        )
        UserRepository.add(user)
        db.session.flush()
        record_audit(user, "user.registered", "user", user.id, f"{role.title()} account created: {email}")
        db.session.commit()
        token, _ = create_access_token(user)
        return user, token

    @staticmethod
    def login(data):
        email = data.get("email")
        password = data.get("password")
        if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:
            raise ApiError("Email and password are required.", 400)
        email = email.strip().lower()
        user = UserRepository.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise ApiError("Invalid email or password.", 401, 40103)
        if user.status == "blocked":
            raise ApiError("Your account has been blocked. Please contact the administrator.", 403, 40302)
        token, expires_at = create_access_token(user)
        return user, token, expires_at

    @staticmethod
    def update_profile(user, data):
        if "full_name" in data:
            user.full_name = required_text(data, "full_name", "Full name", 2, 80)
        if "student_no" in data and user.role == "student":
            student_no = optional_text(data, "student_no", "Student number", 40) or None
            if student_no:
                existing = UserRepository.get_by_student_no(student_no)
                if existing and existing.id != user.id:
                    raise ApiError("This student number is already registered.", 409, 40902)
            user.student_no = student_no
        if "bio" in data:
            user.bio = optional_text(data, "bio", "Bio", 300)
        if "avatar_color" in data and data["avatar_color"]:
            user.avatar_color = choice(data["avatar_color"], AVATAR_COLORS, "avatar_color", "Avatar color")
        db.session.commit()
        return user

    @staticmethod
    def change_password(user, data):
        current_password = data.get("current_password")
        new_password = data.get("new_password")
        if not isinstance(current_password, str) or not current_password:
            raise ApiError("Current password is required.", 400)
        if not verify_password(current_password, user.password_hash):
            raise ApiError("Current password is incorrect.", 400, 40002)
        new_password = validate_password(new_password, "New password")
        if current_password == new_password:
            raise ApiError("New password must be different from the current password.", 400)
        user.password_hash = hash_password(new_password)
        record_audit(user, "user.password_changed", "user", user.id, "Password updated by account owner")
        db.session.commit()
        return user
```

<h3 class="file-title">B.5 backend/starclass/services/exam_service.py</h3>
<p class="file-meta">File: <code>backend/starclass/services/exam_service.py</code> · 724 lines · complete listing</p>

```python
"""Exam lifecycle, delivery, submission, auto-grading and manual grading logic."""
import random

from ..errors import ApiError
from ..extensions import db
from ..grading import grade_objective, is_objective
from ..models import AttemptAnswer, Exam, ExamAttempt, ExamQuestion
from ..repositories import (
    CourseRepository,
    ExamRepository,
    QuestionRepository,
)
from ..serializers import (
    exam_total_points,
    request_phase,
    serialize_attempt_detail,
    serialize_attempt_summary,
    serialize_exam_detail,
    serialize_exam_summary,
)
from ..utils import (
    EXAM_STATUSES,
    choice,
    optional_text,
    parse_bool,
    parse_datetime,
    parse_int,
    required_text,
    to_iso,
    utcnow,
)
from .common import record_audit


def _get_exam_or_404(exam_id):
    exam = ExamRepository.get(exam_id)
    if exam is None:
        raise ApiError("Exam not found.", 404, 40409)
    return exam


def _ensure_exam_manager(user, exam):
    if user.role == "admin" or exam.teacher_id == user.id:
        return
    raise ApiError("You do not have permission to manage this exam.", 403, 40301)


def _course_for_exam(user, data, existing=None):
    course_id = data.get("course_id", existing.course_id if existing else None)
    course_id = parse_int(course_id, "course_id", 1)
    course = CourseRepository.get(course_id)
    if course is None:
        raise ApiError("Course not found.", 404, 40402)
    if user.role != "admin" and course.teacher_id != user.id:
        raise ApiError("You can only create exams for your own courses.", 403, 40301)
    return course


def _parse_exam_payload(data, user, existing=None):
    course = _course_for_exam(user, data, existing) if (existing is None or "course_id" in data) else existing.course
    title = required_text(data, "title", "Exam title", 3, 160) if (existing is None or "title" in data) else existing.title
    description = optional_text(data, "description", "Description", 5000) if (existing is None or "description" in data) else existing.description

    if existing is None:
        start_at = parse_datetime(data.get("start_at"), "start_at")
        end_at = parse_datetime(data.get("end_at"), "end_at")
        duration = parse_int(data.get("duration_minutes", 60), "duration_minutes", 1, 600)
        pass_score = parse_int(data.get("pass_score", 60), "pass_score", 0, 100)
    else:
        start_at = parse_datetime(data.get("start_at"), "start_at") if "start_at" in data else existing.start_at
        end_at = parse_datetime(data.get("end_at"), "end_at") if "end_at" in data else existing.end_at
        duration = parse_int(data.get("duration_minutes", existing.duration_minutes), "duration_minutes", 1, 600)
        pass_score = parse_int(data.get("pass_score", existing.pass_score), "pass_score", 0, 100)
    if end_at <= start_at:
        raise ApiError("Exam end time must be after the start time.", 400)

    shuffle = parse_bool(data.get("shuffle_questions", existing.shuffle_questions if existing else False))
    show_answers = parse_bool(data.get("show_answers", existing.show_answers if existing else True))
    return {
        "course": course, "title": title, "description": description,
        "start_at": start_at, "end_at": end_at, "duration_minutes": duration,
        "pass_score": pass_score, "shuffle_questions": shuffle, "show_answers": show_answers,
    }


def _exam_analytics(exam):
    attempts = list(exam.attempts)
    total_points = exam_total_points(exam)
    graded = [a for a in attempts if a.status == "graded"]
    submitted = [a for a in attempts if a.status in ("submitted", "graded")]
    percentages = [((a.score / total_points) * 100) if total_points else 0 for a in graded]
    passed = len([p for p in percentages if p >= exam.pass_score])
    return {
        "total_attempts": len(attempts),
        "submitted_count": len(submitted),
        "graded_count": len(graded),
        "pending_grading_count": len([a for a in attempts if a.status == "submitted"]),
        "in_progress_count": len([a for a in attempts if a.status == "in_progress"]),
        "average_score": round(sum(a.score for a in graded) / len(graded), 2) if graded else None,
        "average_percentage": round(sum(percentages) / len(percentages), 1) if percentages else None,
        "highest_percentage": round(max(percentages), 1) if percentages else None,
        "lowest_percentage": round(min(percentages), 1) if percentages else None,
        "pass_rate": round((passed / len(graded)) * 100, 1) if graded else None,
        "passed_count": passed,
    }


def _attempt_payload(attempt, exam):
    """Build the question payload shown to a student while an attempt is in progress."""
    items = sorted(exam.exam_questions, key=lambda eq: (eq.order_index, eq.id))
    if exam.shuffle_questions:
        rng = random.Random(attempt.id * 7919 + exam.id)
        items = list(items)
        rng.shuffle(items)
    questions = []
    for index, eq in enumerate(items):
        question = eq.question
        questions.append({
            "id": question.id,
            "exam_question_id": eq.id,
            "order_index": index,
            "type": question.type,
            "difficulty": question.difficulty,
            "stem": question.stem,
            "options": [
                {"key": option.option_key, "text": option.option_text}
                for option in sorted(question.options, key=lambda item: item.option_key)
            ],
            "points": eq.points,
        })
    return {
        "attempt": {
            "id": attempt.id,
            "started_at": to_iso(attempt.started_at),
            "expires_at": to_iso(attempt.expires_at),
            "status": attempt.status,
            "tab_switch_count": attempt.tab_switch_count,
        },
        "server_now": to_iso(utcnow()),
        "exam": {
            "id": exam.id,
            "title": exam.title,
            "description": exam.description,
            "duration_minutes": exam.duration_minutes,
            "pass_score": exam.pass_score,
            "show_answers": bool(exam.show_answers),
            "shuffle_questions": bool(exam.shuffle_questions),
            "results_released": bool(exam.results_released),
            "total_points": exam_total_points(exam),
            "course": {"id": exam.course.id, "title": exam.course.title, "code": exam.course.code},
        },
        "saved_answers": {
            answer.question_id: answer.answer_text
            for answer in attempt.answers
            if answer.answer_text not in (None, "")
        },
        "questions": questions,
    }


class ExamService:
    @staticmethod
    def list_exams(user, args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=12)
        search = (args.get("search") or "").strip()
        status = (args.get("status") or "").strip()
        phases_raw = (args.get("phase") or "").strip()
        if status and status not in EXAM_STATUSES:
            raise ApiError("Invalid exam status filter.", 400)
        course_id = parse_int(args.get("course_id"), "course_id", 1) if args.get("course_id") else None

        phases = None
        if phases_raw:
            phases = [item.strip() for item in phases_raw.split(",") if item.strip()]
            invalid = [item for item in phases if item not in ("upcoming", "active", "ended")]
            if invalid:
                raise ApiError("Invalid exam phase filter.", 400)

        teacher_id = None
        student_course_ids = None
        if user.role == "student":
            student_course_ids = CourseRepository.enrolled_course_ids(user.id)
            if not student_course_ids:
                return {"items": [], "total": 0, "page": page, "per_page": per_page, "pages": 0}
            if status and status not in ("published", "closed"):
                status = "published"
        elif user.role == "teacher":
            teacher_id = user.id
        # admin sees every exam

        rows, total = ExamRepository.paginate(
            search=search, course_id=course_id, status=status, phases=phases,
            teacher_id=teacher_id, student_course_ids=student_course_ids,
            page=page, per_page=per_page,
        )
        now = utcnow()
        items = []
        for exam in rows:
            my_attempt = None
            if user.role == "student":
                my_attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
            item = serialize_exam_summary(exam, my_attempt=my_attempt)
            item["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
            items.append(item)
        return {"items": items, "total": total, "page": page, "per_page": per_page,
                "pages": (total + per_page - 1) // per_page if per_page else 0}

    @staticmethod
    def get_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        now = utcnow()
        if user.role == "student":
            if exam.status == "draft":
                raise ApiError("Exam not found.", 404, 40409)
            if not CourseRepository.get_enrollment(exam.course_id, user.id):
                raise ApiError("Enroll in this course to view this exam.", 403, 40301)
            attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
            data = serialize_exam_summary(exam, my_attempt=attempt)
            data["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
            data["can_manage"] = False
            return data

        _ensure_exam_manager(user, exam)
        data = serialize_exam_detail(exam, include_questions=True, include_answer=True)
        data["phase"] = request_phase(exam.start_at, exam.end_at, exam.status, now)
        data["analytics"] = _exam_analytics(exam)
        data["can_manage"] = True
        data["is_locked"] = len(exam.attempts) > 0
        return data

    @staticmethod
    def create_exam(user, data):
        parsed = _parse_exam_payload(data, user)
        exam = Exam(
            course_id=parsed["course"].id, teacher_id=parsed["course"].teacher_id,
            title=parsed["title"], description=parsed["description"],
            start_at=parsed["start_at"], end_at=parsed["end_at"],
            duration_minutes=parsed["duration_minutes"], pass_score=parsed["pass_score"],
            shuffle_questions=parsed["shuffle_questions"], show_answers=parsed["show_answers"],
            status="draft", results_released=False,
        )
        ExamRepository.add(exam)
        db.session.flush()
        record_audit(user, "exam.created", "exam", exam.id, f"Created exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def update_exam(user, exam_id, data):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError(
                "This exam already has student attempts. Only closing the exam is allowed.",
                409, 40906,
            )
        parsed = _parse_exam_payload(data, user, existing=exam)
        exam.course_id = parsed["course"].id
        exam.teacher_id = parsed["course"].teacher_id
        exam.title = parsed["title"]
        exam.description = parsed["description"]
        exam.start_at = parsed["start_at"]
        exam.end_at = parsed["end_at"]
        exam.duration_minutes = parsed["duration_minutes"]
        exam.pass_score = parsed["pass_score"]
        exam.shuffle_questions = parsed["shuffle_questions"]
        exam.show_answers = parsed["show_answers"]
        record_audit(user, "exam.updated", "exam", exam.id, f"Updated exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def delete_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("This exam has attempts and cannot be deleted. Close it instead.", 409, 40907)
        title = exam.title
        ExamRepository.delete(exam)
        record_audit(user, "exam.deleted", "exam", exam_id, f"Deleted exam '{title}'")
        db.session.commit()

    # ---- Exam questions ---------------------------------------------
    @staticmethod
    def add_question(user, exam_id, data):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("Exam questions are locked once students have started the exam.", 409, 40906)
        question_id = parse_int(data.get("question_id"), "question_id", 1)
        question = QuestionRepository.get(question_id)
        if question is None:
            raise ApiError("Question not found.", 404, 40408)
        if question.course_id != exam.course_id:
            raise ApiError("The question must belong to the same course as the exam.", 400)
        if ExamRepository.get_exam_question(exam.id, question.id):
            raise ApiError("This question is already in the exam.", 409, 40908)
        points = parse_int(data.get("points", 5), "points", 1, 100)
        order_index = parse_int(
            data.get("order_index", ExamRepository.max_order_index(exam.id) + 1),
            "order_index", 0, 999,
        )
        ExamRepository.add_exam_question(
            ExamQuestion(exam_id=exam.id, question_id=question.id, points=points, order_index=order_index)
        )
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def update_exam_question(user, exam_id, exam_question_id, data):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("Exam questions are locked once students have started the exam.", 409, 40906)
        eq = ExamRepository.get_exam_question_by_id(exam_question_id)
        if eq is None or eq.exam_id != exam.id:
            raise ApiError("Exam question not found.", 404, 40410)
        if "points" in data:
            eq.points = parse_int(data["points"], "points", 1, 100)
        if "order_index" in data:
            eq.order_index = parse_int(data["order_index"], "order_index", 0, 999)
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def remove_question(user, exam_id, question_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if exam.attempts:
            raise ApiError("Exam questions are locked once students have started the exam.", 409, 40906)
        eq = ExamRepository.get_exam_question(exam.id, question_id)
        if eq is None:
            raise ApiError("Exam question not found.", 404, 40410)
        ExamRepository.delete_exam_question(eq)
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def publish_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if not exam.exam_questions:
            raise ApiError("Add at least one question before publishing the exam.", 400)
        if exam.end_at <= utcnow():
            raise ApiError("The exam end time is in the past. Update the schedule first.", 400)
        exam.status = "published"
        record_audit(user, "exam.published", "exam", exam.id, f"Published exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def close_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        exam.status = "closed"
        record_audit(user, "exam.closed", "exam", exam.id, f"Closed exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    # ---- Student delivery -------------------------------------------
    @staticmethod
    def start_exam(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can take exams.", 403, 40301)
        if not CourseRepository.get_enrollment(exam.course_id, user.id):
            raise ApiError("Enroll in this course before taking the exam.", 403, 40301)

        existing = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if existing is not None:
            if existing.status == "in_progress":
                return _attempt_payload(existing, exam)
            raise ApiError("You have already submitted this exam.", 409, 40909)

        now = utcnow()
        if exam.status == "closed":
            raise ApiError("This exam has ended.", 409, 40910)
        if exam.status != "published":
            raise ApiError("This exam is not currently available.", 409, 40910)
        if now < exam.start_at:
            raise ApiError("This exam has not started yet.", 409, 40910)
        if now > exam.end_at:
            raise ApiError("This exam has ended.", 409, 40910)
        if not exam.exam_questions:
            raise ApiError("This exam has no questions yet.", 409, 40910)

        from datetime import timedelta

        expires_at = min(now + timedelta(minutes=exam.duration_minutes), exam.end_at)
        attempt = ExamAttempt(
            exam_id=exam.id, student_id=user.id, started_at=now, expires_at=expires_at,
            status="in_progress", objective_score=0, subjective_score=0, score=0,
        )
        ExamRepository.add_attempt(attempt)
        db.session.commit()
        return _attempt_payload(attempt, exam)

    @staticmethod
    def _parse_answer_map(raw_answers):
        if not isinstance(raw_answers, list):
            raise ApiError("answers must be a list of {question_id, answer} objects.", 400)
        answer_map = {}
        for item in raw_answers:
            if not isinstance(item, dict):
                raise ApiError("Each answer must be an object with question_id and answer.", 400)
            qid = parse_int(item.get("question_id"), "question_id", 1)
            answer_map[qid] = item.get("answer")
        return answer_map

    @staticmethod
    def _finalize_attempt(attempt, exam, answer_map, tab_switch_count=None):
        """Grade the supplied answers and finalize an in-progress attempt."""
        for eq in exam.exam_questions:
            question = eq.question
            normalized, is_correct, _ = grade_objective(question, answer_map.get(question.id))
            if is_objective(question.type):
                points_awarded = float(eq.points) if is_correct else 0.0
                graded = True
            else:
                points_awarded = 0.0
                graded = False
            existing = next((row for row in attempt.answers if row.question_id == question.id), None)
            if existing is None:
                attempt.answers.append(AttemptAnswer(
                    question_id=question.id, answer_text=normalized, is_correct=is_correct,
                    points_awarded=points_awarded, graded=graded, teacher_feedback="",
                ))
            else:
                existing.answer_text = normalized
                existing.is_correct = is_correct
                existing.points_awarded = points_awarded
                existing.graded = graded
                existing.teacher_feedback = ""

        has_short_answer = any(not is_objective(eq.question.type) for eq in exam.exam_questions)
        objective_score = 0.0
        for eq in exam.exam_questions:
            if is_objective(eq.question.type):
                row = next((a for a in attempt.answers if a.question_id == eq.question.id), None)
                if row and row.is_correct:
                    objective_score += float(eq.points)
        now = utcnow()
        attempt.objective_score = objective_score
        attempt.subjective_score = 0.0
        attempt.score = objective_score
        if tab_switch_count is not None:
            attempt.tab_switch_count = tab_switch_count
        attempt.submitted_at = now
        if has_short_answer:
            attempt.status = "submitted"
        else:
            attempt.status = "graded"
            attempt.graded_at = now
        return attempt

    @staticmethod
    def autosave_exam(user, exam_id, data):
        """Persist in-progress answers server-side so teachers can monitor and force-submit."""
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can autosave exam answers.", 403, 40301)
        attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if attempt is None:
            raise ApiError("You have not started this exam.", 400)
        if attempt.status != "in_progress":
            raise ApiError("This exam has already been submitted.", 409, 40909)
        answer_map = ExamService._parse_answer_map(data.get("answers", []))
        if "tab_switch_count" in data and data.get("tab_switch_count") is not None:
            attempt.tab_switch_count = parse_int(data.get("tab_switch_count"), "tab_switch_count", 0, 1000)

        allowed_questions = {eq.question.id: eq.question for eq in exam.exam_questions}
        saved = 0
        for question_id, raw_answer in answer_map.items():
            question = allowed_questions.get(question_id)
            if question is None:
                continue
            normalized, _, _ = grade_objective(question, raw_answer)
            if normalized in (None, ""):
                normalized = None
            else:
                saved += 1
            row = next((a for a in attempt.answers if a.question_id == question_id), None)
            if row is None:
                attempt.answers.append(AttemptAnswer(
                    question_id=question_id, answer_text=normalized, is_correct=None,
                    points_awarded=0.0, graded=False, teacher_feedback="",
                ))
            else:
                row.answer_text = normalized
                row.is_correct = None
                row.points_awarded = 0.0
                row.graded = False
                row.teacher_feedback = ""
        db.session.commit()
        return {"saved_count": saved, "saved_at": to_iso(utcnow()), "tab_switch_count": attempt.tab_switch_count}

    @staticmethod
    def get_attempt_state(user, exam_id):
        """Lightweight state poll for the exam-taking page (deadline extensions / force submit)."""
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can check their attempt state.", 403, 40301)
        attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if attempt is None:
            raise ApiError("No attempt found for this exam.", 404, 40411)
        return {
            "attempt": {
                "id": attempt.id,
                "status": attempt.status,
                "expires_at": to_iso(attempt.expires_at),
                "submitted_at": to_iso(attempt.submitted_at),
                "tab_switch_count": attempt.tab_switch_count,
            },
            "server_now": to_iso(utcnow()),
            "saved_count": sum(1 for row in attempt.answers if row.answer_text not in (None, "")),
        }

    @staticmethod
    def submit_exam(user, exam_id, data):
        exam = _get_exam_or_404(exam_id)
        if user.role != "student":
            raise ApiError("Only students can submit exams.", 403, 40301)
        attempt = ExamRepository.get_attempt_for_student(exam.id, user.id)
        if attempt is None:
            raise ApiError("You have not started this exam.", 400)
        if attempt.status != "in_progress":
            raise ApiError("This exam has already been submitted.", 409, 40909)

        answer_map = ExamService._parse_answer_map(data.get("answers", []))
        tab_switch_count = parse_int(data.get("tab_switch_count", attempt.tab_switch_count or 0),
                                     "tab_switch_count", 0, 1000)
        ExamService._finalize_attempt(attempt, exam, answer_map, tab_switch_count)
        db.session.commit()
        return serialize_attempt_detail(
            attempt, reveal_answers=bool(exam.show_answers), hide_unreleased=True
        )

    # ---- Results and grading ----------------------------------------
    @staticmethod
    def list_my_attempts(user):
        attempts = ExamRepository.list_attempts_for_student(user.id)
        return [serialize_attempt_summary(attempt, hide_unreleased=True) for attempt in attempts]

    @staticmethod
    def get_attempt(user, attempt_id):
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        is_staff = user.role == "admin" or exam.teacher_id == user.id
        if not is_staff and attempt.student_id != user.id:
            raise ApiError("You do not have permission to view this attempt.", 403, 40301)
        reveal = is_staff or (bool(exam.show_answers) and attempt.status != "in_progress")
        return serialize_attempt_detail(
            attempt, reveal_answers=reveal, hide_unreleased=not is_staff
        )

    @staticmethod
    def extend_attempt(user, attempt_id, data):
        """Teacher control: grant extra minutes to an in-progress attempt."""
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        _ensure_exam_manager(user, exam)
        if attempt.status != "in_progress":
            raise ApiError("Only an in-progress attempt can be extended.", 409, 40911)
        minutes = parse_int(data.get("minutes", 5), "minutes", 1, 120)
        from datetime import timedelta

        now = utcnow()
        base = max(attempt.expires_at, now)
        attempt.expires_at = base + timedelta(minutes=minutes)
        record_audit(
            user, "attempt.extended", "attempt", attempt.id,
            f"Extended {attempt.student.full_name}'s attempt for '{exam.title}' by {minutes} min",
        )
        db.session.commit()
        return {
            "attempt": serialize_attempt_summary(attempt),
            "added_minutes": minutes,
            "expires_at": to_iso(attempt.expires_at),
        }

    @staticmethod
    def force_submit_attempt(user, attempt_id):
        """Teacher control: finalize an in-progress attempt from its autosaved answers."""
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        _ensure_exam_manager(user, exam)
        if attempt.status != "in_progress":
            raise ApiError("Only an in-progress attempt can be force-submitted.", 409, 40911)
        answer_map = {
            row.question_id: row.answer_text
            for row in attempt.answers
            if row.answer_text not in (None, "")
        }
        ExamService._finalize_attempt(attempt, exam, answer_map)
        record_audit(
            user, "attempt.force_submitted", "attempt", attempt.id,
            f"Force-submitted {attempt.student.full_name}'s attempt for '{exam.title}'",
        )
        db.session.commit()
        return serialize_attempt_detail(attempt, reveal_answers=True)

    @staticmethod
    def release_results(user, exam_id, data):
        """Teacher control: release or withhold exam results for students."""
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        if "released" not in data or not isinstance(data.get("released"), bool):
            raise ApiError("released must be true or false.", 400)
        exam.results_released = data["released"]
        action = "exam.results_released" if exam.results_released else "exam.results_withheld"
        state = "released" if exam.results_released else "withheld"
        record_audit(user, action, "exam", exam.id, f"Results {state} for exam '{exam.title}'")
        db.session.commit()
        return ExamService.get_exam(user, exam.id)

    @staticmethod
    def list_exam_attempts(user, exam_id):
        exam = _get_exam_or_404(exam_id)
        _ensure_exam_manager(user, exam)
        in_progress = sorted(
            [a for a in exam.attempts if a.status == "in_progress"],
            key=lambda a: (a.started_at or a.expires_at, a.id),
            reverse=True,
        )
        completed = sorted(
            [a for a in exam.attempts if a.status != "in_progress"],
            key=lambda a: (a.submitted_at is not None, a.submitted_at or a.started_at or a.expires_at, a.id),
            reverse=True,
        )
        attempts = in_progress + completed
        return {
            "exam": serialize_exam_summary(exam),
            "analytics": _exam_analytics(exam),
            "attempts": [serialize_attempt_summary(attempt) for attempt in attempts],
            "is_locked": len(attempts) > 0,
        }

    @staticmethod
    def grade_attempt(user, attempt_id, data):
        attempt = ExamRepository.get_attempt(attempt_id)
        if attempt is None:
            raise ApiError("Attempt not found.", 404, 40411)
        exam = attempt.exam
        _ensure_exam_manager(user, exam)
        if attempt.status == "in_progress":
            raise ApiError("This attempt has not been submitted yet.", 409, 40911)
        raw_grades = data.get("grades")
        if not isinstance(raw_grades, list) or not raw_grades:
            raise ApiError("grades must be a non-empty list.", 400)

        eq_by_question = {eq.question_id: eq for eq in exam.exam_questions}
        answers_by_id = {answer.id: answer for answer in attempt.answers}
        expected_ids = {
            answer.id for answer in attempt.answers
            if not is_objective(answer.question.type)
        }
        if not expected_ids:
            raise ApiError("This attempt has no short-answer questions to grade.", 400)

        validated = []
        provided_ids = set()
        for item in raw_grades:
            if not isinstance(item, dict):
                raise ApiError("Each grade must be an object with answer_id and points_awarded.", 400)
            answer_id = parse_int(item.get("answer_id"), "answer_id", 1)
            answer = answers_by_id.get(answer_id)
            if answer is None:
                raise ApiError("Answer not found in this attempt.", 404, 40412)
            if is_objective(answer.question.type):
                raise ApiError("Only short-answer responses can be graded manually.", 400)
            max_points = eq_by_question[answer.question_id].points
            raw_points = item.get("points_awarded")
            if isinstance(raw_points, bool) or raw_points is None:
                raise ApiError("points_awarded must be a number.", 400)
            try:
                points = float(raw_points)
            except (TypeError, ValueError):
                raise ApiError("points_awarded must be a number.", 400)
            if points < 0 or points > max_points:
                raise ApiError(f"points_awarded for answer {answer_id} must be between 0 and {max_points}.", 400)
            feedback = str(item.get("teacher_feedback", item.get("feedback", "")) or "").strip()
            if len(feedback) > 2000:
                raise ApiError("Teacher feedback must not exceed 2000 characters.", 400)
            provided_ids.add(answer_id)
            validated.append((answer, points, max_points, feedback))

        missing = expected_ids - provided_ids
        if missing:
            raise ApiError("Please grade every short-answer response before finalizing.", 400)

        for answer, points, max_points, feedback in validated:
            answer.points_awarded = points
            answer.is_correct = points >= max_points
            answer.graded = True
            answer.teacher_feedback = feedback

        subjective_score = 0.0
        for answer in attempt.answers:
            if not is_objective(answer.question.type):
                subjective_score += float(answer.points_awarded)
        objective_score = 0.0
        for answer in attempt.answers:
            if is_objective(answer.question.type) and answer.is_correct:
                objective_score += float(eq_by_question[answer.question_id].points)
        attempt.objective_score = objective_score
        attempt.subjective_score = subjective_score
        attempt.score = objective_score + subjective_score
        attempt.status = "graded"
        attempt.graded_by = user.id
        attempt.graded_at = utcnow()
        record_audit(
            user, "attempt.graded", "attempt", attempt.id,
            f"Graded attempt for exam '{exam.title}': {attempt.score}/{exam_total_points(exam)}",
        )
        db.session.commit()
        return serialize_attempt_detail(attempt, reveal_answers=True)
```

<h3 class="file-title">B.6 backend/starclass/services/live_service.py</h3>
<p class="file-meta">File: <code>backend/starclass/services/live_service.py</code> · 307 lines · complete listing</p>

```python
"""Live session scheduling, hosting and real-time chat business logic."""
import secrets
from datetime import timedelta

from ..errors import ApiError
from ..extensions import db
from ..models import LiveMessage, LiveParticipantState, LiveSession
from ..repositories import CourseRepository, LiveRepository
from ..serializers import serialize_live_message, serialize_live_session
from ..utils import (
    LIVE_MESSAGE_TYPES,
    LIVE_STATUSES,
    choice,
    optional_text,
    parse_bool,
    parse_datetime,
    parse_int,
    required_text,
    to_iso,
    utcnow,
)
from .common import record_audit

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _get_session_or_404(session_id):
    session = LiveRepository.get(session_id)
    if session is None:
        raise ApiError("Live session not found.", 404, 40413)
    return session


def ensure_live_access(user, session):
    """Only the host teacher, an administrator, or an enrolled student may access a session."""
    if user.role == "admin" or session.teacher_id == user.id:
        return True
    if user.role == "student" and CourseRepository.get_enrollment(session.course_id, user.id):
        return True
    raise ApiError("You do not have permission to access this live session.", 403, 40301)


def _ensure_host(user, session):
    if user.role == "admin" or session.teacher_id == user.id:
        return
    raise ApiError("Only the host teacher can manage this live session.", 403, 40301)


def _generate_meeting_code():
    for _ in range(50):
        code = "SC-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        if LiveRepository.get_by_meeting_code(code) is None:
            return code
    raise ApiError("Unable to generate a unique meeting code. Please try again.", 500)


def _course_for_session(user, data, existing=None):
    course_id = data.get("course_id", existing.course_id if existing else None)
    course_id = parse_int(course_id, "course_id", 1)
    course = CourseRepository.get(course_id)
    if course is None:
        raise ApiError("Course not found.", 404, 40402)
    if user.role != "admin" and course.teacher_id != user.id:
        raise ApiError("You can only schedule live sessions for your own courses.", 403, 40301)
    return course


def _parse_payload(data, user, existing=None):
    course = _course_for_session(user, data, existing) if (existing is None or "course_id" in data) else existing.course
    title = required_text(data, "title", "Session title", 3, 160) if (existing is None or "title" in data) else existing.title
    description = optional_text(data, "description", "Description", 3000) if (existing is None or "description" in data) else existing.description
    if existing is None:
        start_at = parse_datetime(data.get("start_at"), "start_at")
        end_at = parse_datetime(data.get("end_at"), "end_at")
    else:
        start_at = parse_datetime(data.get("start_at"), "start_at") if "start_at" in data else existing.start_at
        end_at = parse_datetime(data.get("end_at"), "end_at") if "end_at" in data else existing.end_at
    if end_at <= start_at:
        raise ApiError("Session end time must be after the start time.", 400)
    return {"course": course, "title": title, "description": description, "start_at": start_at, "end_at": end_at}


class LiveService:
    @staticmethod
    def list_sessions(user, args):
        from ..responses import get_pagination

        page, per_page = get_pagination(default_per_page=12)
        search = (args.get("search") or "").strip()
        status = (args.get("status") or "").strip()
        if status and status not in LIVE_STATUSES:
            raise ApiError("Invalid live session status filter.", 400)
        course_id = parse_int(args.get("course_id"), "course_id", 1) if args.get("course_id") else None

        teacher_id = user.id if user.role == "teacher" else None
        student_id = user.id if user.role == "student" else None
        rows, total = LiveRepository.paginate(
            search=search, course_id=course_id, status=status,
            teacher_id=teacher_id, student_id=student_id, page=page, per_page=per_page,
        )
        items = []
        for session in rows:
            item = serialize_live_session(session)
            item["can_manage"] = user.role == "admin" or session.teacher_id == user.id
            items.append(item)
        return {"items": items, "total": total, "page": page, "per_page": per_page,
                "pages": (total + per_page - 1) // per_page if per_page else 0}

    @staticmethod
    def get_session(user, session_id):
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        data = serialize_live_session(session)
        data["can_manage"] = user.role == "admin" or session.teacher_id == user.id
        return data

    @staticmethod
    def create_session(user, data):
        parsed = _parse_payload(data, user)
        session = LiveSession(
            course_id=parsed["course"].id, teacher_id=parsed["course"].teacher_id,
            title=parsed["title"], description=parsed["description"],
            start_at=parsed["start_at"], end_at=parsed["end_at"],
            meeting_code=_generate_meeting_code(), status="scheduled",
        )
        LiveRepository.add(session)
        db.session.flush()
        record_audit(user, "live.created", "live_session", session.id, f"Scheduled live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def update_session(user, session_id, data):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        parsed = _parse_payload(data, user, existing=session)
        session.course_id = parsed["course"].id
        session.teacher_id = parsed["course"].teacher_id
        session.title = parsed["title"]
        session.description = parsed["description"]
        session.start_at = parsed["start_at"]
        session.end_at = parsed["end_at"]
        record_audit(user, "live.updated", "live_session", session.id, f"Updated live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def delete_session(user, session_id):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status == "live":
            raise ApiError("End the live session before deleting it.", 409, 40912)
        title = session.title
        LiveRepository.delete(session)
        record_audit(user, "live.deleted", "live_session", session_id, f"Deleted live session '{title}'")
        db.session.commit()

    @staticmethod
    def start_session(user, session_id):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status == "ended":
            raise ApiError("An ended live session cannot be restarted. Schedule a new session instead.", 409, 40913)
        if session.status == "live":
            data = LiveService.get_session(user, session.id)
            return data
        now = utcnow()
        if session.start_at > now:
            session.start_at = now
        if session.end_at <= now:
            session.end_at = now + timedelta(minutes=60)
        session.status = "live"
        LiveRepository.add_message(LiveMessage(
            session_id=session.id, user_id=session.teacher_id,
            content="The live session has started. Welcome everyone!", message_type="chat",
        ))
        record_audit(user, "live.started", "live_session", session.id, f"Started live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def end_session(user, session_id):
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status == "ended":
            return LiveService.get_session(user, session.id)
        if session.status == "scheduled":
            raise ApiError("This session has not started yet.", 409, 40914)
        now = utcnow()
        session.status = "ended"
        if session.end_at > now:
            session.end_at = now
        LiveRepository.add_message(LiveMessage(
            session_id=session.id, user_id=session.teacher_id,
            content="The live session has ended. Thank you for joining!", message_type="chat",
        ))
        record_audit(user, "live.ended", "live_session", session.id, f"Ended live session '{session.title}'")
        db.session.commit()
        return LiveService.get_session(user, session.id)

    @staticmethod
    def list_messages(user, session_id, after_id=0):
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        after = parse_int(after_id or 0, "after_id", 0)
        messages = LiveRepository.messages_after(session.id, after)
        return [serialize_live_message(message) for message in messages]

    @staticmethod
    def post_message(user, session_id, data):
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        if session.status != "live":
            raise ApiError("Chat is only available while the live session is in progress.", 409, 40915)
        content = required_text(data, "content", "Message", 1, 500)
        message_type = choice(data.get("message_type", "chat"), LIVE_MESSAGE_TYPES, "message_type", "Message type")
        is_host = user.role == "admin" or session.teacher_id == user.id
        if message_type == "answer" and not is_host:
            raise ApiError("Only the host teacher can post answers.", 403, 40301)
        message = LiveMessage(
            session_id=session.id, user_id=user.id, content=content, message_type=message_type,
        )
        LiveRepository.add_message(message)
        db.session.commit()
        return serialize_live_message(message)

    # ---- Microphone / camera / hand-raise state ----------------------
    @staticmethod
    def _state_dict(state):
        return {
            "session_id": state.session_id,
            "user_id": state.user_id,
            "is_muted": bool(state.is_muted),
            "is_video_on": bool(state.is_video_on),
            "hand_raised": bool(state.hand_raised),
            "updated_at": to_iso(state.updated_at),
        }

    @staticmethod
    def _get_or_create_state(session_id, user_id):
        state = LiveRepository.get_participant_state(session_id, user_id)
        if state is None:
            state = LiveParticipantState(session_id=session_id, user_id=user_id)
            LiveRepository.add_participant_state(state)
        return state

    @staticmethod
    def _parse_state_patch(data):
        patch = {}
        for field in ("is_muted", "is_video_on", "hand_raised"):
            if field in data:
                if not isinstance(data[field], bool):
                    raise ApiError(f"{field} must be true or false.", 400)
                patch[field] = data[field]
        if not patch:
            raise ApiError("Provide at least one of is_muted, is_video_on or hand_raised.", 400)
        return patch

    @staticmethod
    def update_my_state(user, session_id, data):
        """A participant toggles their own microphone, camera or hand-raise state."""
        session = _get_session_or_404(session_id)
        ensure_live_access(user, session)
        if not (user.role == "student" or session.teacher_id == user.id):
            raise ApiError("Only session participants can update their own audio/video state.", 403, 40301)
        if session.status != "live":
            raise ApiError("Audio and video controls are only available while the session is live.", 409, 40915)
        patch = LiveService._parse_state_patch(data)
        state = LiveService._get_or_create_state(session.id, user.id)
        for field, value in patch.items():
            setattr(state, field, value)
        db.session.commit()
        return LiveService._state_dict(state)

    @staticmethod
    def update_participant_state(user, session_id, target_user_id, data):
        """The host (or an admin) can mute or disable the camera of a participant."""
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status != "live":
            raise ApiError("Audio and video controls are only available while the session is live.", 409, 40915)
        is_participant = target_user_id == session.teacher_id or CourseRepository.get_enrollment(session.course_id, target_user_id)
        if not is_participant:
            raise ApiError("Participant not found in this live session.", 404, 40415)
        patch = LiveService._parse_state_patch(data)
        state = LiveService._get_or_create_state(session.id, target_user_id)
        for field, value in patch.items():
            setattr(state, field, value)
        action = "muted" if patch.get("is_muted") is True else ("camera disabled" if patch.get("is_video_on") is False else "state updated")
        record_audit(user, "live.participant_updated", "live_session", session.id, f"Host {action} for participant {target_user_id}")
        db.session.commit()
        return LiveService._state_dict(state)

    @staticmethod
    def mute_all_participants(user, session_id):
        """Host control: mute every enrolled student in the live session."""
        session = _get_session_or_404(session_id)
        _ensure_host(user, session)
        if session.status != "live":
            raise ApiError("Audio and video controls are only available while the session is live.", 409, 40915)
        students = [enrollment.student_id for enrollment in session.course.enrollments]
        for student_id in students:
            state = LiveService._get_or_create_state(session.id, student_id)
            state.is_muted = True
        record_audit(user, "live.muted_all", "live_session", session.id, f"Muted all {len(students)} students")
        db.session.commit()
        return {"muted_count": len(students)}
```

<h3 class="file-title">B.7 backend/starclass/services/search_service.py</h3>
<p class="file-meta">File: <code>backend/starclass/services/search_service.py</code> · 102 lines · complete listing</p>

```python
"""Global role-aware search across courses, exams, live sessions, questions and users."""
from ..repositories import (
    CourseRepository,
    ExamRepository,
    LiveRepository,
    QuestionRepository,
    UserRepository,
)
from ..utils import QUESTION_TYPE_LABELS


def _item(item_id, title, subtitle, link, kind):
    return {"id": item_id, "title": title, "subtitle": subtitle, "link": link, "kind": kind}


class SearchService:
    @staticmethod
    def search(user, query):
        q = (query or "").strip()
        if len(q) < 2:
            return {"query": q, "groups": [], "total": 0}
        groups = []

        # Courses
        if user.role == "student":
            rows, total = CourseRepository.paginate(search=q, status="published", per_page=5)
        elif user.role == "teacher":
            rows, total = CourseRepository.paginate(search=q, teacher_id=user.id, per_page=5)
        else:
            rows, total = CourseRepository.paginate(search=q, per_page=5)
        if rows:
            groups.append({
                "type": "courses", "label": "Courses", "count": total,
                "items": [
                    _item(c.id, c.title, f"{c.code} · {c.category} · {c.teacher.full_name if c.teacher else ''}",
                          f"/app/courses/{c.id}", "course")
                    for c in rows
                ],
            })

        # Exams
        if user.role == "student":
            course_ids = CourseRepository.enrolled_course_ids(user.id)
            rows, total = ExamRepository.paginate(search=q, student_course_ids=course_ids, per_page=5) if course_ids else ([], 0)
        elif user.role == "teacher":
            rows, total = ExamRepository.paginate(search=q, teacher_id=user.id, per_page=5)
        else:
            rows, total = ExamRepository.paginate(search=q, per_page=5)
        if rows:
            groups.append({
                "type": "exams", "label": "Exams", "count": total,
                "items": [
                    _item(e.id, e.title, f"{e.course.code if e.course else ''} · {e.status} · {e.duration_minutes} min",
                          f"/app/manage/exams/{e.id}" if user.role in ("teacher", "admin") else "/app/exams", "exam")
                    for e in rows
                ],
            })

        # Live sessions
        if user.role == "student":
            rows, total = LiveRepository.paginate(search=q, student_id=user.id, per_page=5)
        elif user.role == "teacher":
            rows, total = LiveRepository.paginate(search=q, teacher_id=user.id, per_page=5)
        else:
            rows, total = LiveRepository.paginate(search=q, per_page=5)
        if rows:
            groups.append({
                "type": "live_sessions", "label": "Live sessions", "count": total,
                "items": [
                    _item(s.id, s.title, f"{s.course.code if s.course else ''} · {s.status} · {s.teacher.full_name if s.teacher else ''}",
                          f"/app/live/{s.id}/room", "live")
                    for s in rows
                ],
            })

        # Question bank (staff only)
        if user.role in ("teacher", "admin"):
            rows, total = QuestionRepository.paginate(search=q, teacher_id=user.id if user.role == "teacher" else None, per_page=5)
            if rows:
                groups.append({
                    "type": "questions", "label": "Question bank", "count": total,
                    "items": [
                        _item(item.id, (item.stem[:96] + "…") if len(item.stem) > 96 else item.stem,
                              f"{item.course.code if item.course else ''} · {QUESTION_TYPE_LABELS.get(item.type, item.type)} · {item.difficulty}",
                              "/app/questions", "question")
                        for item in rows
                    ],
                })

        # Users (admin only)
        if user.role == "admin":
            rows, total = UserRepository.paginate(search=q, page=1, per_page=5)
            if rows:
                groups.append({
                    "type": "users", "label": "Users", "count": total,
                    "items": [
                        _item(u.id, u.full_name, f"{u.email} · {u.role} · {u.status}", "/app/admin/users", "user")
                        for u in rows
                    ],
                })

        return {"query": q, "groups": groups, "total": sum(group["count"] for group in groups)}
```

<h3 class="file-title">B.8 backend/starclass/controllers/exams_controller.py</h3>
<p class="file-meta">File: <code>backend/starclass/controllers/exams_controller.py</code> · 146 lines · complete listing</p>

```python
"""Exam management, delivery, submission and grading endpoints."""
from flask import Blueprint, g, request

from ..responses import json_body, success
from ..security import login_required
from ..services import ExamService

exams_bp = Blueprint("exams", __name__, url_prefix="/api")


@exams_bp.get("/exams")
@login_required()
def list_exams():
    return success(ExamService.list_exams(g.current_user, request.args))


@exams_bp.post("/exams")
@login_required("teacher", "admin")
def create_exam():
    return success(ExamService.create_exam(g.current_user, json_body()), "Exam created successfully.", 201)


@exams_bp.get("/exams/<int:exam_id>")
@login_required()
def get_exam(exam_id):
    return success(ExamService.get_exam(g.current_user, exam_id))


@exams_bp.put("/exams/<int:exam_id>")
@login_required("teacher", "admin")
def update_exam(exam_id):
    return success(ExamService.update_exam(g.current_user, exam_id, json_body()), "Exam updated successfully.")


@exams_bp.delete("/exams/<int:exam_id>")
@login_required("teacher", "admin")
def delete_exam(exam_id):
    ExamService.delete_exam(g.current_user, exam_id)
    return success(None, "Exam deleted successfully.")


@exams_bp.post("/exams/<int:exam_id>/questions")
@login_required("teacher", "admin")
def add_exam_question(exam_id):
    return success(ExamService.add_question(g.current_user, exam_id, json_body()),
                   "Question added to exam.", 201)


@exams_bp.put("/exams/<int:exam_id>/questions/<int:exam_question_id>")
@login_required("teacher", "admin")
def update_exam_question(exam_id, exam_question_id):
    return success(
        ExamService.update_exam_question(g.current_user, exam_id, exam_question_id, json_body()),
        "Exam question updated successfully.",
    )


@exams_bp.delete("/exams/<int:exam_id>/questions/<int:question_id>")
@login_required("teacher", "admin")
def remove_exam_question(exam_id, question_id):
    return success(ExamService.remove_question(g.current_user, exam_id, question_id),
                   "Question removed from exam.")


@exams_bp.post("/exams/<int:exam_id>/publish")
@login_required("teacher", "admin")
def publish_exam(exam_id):
    return success(ExamService.publish_exam(g.current_user, exam_id), "Exam published successfully.")


@exams_bp.post("/exams/<int:exam_id>/close")
@login_required("teacher", "admin")
def close_exam(exam_id):
    return success(ExamService.close_exam(g.current_user, exam_id), "Exam closed successfully.")


@exams_bp.post("/exams/<int:exam_id>/start")
@login_required("student")
def start_exam(exam_id):
    return success(ExamService.start_exam(g.current_user, exam_id), "Exam started. Good luck!")


@exams_bp.put("/exams/<int:exam_id>/autosave")
@login_required("student")
def autosave_exam(exam_id):
    return success(ExamService.autosave_exam(g.current_user, exam_id, json_body()),
                   "Draft answers saved.")


@exams_bp.get("/exams/<int:exam_id>/attempt-state")
@login_required("student")
def attempt_state(exam_id):
    return success(ExamService.get_attempt_state(g.current_user, exam_id))


@exams_bp.post("/exams/<int:exam_id>/release-results")
@login_required("teacher", "admin")
def release_results(exam_id):
    data = ExamService.release_results(g.current_user, exam_id, json_body())
    message = "Results released to students." if data["results_released"] else "Results withheld from students."
    return success(data, message)


@exams_bp.post("/exams/<int:exam_id>/submit")
@login_required("student")
def submit_exam(exam_id):
    return success(ExamService.submit_exam(g.current_user, exam_id, json_body()), "Exam submitted successfully.")


@exams_bp.get("/exams/<int:exam_id>/attempts")
@login_required("teacher", "admin")
def list_exam_attempts(exam_id):
    return success(ExamService.list_exam_attempts(g.current_user, exam_id))


@exams_bp.get("/attempts/my")
@login_required("student")
def list_my_attempts():
    return success(ExamService.list_my_attempts(g.current_user))


@exams_bp.get("/attempts/<int:attempt_id>")
@login_required()
def get_attempt(attempt_id):
    return success(ExamService.get_attempt(g.current_user, attempt_id))


@exams_bp.put("/attempts/<int:attempt_id>/grade")
@login_required("teacher", "admin")
def grade_attempt(attempt_id):
    return success(ExamService.grade_attempt(g.current_user, attempt_id, json_body()),
                   "Attempt graded successfully.")


@exams_bp.post("/attempts/<int:attempt_id>/extend")
@login_required("teacher", "admin")
def extend_attempt(attempt_id):
    data = ExamService.extend_attempt(g.current_user, attempt_id, json_body())
    return success(data, f"Added {data['added_minutes']} minutes to the attempt.")


@exams_bp.post("/attempts/<int:attempt_id>/force-submit")
@login_required("teacher", "admin")
def force_submit_attempt(attempt_id):
    return success(ExamService.force_submit_attempt(g.current_user, attempt_id),
                   "Attempt force-submitted using saved answers.")
```

<h3 class="file-title">B.9 frontend/src/api/client.js</h3>
<p class="file-meta">File: <code>frontend/src/api/client.js</code> · 67 lines · complete listing</p>

```javascript
import axios from 'axios'

export const TOKEN_KEY = 'starclass_token'
export const USER_KEY = 'starclass_user'

// Centralised API base URL. All requests go through this Axios instance so the
// JWT interceptor and unified error handling apply everywhere.
// When VITE_API_BASE_URL is not set, derive the API host from the current page so
// the same build works on a laptop (127.0.0.1) and on phones/tablets over Wi-Fi/LAN.
function resolveApiBaseUrl() {
  const configured = (import.meta.env.VITE_API_BASE_URL || '').trim()
  if (configured) return configured.replace(/\/$/, '')
  if (typeof window !== 'undefined' && window.location?.hostname) {
    return `${window.location.protocol}//${window.location.hostname}:5050/api`
  }
  return 'http://127.0.0.1:5050/api'
}

export const API_BASE_URL = resolveApiBaseUrl()

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 25000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

function isAuthEndpoint(url = '') {
  return ['/auth/login', '/auth/register', '/auth/me'].some((path) => url.includes(path))
}

api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status
    const payload = error.response?.data
    let message = payload?.message
    if (!message) {
      if (error.code === 'ECONNABORTED') message = 'The request timed out. Please try again.'
      else if (!error.response) message = 'Unable to reach the server. Make sure the backend is running on port 5050.'
      else message = 'Something went wrong. Please try again.'
    }
    if (status === 401 && !isAuthEndpoint(error.config?.url)) {
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
      if (!window.location.pathname.startsWith('/login')) {
        const next = encodeURIComponent(window.location.pathname + window.location.search)
        window.location.href = `/login?expired=1&next=${next}`
      }
    }
    return Promise.reject({
      message,
      status,
      code: payload?.code,
      data: payload?.data,
    })
  },
)

export default api
```

<h3 class="file-title">B.10 frontend/src/context/AuthContext.jsx</h3>
<p class="file-meta">File: <code>frontend/src/context/AuthContext.jsx</code> · 122 lines · complete listing</p>

```jsx
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import api, { TOKEN_KEY, USER_KEY } from '../api/client'

const AuthContext = createContext(null)

function readStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser)
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY))
  const [initializing, setInitializing] = useState(() => Boolean(localStorage.getItem(TOKEN_KEY)))

  const clearAuth = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
    setToken(null)
    setUser(null)
  }, [])

  const persistAuth = useCallback((newToken, newUser) => {
    localStorage.setItem(TOKEN_KEY, newToken)
    localStorage.setItem(USER_KEY, JSON.stringify(newUser))
    setToken(newToken)
    setUser(newUser)
  }, [])

  // Restore the session on first load by validating the stored token with /auth/me.
  useEffect(() => {
    let active = true
    const storedToken = localStorage.getItem(TOKEN_KEY)
    if (!storedToken) {
      setInitializing(false)
      return undefined
    }
    api
      .get('/auth/me')
      .then((res) => {
        if (!active) return
        setUser(res.data)
        localStorage.setItem(USER_KEY, JSON.stringify(res.data))
      })
      .catch(() => {
        if (active) clearAuth()
      })
      .finally(() => {
        if (active) setInitializing(false)
      })
    return () => {
      active = false
    }
  }, [clearAuth])

  const login = useCallback(
    async (credentials) => {
      const res = await api.post('/auth/login', credentials)
      persistAuth(res.data.token, res.data.user)
      return res.data.user
    },
    [persistAuth],
  )

  const register = useCallback(
    async (payload) => {
      const res = await api.post('/auth/register', payload)
      persistAuth(res.data.token, res.data.user)
      return res.data.user
    },
    [persistAuth],
  )

  const logout = useCallback(async () => {
    try {
      if (localStorage.getItem(TOKEN_KEY)) await api.post('/auth/logout')
    } catch {
      // Even if the server is unreachable, the local session must be cleared.
    } finally {
      clearAuth()
    }
  }, [clearAuth])

  const refreshUser = useCallback(async () => {
    const res = await api.get('/auth/me')
    setUser(res.data)
    localStorage.setItem(USER_KEY, JSON.stringify(res.data))
    return res.data
  }, [])

  const updateUser = useCallback((newUser) => {
    setUser(newUser)
    localStorage.setItem(USER_KEY, JSON.stringify(newUser))
  }, [])

  const value = useMemo(
    () => ({
      user,
      token,
      initializing,
      isAuthenticated: Boolean(user && token),
      login,
      register,
      logout,
      refreshUser,
      updateUser,
    }),
    [user, token, initializing, login, register, logout, refreshUser, updateUser],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
```

<h3 class="file-title">B.11 frontend/src/App.jsx</h3>
<p class="file-meta">File: <code>frontend/src/App.jsx</code> · 137 lines · complete listing</p>

```jsx
import { useEffect } from 'react'
import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { App as AntdApp } from 'antd'
import { bindFeedback } from './utils/feedback'
import { useAuth } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import AppLayout from './components/AppLayout'

import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import { CourseCatalog, MyCourses } from './pages/CourseCatalog'
import CourseDetailPage from './pages/CourseDetailPage'
import ManageCoursesPage from './pages/ManageCoursesPage'
import ManageCoursePage from './pages/ManageCoursePage'
import QuestionBankPage from './pages/QuestionBankPage'
import ExamCenterPage from './pages/ExamCenterPage'
import TakeExamPage from './pages/TakeExamPage'
import ResultsPage from './pages/ResultsPage'
import AttemptResultPage from './pages/AttemptResultPage'
import ManageExamsPage from './pages/ManageExamsPage'
import ExamBuilderPage from './pages/ExamBuilderPage'
import ExamAttemptsPage from './pages/ExamAttemptsPage'
import LiveListPage from './pages/LiveListPage'
import ManageLivePage from './pages/ManageLivePage'
import LiveRoomPage from './pages/LiveRoomPage'
import NotificationsPage from './pages/NotificationsPage'
import ProfilePage from './pages/ProfilePage'
import AdminUsersPage from './pages/AdminUsersPage'
import AdminReportsPage from './pages/AdminReportsPage'
import { ForbiddenPage, NotFoundPage } from './pages/ErrorPages'

function FeedbackBridge() {
  const { message, notification, modal } = AntdApp.useApp()
  useEffect(() => {
    bindFeedback({ message, notification, modal })
  }, [message, notification, modal])
  return null
}

function ScrollToTop() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [pathname])
  return null
}

function LandingRoute() {
  const { user } = useAuth()
  return user ? <Navigate to="/app/dashboard" replace /> : <LandingPage />
}

export default function App() {
  return (
    <>
      <FeedbackBridge />
      <ScrollToTop />
      <Routes>
        <Route path="/" element={<LandingRoute />} />
        <Route path="/welcome" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Focused exam-taking experience (no sidebar, distraction-free) */}
        <Route
          path="/app/exams/:id/take"
          element={
            <ProtectedRoute roles={['student']}>
              <TakeExamPage />
            </ProtectedRoute>
          }
        />

        {/* Focused live classroom */}
        <Route
          path="/app/live/:id/room"
          element={
            <ProtectedRoute>
              <LiveRoomPage />
            </ProtectedRoute>
          }
        />

        <Route
          path="/app"
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/app/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />

          {/* Courses */}
          <Route path="courses" element={<ProtectedRoute roles={['student']}><CourseCatalog /></ProtectedRoute>} />
          <Route path="my-courses" element={<ProtectedRoute roles={['student']}><MyCourses /></ProtectedRoute>} />
          <Route path="courses/:id" element={<CourseDetailPage />} />
          <Route path="manage/courses" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageCoursesPage /></ProtectedRoute>} />
          <Route path="manage/courses/:id" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageCoursePage /></ProtectedRoute>} />

          {/* Question bank */}
          <Route path="questions" element={<ProtectedRoute roles={['teacher', 'admin']}><QuestionBankPage /></ProtectedRoute>} />

          {/* Exams */}
          <Route path="exams" element={<ProtectedRoute roles={['student']}><ExamCenterPage /></ProtectedRoute>} />
          <Route path="results" element={<ProtectedRoute roles={['student']}><ResultsPage /></ProtectedRoute>} />
          <Route path="results/:attemptId" element={<AttemptResultPage />} />
          <Route path="manage/exams" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageExamsPage /></ProtectedRoute>} />
          <Route path="manage/exams/:id" element={<ProtectedRoute roles={['teacher', 'admin']}><ExamBuilderPage /></ProtectedRoute>} />
          <Route path="manage/exams/:id/attempts" element={<ProtectedRoute roles={['teacher', 'admin']}><ExamAttemptsPage /></ProtectedRoute>} />

          {/* Live sessions */}
          <Route path="live" element={<ProtectedRoute roles={['student']}><LiveListPage /></ProtectedRoute>} />
          <Route path="manage/live" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageLivePage /></ProtectedRoute>} />

          {/* Shared */}
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="forbidden" element={<ForbiddenPage />} />

          {/* Admin */}
          <Route path="admin" element={<Navigate to="/app/dashboard" replace />} />
          <Route path="admin/users" element={<ProtectedRoute roles={['admin']}><AdminUsersPage /></ProtectedRoute>} />
          <Route path="admin/reports" element={<ProtectedRoute roles={['admin']}><AdminReportsPage /></ProtectedRoute>} />

          <Route path="*" element={<NotFoundPage inside />} />
        </Route>

        <Route path="/403" element={<ForbiddenPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </>
  )
}
```

<h3 class="file-title">B.12 frontend/src/components/GlobalSearch.jsx</h3>
<p class="file-meta">File: <code>frontend/src/components/GlobalSearch.jsx</code> · 128 lines · complete listing</p>

```jsx
import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Input, Spin } from 'antd'
import {
  FileDoneOutlined,
  ReadOutlined,
  SearchOutlined,
  SolutionOutlined,
  TeamOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'

const GROUP_ICONS = {
  courses: <ReadOutlined />,
  exams: <FileDoneOutlined />,
  live_sessions: <VideoCameraOutlined />,
  questions: <SolutionOutlined />,
  users: <TeamOutlined />,
}

export default function GlobalSearch() {
  const navigate = useNavigate()
  const wrapperRef = useRef(null)
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)

  useEffect(() => {
    const onPointerDown = (event) => {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) setOpen(false)
    }
    document.addEventListener('pointerdown', onPointerDown)
    return () => document.removeEventListener('pointerdown', onPointerDown)
  }, [])

  useEffect(() => {
    const q = query.trim()
    if (q.length < 2) {
      setData(null)
      setLoading(false)
      return undefined
    }
    setLoading(true)
    const timer = window.setTimeout(() => {
      api
        .get('/search', { params: { q } })
        .then((res) => setData(res.data))
        .catch(() => setData(null))
        .finally(() => setLoading(false))
    }, 260)
    return () => window.clearTimeout(timer)
  }, [query])

  const go = (link) => {
    setOpen(false)
    setQuery('')
    setData(null)
    navigate(link)
  }

  const showPanel = open && query.trim().length >= 2
  const groups = data?.groups || []

  return (
    <div className="global-search" ref={wrapperRef}>
      <Input
        value={query}
        onChange={(event) => {
          setQuery(event.target.value)
          setOpen(true)
        }}
        onFocus={() => setOpen(true)}
        prefix={<SearchOutlined />}
        placeholder="Search courses, exams, live sessions…"
        allowClear
        size="large"
        aria-label="Global search"
        className="global-search-input"
      />
      {showPanel ? (
        <div className="global-search-panel">
          {loading ? (
            <div className="search-loading"><Spin size="small" /> Searching…</div>
          ) : groups.length === 0 ? (
            <div className="search-empty">
              <SearchOutlined />
              <strong>No matches for “{query.trim()}”</strong>
              <span>Try a course code (CS201), a topic (database), or an exam name.</span>
            </div>
          ) : (
            <>
              <div className="search-panel-head">
                <span>Results for “{query.trim()}”</span>
                <small>{data?.total || 0} match{data?.total === 1 ? '' : 'es'}</small>
              </div>
              {groups.map((group) => (
                <div className="search-result-group" key={group.type}>
                  <div className="search-result-group-title">
                    <span>{group.label}</span>
                    <span className="search-group-count">{group.count}</span>
                  </div>
                  {group.items.map((item) => (
                    <button
                      type="button"
                      className="search-result-item"
                      key={`${group.type}-${item.id}`}
                      onClick={() => go(item.link)}
                    >
                      <span className={`search-result-icon search-icon-${group.type}`}>
                        {GROUP_ICONS[group.type] || <SearchOutlined />}
                      </span>
                      <span className="search-result-copy">
                        <strong>{item.title}</strong>
                        <small>{item.subtitle}</small>
                      </span>
                    </button>
                  ))}
                </div>
              ))}
            </>
          )}
        </div>
      ) : null}
    </div>
  )
}
```

<h3 class="file-title">B.13 frontend/src/pages/TakeExamPage.jsx</h3>
<p class="file-meta">File: <code>frontend/src/pages/TakeExamPage.jsx</code> · 627 lines · complete listing</p>

```jsx
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Button, Modal, Progress, Spin } from 'antd'
import {
  ArrowLeftOutlined,
  ArrowRightOutlined,
  CheckCircleFilled,
  CheckCircleOutlined,
  ClockCircleOutlined,
  ExclamationCircleFilled,
  FileDoneOutlined,
  FlagFilled,
  FlagOutlined,
  ReloadOutlined,
  SafetyCertificateOutlined,
  SendOutlined,
  SyncOutlined,
  WarningOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import Brand from '../components/Brand'
import AvatarBadge from '../components/AvatarBadge'
import QuestionAnswerInput from '../components/QuestionAnswerInput'
import { DifficultyPill, QuestionTypePill } from '../components/StatusTags'
import { toast } from '../utils/feedback'
import { dayjs } from '../utils/format'

const draftKey = (attemptId) => `starclass_exam_draft_${attemptId}`

function hydrateAnswers(rawMap, questions) {
  const hydrated = {}
  questions.forEach((question) => {
    const raw = rawMap?.[question.id]
    if (raw === undefined || raw === null || raw === '') return
    if (question.type === 'multiple_choice') {
      hydrated[question.id] = String(raw).split(',').map((item) => item.trim()).filter(Boolean)
    } else {
      hydrated[question.id] = String(raw)
    }
  })
  return hydrated
}

function formatClock(totalSeconds) {
  const value = Math.max(0, Math.floor(totalSeconds || 0))
  const hours = Math.floor(value / 3600)
  const minutes = Math.floor((value % 3600) / 60)
  const seconds = value % 60
  if (hours > 0) return `${hours}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
}

export default function TakeExamPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()

  const [payload, setPayload] = useState(null)
  const [initializing, setInitializing] = useState(true)
  const [error, setError] = useState('')
  const [answers, setAnswers] = useState({})
  const [flags, setFlags] = useState([])
  const [current, setCurrent] = useState(0)
  const [tabSwitches, setTabSwitches] = useState(0)
  const [timeLeft, setTimeLeft] = useState(0)
  const [totalSeconds, setTotalSeconds] = useState(0)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [restoredNotice, setRestoredNotice] = useState(false)
  const [saveState, setSaveState] = useState('saved')
  const [savedAt, setSavedAt] = useState(null)

  const deadlineRef = useRef(0)
  const submittedRef = useRef(false)
  const submittingRef = useRef(false)
  const autoAttemptedRef = useRef(false)
  const answersRef = useRef({})
  const tabSwitchesRef = useRef(0)
  const payloadRef = useRef(null)

  useEffect(() => {
    answersRef.current = answers
  }, [answers])
  useEffect(() => {
    tabSwitchesRef.current = tabSwitches
  }, [tabSwitches])
  useEffect(() => {
    payloadRef.current = payload
  }, [payload])

  const startExam = useCallback(() => {
    setInitializing(true)
    setError('')
    setPayload(null)
    submittedRef.current = false
    submittingRef.current = false
    autoAttemptedRef.current = false
    api
      .post(`/exams/${id}/start`)
      .then((res) => {
        const data = res.data
        let draft = null
        try {
          draft = JSON.parse(localStorage.getItem(draftKey(data.attempt.id)) || 'null')
        } catch {
          draft = null
        }
        const serverAnswers = hydrateAnswers(data.saved_answers, data.questions)
        if (draft) {
          const restoredAnswers = { ...serverAnswers, ...(draft.answers || {}) }
          const restoredFlags = draft.flags || []
          const restoredIndex = Math.min(Math.max(0, draft.current || 0), Math.max(0, data.questions.length - 1))
          setAnswers(restoredAnswers)
          answersRef.current = restoredAnswers
          setFlags(restoredFlags)
          setCurrent(restoredIndex)
          const restoredSwitches = Math.max(draft.tabSwitches || 0, data.attempt.tab_switch_count || 0)
          setTabSwitches(restoredSwitches)
          tabSwitchesRef.current = restoredSwitches
          setRestoredNotice(true)
        } else {
          setAnswers(serverAnswers)
          answersRef.current = serverAnswers
          setFlags([])
          setCurrent(0)
          const initialSwitches = data.attempt.tab_switch_count || 0
          setTabSwitches(initialSwitches)
          tabSwitchesRef.current = initialSwitches
        }
        setSaveState('saved')
        setSavedAt(null)
        const serverNow = dayjs(data.server_now).valueOf()
        const expires = dayjs(data.attempt.expires_at).valueOf()
        const remainingMs = Math.max(0, expires - serverNow)
        deadlineRef.current = Date.now() + remainingMs
        const remainingSeconds = Math.max(0, Math.ceil(remainingMs / 1000))
        setTotalSeconds(remainingSeconds)
        setTimeLeft(remainingSeconds)
        setPayload(data)
        payloadRef.current = data
      })
      .catch((err) => setError(err.message || 'Unable to start this exam.'))
      .finally(() => setInitializing(false))
  }, [id])

  useEffect(() => {
    startExam()
  }, [startExam])

  const doSubmit = useCallback(
    async (auto = false) => {
      const data = payloadRef.current
      if (!data || submittedRef.current || submittingRef.current) return
      submittingRef.current = true
      setSubmitting(true)
      const currentAnswers = answersRef.current || {}
      const answerList = data.questions.map((question) => ({
        question_id: question.id,
        answer: currentAnswers[question.id] ?? null,
      }))
      try {
        const res = await api.post(`/exams/${data.exam.id}/submit`, {
          answers: answerList,
          tab_switch_count: tabSwitchesRef.current || 0,
        })
        submittedRef.current = true
        try {
          localStorage.removeItem(draftKey(data.attempt.id))
        } catch {
          // Storage may be unavailable in private mode; the server already holds the submission.
        }
        toast.success(auto ? 'Time is up — your exam was submitted automatically.' : 'Exam submitted successfully.')
        navigate(`/app/results/${res.data.id}`, { replace: true })
      } catch (err) {
        submittingRef.current = false
        setSubmitting(false)
        toast.error(err.message || 'Unable to submit your exam. Check your connection and try again.')
      }
    },
    [navigate],
  )

  // Countdown timer driven by a server-adjusted deadline (immune to local clock changes).
  useEffect(() => {
    if (!payload) return undefined
    const tick = () => {
      if (submittedRef.current) return
      const remaining = Math.max(0, Math.ceil((deadlineRef.current - Date.now()) / 1000))
      setTimeLeft(remaining)
      if (remaining <= 0 && !autoAttemptedRef.current) {
        autoAttemptedRef.current = true
        doSubmit(true)
      }
    }
    tick()
    const timer = window.setInterval(tick, 500)
    return () => window.clearInterval(timer)
  }, [payload, doSubmit])

  // Track tab switches as an integrity signal (shown to the teacher in the grading view).
  useEffect(() => {
    if (!payload) return undefined
    const onVisibility = () => {
      if (document.hidden && !submittedRef.current) {
        setTabSwitches((prev) => {
          const next = prev + 1
          tabSwitchesRef.current = next
          return next
        })
        toast.warning('Tab switch detected. This is recorded in your exam integrity report.', 3)
      }
    }
    document.addEventListener('visibilitychange', onVisibility)
    return () => document.removeEventListener('visibilitychange', onVisibility)
  }, [payload])

  // Warn before accidentally closing or refreshing the page during an active attempt.
  useEffect(() => {
    if (!payload) return undefined
    const onBeforeUnload = (event) => {
      if (submittedRef.current) return
      event.preventDefault()
      event.returnValue = ''
    }
    window.addEventListener('beforeunload', onBeforeUnload)
    return () => window.removeEventListener('beforeunload', onBeforeUnload)
  }, [payload])

  // Persist in-progress answers so an accidental refresh does not lose work.
  useEffect(() => {
    if (!payload || submittedRef.current) return
    try {
      localStorage.setItem(
        draftKey(payload.attempt.id),
        JSON.stringify({ answers, flags, current, tabSwitches }),
      )
    } catch {
      // Ignore storage quota / private mode errors.
    }
  }, [answers, flags, current, tabSwitches, payload])

  // Server-side autosave: lets the teacher monitor progress and force-submit if needed.
  useEffect(() => {
    if (!payload || submittedRef.current) return undefined
    const timer = window.setTimeout(() => {
      if (submittedRef.current || submittingRef.current) return
      setSaveState('saving')
      const body = {
        answers: payload.questions.map((item) => ({
          question_id: item.id,
          answer: answers[item.id] ?? null,
        })),
        tab_switch_count: tabSwitchesRef.current,
      }
      api
        .put(`/exams/${payload.exam.id}/autosave`, body)
        .then((res) => {
          if (submittedRef.current) return
          setSaveState('saved')
          setSavedAt(res.data.saved_at)
        })
        .catch(() => {
          if (!submittedRef.current) setSaveState('error')
        })
    }, 1100)
    return () => window.clearTimeout(timer)
  }, [answers, tabSwitches, payload])

  // Poll teacher controls: deadline extensions and force-submission.
  useEffect(() => {
    if (!payload) return undefined
    let cancelled = false
    const poll = async () => {
      if (submittedRef.current) return
      try {
        const res = await api.get(`/exams/${payload.exam.id}/attempt-state`)
        if (cancelled || submittedRef.current) return
        const state = res.data.attempt
        if (state.status !== 'in_progress') {
          submittedRef.current = true
          try {
            localStorage.removeItem(draftKey(payload.attempt.id))
          } catch {
            // ignore storage errors
          }
          toast.info('Your teacher submitted this exam for you. Opening your submission status…', 4)
          navigate(`/app/results/${payload.attempt.id}`, { replace: true })
          return
        }
        const newDeadline = dayjs(state.expires_at).valueOf()
        if (newDeadline > deadlineRef.current + 1500) {
          deadlineRef.current = newDeadline
          const serverNow = dayjs(res.data.server_now).valueOf()
          const remaining = Math.max(0, Math.ceil((newDeadline - serverNow) / 1000))
          setTimeLeft(remaining)
          setTotalSeconds((prev) => Math.max(prev, remaining))
          toast.info(`Your teacher extended the exam time. ${formatClock(remaining)} remaining.`, 4)
        }
        if ((state.tab_switch_count || 0) > tabSwitchesRef.current) {
          tabSwitchesRef.current = state.tab_switch_count
          setTabSwitches(state.tab_switch_count)
        }
      } catch {
        // Ignore transient polling errors; the exam can continue offline with local autosave.
      }
    }
    const timer = window.setInterval(poll, 6000)
    return () => {
      cancelled = true
      window.clearInterval(timer)
    }
  }, [payload, navigate])

  useEffect(() => {
    if (restoredNotice) {
      toast.info('We restored your saved answers for this attempt.')
      setRestoredNotice(false)
    }
  }, [restoredNotice])

  const questions = payload?.questions || []
  const total = questions.length
  const safeCurrent = Math.min(current, Math.max(0, total - 1))
  const question = questions[safeCurrent]

  const isAnswered = useCallback((item) => {
    const value = answers[item.id]
    if (value === undefined || value === null) return false
    if (Array.isArray(value)) return value.length > 0
    return String(value).trim().length > 0
  }, [answers])

  const answeredCount = useMemo(() => questions.filter((item) => isAnswered(item)).length, [questions, isAnswered])
  const unansweredCount = total - answeredCount
  const flaggedCount = flags.length

  const toggleFlag = () => {
    if (!question) return
    setFlags((prev) => (prev.includes(question.id) ? prev.filter((item) => item !== question.id) : [...prev, question.id]))
  }

  const setAnswer = (value) => {
    if (!question) return
    setAnswers((prev) => ({ ...prev, [question.id]: value }))
  }

  if (initializing) {
    return (
      <div className="exam-boot">
        <Brand />
        <Spin size="large" />
        <h2>Preparing your exam…</h2>
        <p>Loading questions and starting your timer securely.</p>
      </div>
    )
  }

  if (error || !payload || !question) {
    return (
      <div className="exam-error-screen">
        <div className="exam-error-top"><Brand /></div>
        <div className="surface-card exam-error-card">
          <div className="exam-error-icon"><ExclamationCircleFilled /></div>
          <h1>We could not open this exam</h1>
          <p>{error || 'This exam is not available right now.'}</p>
          <div className="exam-error-actions">
            <Button size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate('/app/exams')}>
              Back to Exam Center
            </Button>
            <Button size="large" type="primary" icon={<ReloadOutlined />} onClick={startExam}>
              Try again
            </Button>
          </div>
        </div>
      </div>
    )
  }

  const timerDanger = timeLeft <= 300
  const timerWarn = !timerDanger && timeLeft <= 600
  const timerPercent = totalSeconds > 0 ? Math.min(100, Math.round((timeLeft / totalSeconds) * 100)) : 0
  const flagged = flags.includes(question.id)

  return (
    <div className="exam-shell">
      <header className="exam-topbar">
        <div className="exam-topbar-left">
          <Brand to="/app/exams" size={36} />
          <span className="exam-topbar-divider" />
          <div className="exam-topbar-title">
            <strong>{payload.exam.title}</strong>
            <span>{payload.exam.course.code} · {payload.exam.course.title}</span>
          </div>
        </div>
        <div className="exam-topbar-right">
          <div className={`exam-timer-pill ${timerDanger ? 'danger' : timerWarn ? 'warn' : ''}`}>
            <ClockCircleOutlined />
            <div>
              <span>Time remaining</span>
              <strong>{formatClock(timeLeft)}</strong>
            </div>
          </div>
          <Button type="primary" size="large" icon={<SendOutlined />} loading={submitting} onClick={() => setConfirmOpen(true)}>
            Submit exam
          </Button>
        </div>
      </header>

      <div className="exam-layout">
        <main className="exam-main">
          <div className="exam-mobile-progress">
            <span>Question {safeCurrent + 1} of {total}</span>
            <div>
              <Progress percent={Math.round((answeredCount / total) * 100)} showInfo={false} strokeColor="#5B4BFF" trailColor="#E9ECF5" size={['100%', 6]} />
              <span>{answeredCount}/{total} answered</span>
            </div>
          </div>

          <section className="surface-card exam-question-card">
            <div className="exam-question-top">
              <div className="exam-question-count">
                Question <strong>{safeCurrent + 1}</strong> <span>of {total}</span>
              </div>
              <div className="exam-question-tags">
                <QuestionTypePill type={question.type} />
                <DifficultyPill difficulty={question.difficulty} />
                <span className="pill pill-indigo">{question.points} point{question.points === 1 ? '' : 's'}</span>
              </div>
            </div>

            <div className="exam-question-toolbar">
              <button
                type="button"
                className={`flag-btn ${flagged ? 'active' : ''}`}
                onClick={toggleFlag}
              >
                {flagged ? <FlagFilled /> : <FlagOutlined />} {flagged ? 'Flagged for review' : 'Flag for review'}
              </button>
            </div>

            <h1 className="exam-question-stem">{question.stem}</h1>
            <QuestionAnswerInput
              question={question}
              value={answers[question.id]}
              onChange={setAnswer}
              disabled={submitting}
            />
          </section>

          <div className="exam-question-footer">
            <Button
              size="large"
              icon={<ArrowLeftOutlined />}
              disabled={safeCurrent === 0}
              onClick={() => setCurrent(Math.max(0, safeCurrent - 1))}
            >
              Previous
            </Button>
            <div className="exam-footer-status">
              {isAnswered(question) ? (
                <span className="exam-saved-hint"><CheckCircleFilled /> Answer saved on this device</span>
              ) : (
                <span className="exam-unsaved-hint">Not answered yet</span>
              )}
              <span className={`exam-autosave-state ${saveState}`}>
                {saveState === 'saving' ? <SyncOutlined spin /> : saveState === 'error' ? <WarningOutlined /> : <CheckCircleOutlined />}
                {saveState === 'saving'
                  ? 'Saving to server…'
                  : saveState === 'error'
                    ? 'Server save failed — local copy kept'
                    : `Teacher monitor synced${savedAt ? ` · ${dayjs(savedAt).format('h:mm:ss A')}` : ''}`}
              </span>
            </div>
            {safeCurrent < total - 1 ? (
              <Button
                type="primary"
                size="large"
                onClick={() => setCurrent(Math.min(total - 1, safeCurrent + 1))}
              >
                Next question <ArrowRightOutlined />
              </Button>
            ) : (
              <Button type="primary" size="large" icon={<SendOutlined />} onClick={() => setConfirmOpen(true)}>
                Review &amp; submit
              </Button>
            )}
          </div>
        </main>

        <aside className="exam-side">
          <section className="surface-card exam-side-card">
            <div className="exam-ring-wrap">
              <Progress
                type="circle"
                percent={timerPercent}
                size={124}
                strokeWidth={8}
                strokeColor={timerDanger ? '#EF4444' : timerWarn ? '#F59E0B' : '#5B4BFF'}
                trailColor="#EEF0F8"
                format={() => <span className={`exam-ring-time ${timerDanger ? 'danger' : ''}`}>{formatClock(timeLeft)}</span>}
              />
              <div className="exam-ring-label">
                <span><ClockCircleOutlined /> Time remaining</span>
                <small>Auto-submits when the timer reaches 00:00</small>
              </div>
            </div>

            <div className="exam-side-progress">
              <div>
                <span>Your progress</span>
                <strong>{answeredCount} of {total} answered</strong>
              </div>
              <Progress percent={total ? Math.round((answeredCount / total) * 100) : 0} showInfo={false} strokeColor="#5B4BFF" trailColor="#EEF0F8" size={['100%', 8]} />
            </div>

            <div className="exam-nav">
              <div className="exam-nav-head">
                <span>Question navigator</span>
                <small>{flaggedCount} flagged</small>
              </div>
              <div className="exam-nav-grid">
                {questions.map((item, index) => (
                  <button
                    key={item.id}
                    type="button"
                    className={`exam-nav-btn ${index === safeCurrent ? 'current' : ''} ${isAnswered(item) ? 'answered' : ''} ${flags.includes(item.id) ? 'flagged' : ''}`}
                    onClick={() => setCurrent(index)}
                    aria-label={`Go to question ${index + 1}`}
                  >
                    {index + 1}
                  </button>
                ))}
              </div>
              <div className="exam-legend">
                <span><i className="legend-dot answered" /> Answered</span>
                <span><i className="legend-dot current" /> Current</span>
                <span><i className="legend-dot flagged" /> Flagged</span>
                <span><i className="legend-dot" /> Unanswered</span>
              </div>
            </div>

            <div className="exam-integrity">
              <SafetyCertificateOutlined />
              <div>
                <strong>Focus mode &amp; teacher controls</strong>
                <span>Tab switches are tracked ({tabSwitches} so far). Answers auto-save to the server; your teacher can extend time or submit for you.</span>
              </div>
            </div>

            <Button type="primary" size="large" block icon={<SendOutlined />} loading={submitting} onClick={() => setConfirmOpen(true)}>
              Submit exam
            </Button>
          </section>

          <section className="surface-card exam-side-card exam-student-card">
            <AvatarBadge user={user} size={38} />
            <div>
              <strong>{user.full_name}</strong>
              <span>{user.student_no || user.email}</span>
            </div>
            <span className="pill pill-indigo">{payload.exam.total_points} total points</span>
          </section>

          <section className="surface-card exam-side-card exam-info-card">
            <h3><FileDoneOutlined /> Before you submit</h3>
            <ul>
              <li>The timer keeps running while you read and answer.</li>
              <li>Unanswered questions score zero.</li>
              <li>Objective questions are auto-graded instantly.</li>
              <li>Short answers are reviewed by your instructor.</li>
              <li>Your teacher can release results only when ready.</li>
            </ul>
          </section>
        </aside>
      </div>

      <Modal
        open={confirmOpen}
        onCancel={() => !submitting && setConfirmOpen(false)}
        title="Submit your exam?"
        width={560}
        footer={[
          <Button key="cancel" size="large" disabled={submitting} onClick={() => setConfirmOpen(false)}>
            Keep working
          </Button>,
          <Button
            key="submit"
            type="primary"
            size="large"
            icon={<SendOutlined />}
            loading={submitting}
            onClick={() => {
              setConfirmOpen(false)
              doSubmit(false)
            }}
          >
            Submit now
          </Button>,
        ]}
      >
        <div className="submit-summary">
          <div className="submit-summary-grid">
            <div><span>Answered</span><strong className="text-success">{answeredCount}</strong></div>
            <div><span>Unanswered</span><strong className={unansweredCount ? 'text-danger' : ''}>{unansweredCount}</strong></div>
            <div><span>Flagged</span><strong>{flaggedCount}</strong></div>
            <div><span>Tab switches</span><strong>{tabSwitches}</strong></div>
          </div>
          {unansweredCount > 0 ? (
            <div className="submit-warning">
              <WarningOutlined />
              <span>You still have <strong>{unansweredCount} unanswered question{unansweredCount === 1 ? '' : 's'}</strong>. Unanswered questions will receive zero points.</span>
            </div>
          ) : (
            <div className="submit-ok">
              <CheckCircleFilled />
              <span>All questions answered — you are ready to submit.</span>
            </div>
          )}
          <p className="submit-note">
            Once submitted, your answers are final and cannot be changed. Your teacher will review short-answer responses.
          </p>
        </div>
      </Modal>
    </div>
  )
}
```

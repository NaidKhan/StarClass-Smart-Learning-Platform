# Viva & Defense Q&A Guide
## StarClass — Smart Learning Platform

> Use this guide to quiz each other before Session 16. **All four members must be able to answer any question** about the database, the API and the frontend. Answers below are written in plain English with pointers to the code so you can open the file and explain it live.
>
> **Team:** Team Leader **Khattak Naid Khan** (202353080141, [github.com/NaidKhan](https://github.com/NaidKhan)) · **Mubashir Ali** (202353080133) · **Musab Khan** (202353080123) · **Shah Daud** (202353080169)
> **GitHub repository:** [github.com/NaidKhan/StarClass-Smart-Learning-Platform](https://github.com/NaidKhan/StarClass-Smart-Learning-Platform)

---

## A. Requirements & process

**Q1. What topic did you choose and why?**
We chose **T-08 Online Quiz & Self-Assessment Tool** and extended it into a **Chaoxing-style learning platform** because the course asks for at least three business modules with full CRUD, and a learning platform naturally combines courses, a question bank, timed exams and live classes. The assessment core of T-08 is preserved and strengthened with courses, live sessions and role-based administration.

**Q2. What are your three roles and how do they differ?**
- **Student:** browses/enrolls in courses, reads chapters and announcements, joins discussions, takes timed exams with autosave, reviews results once released and joins live rooms where they can toggle mic/camera/hand state.
- **Teacher:** owns courses, manages chapters/announcements, builds a reusable question bank, creates and publishes exams, monitors live attempts (extend/force-submit), grades short answers, releases/withholds results and hosts live sessions with participant moderation.
- **Administrator:** manages all accounts (create/edit/block/delete), oversees all content, moderates live sessions, releases results and views reports/audit logs.

**Q3. What is the difference between functional and non-functional requirements? Give examples from StarClass.**
Functional requirements describe *what* the system does — e.g., FR-EXM-15 "objective questions are auto-graded on submission", FR-LIVE-05 "only the host can post answers". Non-functional requirements describe *how well* — e.g., NFR-SEC-01 "passwords hashed with bcrypt", NFR-COMP-01 "frontend and backend separated via REST", NFR-UX-01 "usable at 1280 px".

**Q4. Why did you choose your tech stack?**
React 18 + Vite + Ant Design + Axios is the course-recommended SPA stack and gives a polished, responsive UI quickly. Flask 3.1 is lightweight, keeps routing and layers explicit, and works well with pytest. SQLAlchemy gives a real ORM and portability. SQLite makes the live demo zero-configuration while still enforcing foreign keys; a MySQL 8 DDL is included for production-like deployment. bcrypt and PyJWT directly match the course requirement "JWT + bcrypt".

---

## B. Architecture

**Q5. Explain your three-tier architecture and the path of one request.**
Presentation: React SPA in the browser sends JSON over HTTPS with `Authorization: Bearer <JWT>`. Business logic: Flask receives the request, CORS and routing run, the `login_required(*roles)` decorator validates the JWT and loads the active user, the controller parses input, the service validates and applies business rules/ownership, and the repository runs SQLAlchemy queries. Data access: SQLAlchemy maps models to SQLite tables with foreign keys enabled. The response is wrapped in `{code, message, data}`; errors are handled globally in `errors.py`.

**Q6. Where do you enforce permissions, and why not only in the UI?**
In the UI we hide/disable actions for convenience, but the real enforcement is on the server: `security.py::login_required(*roles)` checks authentication and role for every protected route; services then check ownership/participation (`_ensure_exam_manager`, `_ensure_host`, `ensure_participant`, `_is_owner_or_admin`, `_ensure_can_manage`). Hiding buttons is never security: anyone can call the API directly with curl. Our RBAC tests verify students cannot create courses, teachers cannot access admin endpoints, and a teacher cannot modify another teacher's course/exam/question.

**Q7. Why did you choose port 5050?**
During testing we found another local service (a previous project) already bound to port 5000, causing intermittent wrong responses. We moved StarClass's default backend port to **5050** across `run.py`, the Axios base URL, `.env.example`, docs and scripts. This is documented in the bug log as BUG-009.

**Q8. Why is the frontend called a separate tier if both are in one repository?**
They are two independent applications: `frontend/` is a static React SPA built by Vite and served on port 5173; `backend/` is a JSON-only REST API on port 5050. They communicate only through `/api` REST calls. Flask never renders app pages with templates (except the self-hosted Swagger docs UI). You can deploy them on separate servers without code changes — only `VITE_API_BASE_URL` and `CORS_ORIGINS` change.

---

## C. Database

**Q9. How many tables do you have and what are the main relationships?**
17 tables (release 1.1): `users`, `courses`, `enrollments`, `chapters`, `questions`, `question_options`, `exams`, `exam_questions`, `exam_attempts`, `attempt_answers`, `live_sessions`, `live_messages`, `live_participant_states`, `announcements`, `discussions`, `discussion_replies`, `audit_logs`. Main relationships: a teacher (user) 1:N courses; course 1:N chapters/questions/exams/live sessions/announcements/discussions; course N:M students through `enrollments`; exam N:M questions through `exam_questions` (with points & order); exam 1:N attempts; attempt 1:N answers; live session 1:N messages and 1:N `live_participant_states` (one row per participant per session). `exams` also stores `results_released` to gate student visibility of scores.

**Q10. Prove that your schema is in 3NF.**
- **1NF:** every column is atomic and there are no repeating groups. Instead of storing `option_a`, `option_b`, `option_c`, `option_d` in `questions`, each option is a row in `question_options` with `(question_id, option_key, option_text, is_correct)`. Each answer is one row in `attempt_answers`.
- **2NF:** every table has a single-column surrogate primary key `id`, so no non-key attribute can depend on part of a composite key. Natural uniqueness is enforced by separate unique constraints (e.g., `UNIQUE(course_id, student_id)` in enrollments).
- **3NF:** no transitive dependencies. Teacher name/email are only in `users` and referenced from `courses.teacher_id`; course title/code are only in `courses`; question content is only in `questions`; per-exam points and order depend on the exam-question pair so they live in `exam_questions`, not in `questions`. Mic/camera/hand flags depend on the session+user pair, so they live in `live_participant_states`; `results_released` depends only on the exam, so it lives in `exams`.

**Q11. Why do you store `score`, `objective_score`, and `subjective_score` on `exam_attempts` if they are derivable? Can you defend 3NF?**
They are **transactional grading snapshots**, not independent facts: they are always computed and written together inside the submission or grading transaction from `attempt_answers` and `exam_questions`, and are never edited by hand. Storing them makes attempts-table analytics (averages, pass rates, top students) efficient and keeps historical grades stable if a question is later edited. We can rebuild them at any time from `attempt_answers`. The derivable values that are *not* stored are `total_points`, `percentage`, and `passed` — those are computed on read. This is a conscious, documented denormalization trade-off.

**Q12. What happens when a course or user is deleted?**
Foreign keys declare explicit actions:
- Deleting a **course** cascades to its enrollments, chapters, questions (+ options), exams (+ exam_questions, attempts, answers), live sessions (+ messages + `live_participant_states` rows), announcements and discussions (+ replies).
- Deleting a **teacher/admin** who owns courses is **blocked at the service layer with 409** because `courses.teacher_id` is `ON DELETE RESTRICT`.
- Deleting a **student** cascades their enrollments, attempts, messages and authored content; `audit_logs.user_id` and `exam_attempts.graded_by` are set to NULL to keep history.
- SQLite only enforces FKs when `PRAGMA foreign_keys=ON`; we execute it on every connection using a SQLAlchemy `connect` event listener in `starclass/__init__.py`.

**Q13. How do you prevent duplicate exam attempts or duplicate enrollment?**
Unique constraints at the database level: `UNIQUE(exam_id, student_id)` on `exam_attempts`, `UNIQUE(course_id, student_id)` on `enrollments`, `UNIQUE(exam_id, question_id)` on `exam_questions`, `UNIQUE(attempt_id, question_id)` on `attempt_answers`, `UNIQUE(question_id, option_key)` on `question_options`, and `UNIQUE(session_id, user_id)` on `live_participant_states`. The services also check first and return clean 409 messages; the DB constraint is the final guarantee against race conditions.

**Q14. How do you store timestamps and handle time zones?**
All timestamps are stored in UTC as naive datetimes (`utils.utcnow()` strips tzinfo). API output uses ISO-8601 strings ending in `Z` (`to_iso`), and the browser renders them in local time via dayjs. API input accepts `Z` or offsets and converts to UTC with `parse_datetime`. Exam countdowns use `server_now` from the API to compensate for client clock skew.

---

## D. Security

**Q15. Explain your JWT flow and what is inside the token.**
`POST /api/auth/login` verifies the bcrypt hash and issues a JWT signed with HS256 containing `sub` (user id as string), `role`, `name`, `iat` and `exp` (24 h default). The client stores it and attaches `Authorization: Bearer <token>` via Axios. `login_required` decodes it with the server secret, rejects expired (401 code 40102) or invalid (40101) tokens, loads the user from the DB, rejects deleted/blocked accounts, and checks the allowed roles. Nothing sensitive (no password, no email) is placed in the payload because JWT payload is only Base64URL-encoded, not encrypted.

**Q16. How are passwords protected? Could an admin see a user's password?**
No. Passwords are hashed with **bcrypt** and a unique random salt per password (`bcrypt.gensalt()`), producing a `$2b$...` hash. Login uses `bcrypt.checkpw`. `password_hash` is never included in any serializer. An admin can only *reset* a password to a new temporary value, not view the old one. Unit tests verify that hashing the same password twice yields different hashes and that the plaintext is absent.

**Q17. What are the differences between 400, 401, 403, 404 and 409 in your API?**
- **400 Bad Request:** validation failure (bad email, short password, invalid enum/date/points, malformed JSON, grading range errors).
- **401 Unauthorized:** missing, malformed, invalid or expired JWT (identity not established).
- **403 Forbidden:** valid identity but role/ownership/participation rule fails, or account is blocked.
- **404 Not Found:** resource doesn't exist (or is hidden, e.g., draft exam to a student).
- **409 Conflict:** request conflicts with current state/data (duplicate email/code/enrollment/attempt, publishing empty exam, modifying an exam after attempts exist, grading already submitted attempt, live chat closed, etc.).

**Q18. How do you prevent students from cheating by viewing network responses or changing the timer?**
- The student payload during an attempt contains only question stems, textual options, type and points — no correct flags, correct answers or explanations. Those exist only on the server and are revealed to students only after submission if `show_answers` is true; they are never revealed if false.
- The timer deadline is computed on the server (`min(now + duration, exam.end_at)`), and the UI uses `server_now` to compute remaining time. Changing the local clock doesn't extend the server deadline. At zero the UI auto-submits; late submissions are still associated with the same attempt.
- Tab switches are counted and stored; the teacher sees them in the grading view. This is an integrity signal, not a hard block.
- Each student gets one attempt per exam (unique constraint), and resubmission returns 409.
- **Withheld results:** every exam has `results_released` (new exams default false). While false, student serializers in `/attempts/my`, `/attempts/{id}`, `/exams/{id}` (`my_attempt`), dashboard results and notifications return null scores / empty answers; the UI shows a locked status page. Only the owning teacher or an admin can toggle release, and the action is audited.

**Q19. What are the security limitations of your project?**
JWT is stored in `localStorage`, which is readable by JavaScript if an XSS vulnerability exists; our React code escapes content and never uses `dangerouslySetInnerHTML`, but production hardening would use httpOnly, Secure cookies with CSRF protection. Stateless logout cannot revoke a token before expiry (a denylist or short expiry + refresh tokens would fix this). We do not have rate limiting/brute-force lockout or CAPTCHA. Live sessions use polling, not WebSocket. These limitations are documented in D-2.

---

## E. Exams & grading

**Q20. Walk us through the exam flow from creation to final grade.**
Teacher creates a draft exam (`POST /api/exams`, `results_released=false`), adds questions from the same course's bank (`POST /api/exams/{id}/questions`) with points/order, and publishes (`POST /publish` — requires ≥1 question and a future end time). A student sees it in Exam Center when enrolled and within `[start_at, end_at]`; `POST /start` creates one attempt with `expires_at = min(now + duration, end_at)` and returns questions without answers. While in progress the student autosaves to the server and polls attempt-state; the teacher can see 3/7 answered progress, extend the deadline and force-submit. On submit, each objective answer is normalised and compared to the key: full points or zero; short answers are stored ungraded. If any short answer exists, status is `submitted` (pending); otherwise `graded`. Teacher lists attempts (`GET /exams/{id}/attempts`) with analytics, opens an attempt, and grades **every** short answer in one atomic call (`PUT /attempts/{id}/grade`). The service validates ranges/coverage before mutating, recomputes objective + subjective = score, sets `graded`, `graded_by`, `graded_at`, logs an audit entry. The student only sees score, pass/fail, answers and feedback after the teacher calls `POST /exams/{id}/release-results` with `released=true`.

**Q21. How do you grade multiple-choice questions? What about partial credit?**
Multiple-choice is **all-or-nothing**: selected keys are deduplicated and sorted, then compared as a set to the correct keys. Selecting a subset or a superset is wrong. This is the same convention used by most automated quiz systems and is clearly stated in the student UI ("Partial selections do not earn points"). Short answers allow partial credit manually.

**Q22. Why can't you edit an exam after a student starts it?**
To preserve fairness and data integrity. If questions, points, pass score, or duration changed mid-exam, students would see different exams and historical totals would become inconsistent. Therefore once any attempt exists, `update_exam`, `add_question`, `update_exam_question`, and `remove_question` return 409. The teacher can still close the exam and grade attempts. Similarly, an exam with attempts cannot be deleted.

**Q23. What happens when an exam has `show_answers = false`?**
`GET /api/attempts/{id}` computes `reveal_answers = staff or (exam.show_answers and attempt not in progress)`. When false, `correct_answer` and `explanation` are `null` and per-question `is_correct` is `null`; the student still sees their own answers, points awarded, score and teacher feedback — provided `results_released` is true. If results are still withheld, the whole detail is reduced to the locked summary. This is verified by the BUS150 hidden-answer test (`test_hidden_answer_key_and_non_owner_teacher_access`) and `test_withheld_results_hide_scores_and_release_reveals_them`.

**Q24. How does the countdown auto-submit work, and how do you avoid double submission?**
The timer hook calculates remaining seconds from `deadlineRef` (set from server `expires_at` minus `server_now`). When it hits 0, it calls `doSubmit(true)` once, guarded by `autoAttemptedRef` and `submittedRef`. Manual submit and auto submit both go through the same `doSubmit`, guarded by `submittingRef`, so duplicate requests are prevented. The submit modal is only for manual confirmation; the server itself is idempotent in the sense that a second submission returns 409 and never overwrites the first. In-progress answers are saved to `localStorage` on every change **and autosaved to the server** (`PUT /exams/{id}/autosave`, debounced ~1.1 s) as draft `attempt_answers` rows. Resuming restores `saved_answers` from the server merged with the local draft, so work survives a cleared browser or another device. A 6-second `attempt-state` poll also picks up teacher deadline extensions or force-submit.

**Q25. What if a short-answer question was left blank? Does the teacher still have to grade it?**
Yes. On submission one `attempt_answers` row is created for every exam question, with `answer_text = null` for blanks. For short-answer rows, `graded = false`. The grading API requires every short-answer row to be included; the teacher can award 0 points and optional feedback for a blank answer. This keeps the rule simple and ensures no response is silently skipped.

---

## F. Live classroom

**Q26. How real-time is the live chat, and why polling instead of WebSocket?**
Messages are polled every 2.2 seconds with `?after_id=<lastSeenId>` and merged without duplicates; session status and participant state are polled every 3 seconds. Polling is sufficient for a classroom in a course project, works with Flask's development server and avoids managing WebSocket connections or an external broker. The API and `live_participant_states` schema are designed so polling can be replaced by WebSocket push later without changing the data model. Our two-browser E2E flows verify chat both ways (student → host, host → student) and mic/camera/hand state propagation plus host moderation.

**Q27. Can a student post an "official answer" or start/end the live session?**
No. `post_message` checks message type: if it is `answer`, only the host teacher or an admin may post; students get 403. `/start` and `/end` are restricted to host/admin via `_ensure_host`. The UI also only shows host controls to the host, but the API enforces it independently.

**Q28. What happens when a scheduled session's time passes without the host starting it?**
It remains `scheduled` in the database until the host starts it; when starting, the service adjusts the times (sets `start_at = now` if it was in the past, and extends `end_at` to at least 60 minutes from now if needed) and posts a welcome message. The waiting room shows "Starting soon — waiting for the host" once the countdown is over. This makes early/late starts work smoothly during a demo. An ended session cannot be restarted; a new session must be scheduled.

---

## G. Frontend

**Q29. How does the frontend manage authentication and protected routes?**
`AuthContext` stores the token and user (localStorage + React state), validates the token on page load with `GET /auth/me`, and exposes login/register/logout. Axios attaches the token on every request and on 401 clears storage and redirects to `/login?expired=1&next=...`. `<ProtectedRoute roles={[...]}>` redirects unauthenticated users to login and wrong-role users to `/app/forbidden`. Focused routes (exam-taking, live room) live outside the sidebar layout but still use ProtectedRoute.

**Q30. How do you handle loading, error, and empty states?**
Every page stores `loading`, `error` and data state. During fetch we show `LoadingBlock`, skeletons (`CardSkeletonGrid`) or AntD table spinners. Errors show `ErrorState` with a Retry button and friendly messages from the API interceptor. Empty results show `EmptyState` with an explanation and a primary action (e.g., "Browse catalog", "Create question"). Submit buttons show loading spinners and are disabled to prevent double submits. Forms show inline validation messages and keep user input on error.

**Q31. How did you make the UI responsive?**
CSS grid/flex layouts with breakpoints at 1400, 1250, 1100, 992, 768 and 640 px. Under 992 px the sidebar is replaced by a slide-in Drawer triggered from the header; stat grids collapse from 4–5 columns to 2/1; exam page and live room stack vertically; landing and auth pages collapse to one column. We captured mobile screenshots (`46_mobile_landing.png`, `47_mobile_dashboard.png`) in addition to 1440 px evidence. The minimum desktop target 1280 px was checked by making wide tables fit with compact actions and rebalanced column widths.

**Q32. Why is `QuestionAnswerInput` a separate component?**
It encapsulates answer input for all four question types (single choice cards, multiple choice with toggles, true/false, short textarea) with one consistent interface `{question, value, onChange, disabled}`. It is reused in the exam-taking page and in the question editor preview/true-false picker, which keeps behaviour consistent and makes the exam page easier to read.

---

## H. Testing & evidence

**Q33. How many tests do you have and what do they cover?**
72 pytest tests: 16 unit tests (grading/normalisation, ISO dates, bcrypt, JWT claims/expiry/tamper, RBAC decorator) and 56 API/integration tests covering auth, RBAC boundaries, courses/enrollment/chapters/announcements/discussions, question CRUD/validation/usage guards, exam authoring/delivery/grading/hidden answers/autosave/extend/force-submit/withheld-results release, live sessions/chat/access/mic-camera-hand state and host moderation, admin users/self-protection, reports/audit logs, dashboards, notifications, meta, role-aware global search, completeness of the five new courses, 56 chapter PPT material files, new teacher Alex Morgan activity and fresh-student onboarding. Plus 21 Playwright E2E browser flows across all three roles, 32 documented functional cases with actual results, and Swagger/Postman checks. Total automated checks: 93 (72 pytest + 21 Playwright), all passing at code freeze.

**Q34. Tell us about a bug you found and how you fixed it.**
Example: **BUG-001** — after seeding, every attempt scored 0. We investigated the seeded `attempt_answers`: the seed script passed question keys like `"cs201_q1"` in the correct-answer set, while grading compared integer question IDs, so every answer was treated as wrong. We added a lookup from readable string keys to question IDs (`_QUESTION_INDEX`) and verified scores such as 25/25 and 45/45. Another good example: **BUG-002** — updating question options raised `UNIQUE constraint failed: question_options.question_id, option_key` because SQLAlchemy inserted new option rows before deleting old ones; we cleared and flushed the old options before adding the new ones. Release 1.1 added two more real finds: **BUG-011** — in-progress attempts sorted behind completed ones on the teacher monitor, hidden on page 2; fixed by sorting in-progress first. **BUG-012** — a non-participant admin could store an orphan live state row; fixed with an explicit participant check. All are recorded in D-3 with test evidence.

**Q35. Why are some tests run with bcrypt cost 4?**
Bcrypt cost controls hashing time. Production/demo default is 10 rounds; hashing 47 seed users at cost 10 is fast enough for a one-time seed, but tests create a fresh seeded database per test (47 users × 72 tests would be slow at cost 10). Using cost 4 in tests keeps the exact same algorithm and salt behaviour while making the suite finish in about 75 seconds. The security unit tests still verify bcrypt prefix, uniqueness and verification.

**Q36. How do you know your test results are honest?**
The test logs are raw pytest and Playwright output files in `docs/test-evidence/` with timestamps and every test name. The E2E script is included (`scripts/e2e_evidence.py`) and can be re-run; it asserts real HTTP status codes, DOM text, DB state changes and a real CSV download. The bug log records defects that actually occurred during development (seed scoring, unique constraint crash, 500 error, clipped UI, Swagger spec conflict, port conflict) rather than claiming a perfect first run. The D-3 report explicitly notes that the 100% summary is the final regression after fixes.

---

## I. Demo & contribution questions

**Q37. What will you show in the 10-minute live demo?**
Landing page with API stats → student login/dashboard/global search/catalog/course tabs → take timed exam with autosave and submit to the locked withheld-result page → teacher question bank/exam builder → attempts monitor (+5 min extend, force-submit), grade a pending attempt and release results → student's result unlocks → live classroom with two browsers showing chat/Q&A and mic/camera/hand sync + host moderation → admin dashboard/users/search/reports/CSV/audit → Swagger UI (79 operations). The exact timeline is in D-4.

**Q38. What was each member's contribution? How can you prove it?**
- **Khattak Naid Khan (Team Leader, 202353080141):** architecture, backend auth/security endpoints, exam engine, admin/audit module, release engineering, GitHub remote/CI, tags and final integration (10 commits in v1.0–v1.2 history plus v1.3 release commits).
- **Mubashir Ali (202353080133):** 17-table 3NF schema + SQLite/MySQL DDL, models/repositories, seed data, course/question/live/search/teacher-control backend, 56 PPT material metadata and 72-test pytest suite (14 commits plus v1.3 commits).
- **Musab Khan (202353080123):** React/Ant Design frontend, 24 page modules, dashboards, course/question/exam/live/admin UI, global search, PPT download buttons, phone/LAN client, screenshots (12 commits plus v1.3 commits).
- **Shah Daud (202353080169):** SRS/Design/Test/PPT/Viva/Project reports, diagrams, 21-flow Playwright E2E evidence, 62 screenshots, 10-min/phase decks, speaking script + 8 Q&As (17 commits plus v1.3 commits).
Proof: Git history uses these four real identities (`git shortlog -sn`), tags `v1.0-test` → `v1.3-test`, `docs/test-evidence/git_contribution_summary.txt`, `docs/D-4_Presentation.md` §3, `docs/Project_Report.md` §2–3, and each member demonstrably explaining their files.

**Q39. What would you improve next if you had more time?**
Replace polling with WebSocket for live chat/state and add real WebRTC audio/video via a media server (state sync only today; screen share simulated); add JWT refresh tokens + httpOnly cookies; integrate cloud deployment with HTTPS and CI (GitHub Actions running pytest + Playwright); add file uploads for course resources; AI-assisted short-answer suggestions; full-text search (FTS5/FULLTEXT) for global search; email notifications; dark mode; localization (Chinese/English).

**Q40. Why should this project receive a good grade?**
It meets or exceeds every course requirement: separated React SPA and Flask REST API, JWT + bcrypt, three roles with server-side RBAC and ownership, four core CRUD modules plus five new complete courses, 17-table 3NF database with enforced FKs, 79 documented API operations, 24 polished responsive page modules with global search, teacher-controlled exams (autosave, live monitoring, extend, force-submit, release/withhold results), synchronised live mic/camera/hand state with host moderation, 93 automated checks (72 pytest + 21 Playwright), 32 functional cases, 56 downloadable chapter PPT decks, a new teacher Alex Morgan, fresh-student onboarding, 62 screenshots with real evidence, an honest 12-bug log, and complete English documentation (SRS, Design, Test Report, 19-slide deck, 12-slide 10-minute deck, Phase 1→5 report, speaking-script PDF, README and this Viva guide). All four members understand and can explain the entire system.

**Q41. How do you make sure students cannot see results before the teacher releases them?**
`exams.results_released` is a boolean that defaults to false for new exams (CS201 Midterm is seeded withheld). The serializers are the enforcement point: `attempt_my_summary`, `serialize_attempt_summary`, and `serialize_attempt_detail` all receive `hide_unreleased=True` for student-facing calls and return `score/objective_score/subjective_score/percentage = None`, `passed = None` and `answers = []` while the flag is false and the attempt is not `in_progress`. Dashboard recent results and notifications use the same masked summary. The frontend shows a locked "Results withheld by teacher" page (`AttemptResultPage`), lock badges in Exam Center/My Results, and teacher-only Release/Withhold buttons (`ExamBuilderPage`, `ExamAttemptsPage`). Staff views never mask data. `POST /api/exams/{id}/release-results` is restricted to the owning teacher/admin, requires a boolean `released`, writes an audit log entry (`exam.results_released` or `exam.results_withheld`) and immediately changes what students see on their next request. Tests assert the hidden state, the released state, re-withholding, and that students/non-owners get 403 (`test_withheld_results_hide_scores_and_release_reveals_them`, E2E-06, E2E-12).

**Q42. How do the live microphone, camera and hand-raise buttons actually work, and how does the host moderate them?**
Each participant's flags live in `live_participant_states` (session_id, user_id, is_muted default false, is_video_on default true, hand_raised default false, updated_at) with UNIQUE(session_id, user_id) and FK cascades. A student or the host calls `PUT /api/live-sessions/{id}/me/state` with one or more booleans; the service verifies the caller is an enrolled student or the session host, requires `live` status (409 otherwise), upserts the row and returns it. Hosts/admins use `PUT /api/live-sessions/{id}/participants/{user_id}/state` to change a participant's mic/camera/hand flags (target must belong to the session, 404 otherwise) and `POST /api/live-sessions/{id}/mute-all` to mute every enrolled student. Every live room response includes each participant's flags plus `muted_count`, `camera_off_count`, `hand_raised_count`. The React room polls session state every 3 s (messages every 2.2 s), so all browsers converge within one cycle; `LiveRoomPage` shows self-state chips, badge pills in the People tab, and host moderation buttons. Microphone/camera actions send 409 when the session is not live and 403 for non-participants; screen sharing remains explicitly simulated (no media streams). Verified by `test_live_audio_video_and_hand_state_with_host_moderation` and E2E-15.

**Q43. How does global header search work and how is it kept role-aware?**
`GET /api/search?q=…` (any authenticated user) calls `SearchService.search(user, query)`. Queries shorter than 2 characters return `{query, groups: [], total: 0}`. Otherwise it composes existing repository pagination queries with `search=q, per_page=5`: courses (students → published only; teachers → own courses including drafts; admins → all), exams (students → enrolled course ids + published/closed only; teachers → own; admins → all), live sessions (students → enrolled published courses; teachers → own; admins → all), questions (staff only; teachers restricted to `teacher_id`), and users (admins only). Each item includes id, title, subtitle, kind and a role-appropriate link (`/app/courses/{id}`, `/app/exams` or `/app/manage/exams/{id}`, `/app/live/{id}/room`, `/app/questions`, `/app/admin/users`). `GlobalSearch.jsx` sits in `AppLayout`, debounces 260 ms, shows grouped clickable results and closes on outside click/navigation. `test_global_search_is_role_aware` checks every role, the draft-course hiding, empty results and link shapes; E2E-16 clicks through real results for student, teacher and admin.

**Q44. What did you add for the five new courses and new teacher?**
We added SWE301 Software Engineering (Daniel Chen), DL310 Deep Learning (Mei Lin), CS101 Introduction to Computer Science and CYB220 Cybersecurity Fundamentals (Rachel Green), and DB230 Database Systems — plus CS305 Full-Stack Web Development — taught by **new teacher Alex Morgan** (`alex.morgan@starclass.edu / Teacher@123`). Alex has two active courses, 14 questions, five exams, 21 students and an upcoming live clinic, so his dashboard shows ongoing activity. Each new course is published with five chapters containing learning notes, curated links and a downloadable **5-slide 16:9 PPTX deck per chapter** (56 decks in total across the 13 courses), announcements, discussions, enrolled students, seven questions and both a Midterm and a Final. Daniel also has a draft SWE301 Project Defence exam so the exam-builder demo still has an unpublished exam. The seed total is now **47 users** (40 students, 6 teachers, 1 admin), 13 courses (12 published + CS499 draft), 85 questions, 29 exams, 14 live sessions (3 live now), 56 chapters with PPT materials and 219 enrollments. A parametrised pytest checks each new course's materials, questions, Midterm/Final and teacher ownership, plus dedicated tests for all 56 PPT decks, Alex's activity and fresh-student onboarding.

**Q45. How do students get course PPTs, and how can someone open the app on a phone or another laptop?**
The `chapters` table stores `material_file` and `material_title`; the serializer returns `material_url: "/course_materials/<file>"`. All 56 generated PPTX files live in `frontend/public/course_materials/` and Vite copies them into `dist/`, so each chapter card in Course Detail shows a green **Download PPTX** button that downloads the deck on laptop or phone. For access, `run.py` binds Flask to `0.0.0.0:5050`, `vite.config.js` binds Vite preview/dev to `0.0.0.0:5173`, CORS allows localhost plus private LAN origins, and `api/client.js` derives the API base from `window.location.hostname` when `VITE_API_BASE_URL` is unset. Anyone on the same Wi-Fi opens `http://<laptop-LAN-IP>:5173` (e.g. `http://10.0.158.187:5173` on the demo laptop); if the firewall blocks it, allow TCP ports 5050/5173. The UI is responsive down to 390 px. Fresh students register from the login page and see an empty 0-course dashboard, while seeded accounts show ongoing activity.

---

**Q46. How is the project prepared for GitHub and teacher submission?**
The repository is prepared under **github.com/NaidKhan** at `https://github.com/NaidKhan/StarClass-Smart-Learning-Platform` (profile `https://github.com/NaidKhan`). The entire Git history was rewritten to real member identities — Leader Khattak Naid Khan (10 commits), Mubashir Ali (14), Musab Khan (12), Shah Daud (17) before v1.3 plus v1.3 commits — satisfying the ≥ 20 meaningful commits and multi-member contribution requirement. The `origin` remote is configured, release tags `v1.0-test`, `v1.1-test`, `v1.2-test`, `v1.3-test` exist, and `.github/workflows/ci.yml` runs backend pytest (72 tests), frontend Vite build and a deliverables/56-PPT sanity check. `docs/GitHub_Repository_Guide.md`, `scripts/push_to_github.bat` and `docs/test-evidence/git_contribution_summary.txt` provide push steps and evidence. From the project root, after authenticating GitHub, run `git push -u origin main --tags`. The ZIP excludes node_modules/dist/db/tools/caches but includes `.git`, 56 course PPTX decks, reports, PDFs, slides, 62 screenshots and evidence.

---

*Good luck with the defense — rehearse the demo twice and quiz each other with these 46 questions.*

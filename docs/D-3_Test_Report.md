# Test Report (D-3)
## StarClass — Smart Learning Platform

| Field | Value |
|---|---|
| **Deliverable** | D-3 — Test Plan, Functional Cases, Unit/API/E2E Results & Bug Log |
| **Version tested** | v1.0-test (code freeze tag: `v1.0-test`) |
| **Test dates** | December 22–23, 2026 (final regression: December 23, 2026) |
| **Environment** | Windows 11 · Python 3.11.5 · Node.js 20.18.1 · Google Chrome 159 (Playwright headless) |
| **Application under test** | Backend `http://127.0.0.1:5050` · Frontend `http://127.0.0.1:5173` |
| **Team** | StudentID1 — Member A · StudentID2 — Member B *(placeholders)* |

---

## 1. Test Plan

### 1.1 Objectives
1. Verify that every functional requirement in D-1 is implemented and behaves as specified for all three roles (student, teacher, administrator).
2. Verify security boundaries: JWT protection, bcrypt password storage, RBAC (401 vs 403), ownership rules, hidden answer keys and blocked-account handling.
3. Verify abnormal/edge inputs: invalid registration data, duplicate records, out-of-window exam starts, resubmission, invalid grading values, missing short-answer grades, conflicting mutations after attempts exist, non-owner access.
4. Verify the full-stack integration (React SPA ↔ REST API ↔ SQLite) with real browser flows, including timed exam delivery, grading, live chat polling and CSV export.
5. Produce an honest bug log with severity, fix and regression status.

### 1.2 Scope

| In scope | Out of scope |
|---|---|
| Auth, profile, password, RBAC, admin user management | Real WebRTC audio/video streaming |
| Courses, chapters, announcements, discussions, enrollment | Cloud deployment/pipeline testing |
| Question bank CRUD + validation + usage guards | Payment/billing |
| Exam authoring, builder, publishing, timed delivery, auto-save, auto-submit UX | Native mobile apps |
| Auto-grading, manual grading, feedback, result visibility (`show_answers`) | Load/performance testing at production scale (only local response-time checks) |
| Live session lifecycle, chat, Q&A, polling, host controls | Email/SMS notifications |
| Dashboards, notifications, reports, CSV export, audit log | Penetration testing beyond the RBAC/security test cases below |

### 1.3 Test levels and tools

| Level | Tool | Scope | Count |
|---|---|---|---|
| **Unit tests** | pytest 9.0.2 | Pure functions: grading/normalisation, question serialisation, datetime/validators, bcrypt hashing, JWT encode/decode/expiry/tamper | **16** |
| **API / integration tests** | pytest + Flask test client | All REST modules against a fresh seeded in-memory SQLite database per test (`PRAGMA foreign_keys=ON`) | **41** |
| **End-to-end UI tests** | Playwright 1.65.3 + Chrome 159 | Real browser flows across all three roles, two-browser real-time chat, downloads, guards | **17** |
| **Functional test cases** | Manual + automated evidence | 26 documented cases (six-field template) covering normal and abnormal paths for both roles | **26** |
| **API exploration** | Swagger UI (`/api/docs/`), Postman collection (69 requests) | Contract documentation and manual "try it out" checks | 70 ops documented |
| **Automated total** | — | 57 pytest tests + 17 Playwright tests | **74 automated checks** |

### 1.4 Environment and test data

- **Fresh seed database** before test runs: 45 accounts (40 students, 4 teachers, 1 admin), 8 courses (7 published + 1 draft), 50 questions, 10 exams, 9 live sessions, 49 seeded attempts, 13 announcements, 12 discussions with replies, audit logs. All exam/live dates are generated relative to the seeding time so windows are always open/upcoming/ended as intended.
- Demo accounts: `student@starclass.edu / Student@123`, `teacher@starclass.edu / Teacher@123`, `mei.lin@starclass.edu / Teacher@123`, `sophia.bennett@starclass.edu / Teacher@123`, `admin@starclass.edu / Admin@12345`. Student numbers `SC2026001`–`SC2026040`.
- Each pytest test gets a **new in-memory database** (`sqlite:///:memory:`, bcrypt cost 4 for speed) so tests are independent and order-insensitive.
- E2E tests run against the real SQLite file on a fresh seed and reset afterwards.

### 1.5 Entry / exit criteria

| Stage | Entry criteria | Exit criteria |
|---|---|---|
| Unit & API | Backend code and seed data complete | 100 % of pytest tests pass; no critical defects open |
| E2E | Backend 5050 + frontend 5173 running on a fresh seed | All planned E2E flows pass; screenshots captured |
| Code freeze | All Critical/Major bugs fixed; regression suite green; docs updated | Tag `v1.0-test`; no new features after freeze |

### 1.6 Roles and responsibilities
- **Member A (Backend/Database):** authored pytest unit/API tests, reviewed security boundaries, performed API exploration with Swagger.
- **Member B (Frontend/UX):** authored Playwright E2E scripts, captured the evidence screenshots, performed responsive and accessibility sanity checks.
- **Both members:** cross-tested each other's modules and ran the final regression together.

---

## 2. Test Results Summary

| Test type | Planned | Executed | Passed | Failed | Pass rate |
|---|---|---|---|---|---|
| Unit tests (pytest) | 16 | 16 | 16 | 0 | 100 % |
| API / integration tests (pytest) | 41 | 41 | 41 | 0 | 100 % |
| **pytest total** | **57** | **57** | **57** | **0** | **100 %** |
| End-to-end UI tests (Playwright) | 17 | 17 | 17 | 0 | 100 % |
| Documented functional cases (F-01…F-26) | 26 | 26 | 26 | 0 | 100 % |
| **Automated checks total** | **74** | **74** | **74** | **0** | **100 %** |

- Final pytest run: `57 passed in 18.89s` — full log: [`test-evidence/pytest_results.txt`](test-evidence/pytest_results.txt).
- Final E2E run: `17/17 passed (100.0%)` — machine-readable results: [`test-evidence/e2e_results.json`](test-evidence/e2e_results.json), summary: [`test-evidence/e2e_results.txt`](test-evidence/e2e_results.txt), CSV download evidence: `test-evidence/course_report_export.csv`.
- Frontend production build succeeded (Vite 5.4.21); Swagger UI rendered all 70 operations; 50 PNG screenshots were captured from the running system (see §8).

> **Honest note:** failures *were* found during development (see the bug log in §5). The table above reports the **final regression after all fixes**, not the first exploratory run. All failed cases were fixed, re-tested and verified before the code freeze.

---

## 3. Functional Test Cases (26 cases)

The six-field template required by the course is used: **Case ID, Preconditions, Steps, Expected Result, Actual Result (evidence/date), Pass/Fail**; the linked requirement is included in the last column. All cases were executed on **2026-12-23** against v1.0-test. "Pytest" refers to the test files listed in §4; "E2E" refers to `scripts/e2e_evidence.py`; "Screenshot" refers to `docs/screenshots/`.

| ID | Preconditions | Steps | Expected Result | Actual Result (evidence, 2026-12-23) | Result | Req. |
|---|---|---|---|---|---|---|
| **F-01** | Visitor, no account | Open `/register`, choose Student, fill valid name/email/student no/password, submit | 201; account stored with bcrypt hash; JWT returned; redirected to empty dashboard | 201 + dashboard shown; `test_api_auth.py::test_register_creates_hashed_account...` PASS; E2E-01 PASS | **Pass** | FR-AUTH-01/03 |
| **F-02** | Existing email `student@starclass.edu` | Register again with same email | 409 with clear message; no duplicate row | 409; `test_register_validation_and_duplicate_email` PASS | **Pass** | FR-AUTH-02 |
| **F-03** | Visitor | Register with invalid email, password `short`, or role `admin` | 400 for each invalid request | 400 for all three; same pytest test PASS | **Pass** | FR-AUTH-01/02 |
| **F-04** | Student account exists | Login with wrong password, then correct password; reload dashboard | Wrong → 401 generic message; correct → 200 + JWT; session survives reload | 401/200 verified; E2E-02 PASS; `test_login_success_and_failure`, `test_me_requires_valid_bearer_token` PASS | **Pass** | FR-AUTH-04/05/06 |
| **F-05** | No token | Call protected endpoints (`/api/courses`, `/api/exams`, `/api/admin/users`, …) without/with invalid token | 401; error code 40101; no data leaked | 401 for all; `test_unauthenticated_requests_return_401`, `test_me_requires_valid_bearer_token` PASS | **Pass** | FR-AUTH-06, NFR-SEC-02 |
| **F-06** | Logged in as student | Call teacher/admin APIs and open `/app/admin/users` in the browser | 403 on APIs; browser redirects to `/app/forbidden` | 403 (code 40301) on APIs; E2E-16 PASS; screenshot `18_forbidden_403.png` | **Pass** | RBAC, FR-ADM |
| **F-07** | Admin blocks a student account | Block via admin UI/API; blocked user tries login and an old JWT | Login → 403; `/auth/me` with old token → 403 | 403 both; `test_blocked_user_cannot_login_or_use_token` PASS; E2E-13 block step PASS | **Pass** | FR-AUTH-05, FR-ADM-02 |
| **F-08** | Logged in as student (Elena), not enrolled in AI220 | Catalog → search/filter → Enroll in AI220 → open My Courses | 201; button becomes Enrolled; course appears in My Courses | 201; E2E-03 PASS; `test_course_detail_and_enrollment_flow` PASS; screenshot `05_course_catalog.png` | **Pass** | FR-CRS-01/04 |
| **F-09** | Enrolled student | Repeat enroll; then Leave course from detail page + confirmation | Duplicate → 409; leave → 200; Enroll button returns; second leave → 404 | 201 → duplicate 409; leave 200; E2E-03 PASS; `test_course_detail_and_enrollment_flow` PASS | **Pass** | FR-CRS-04 |
| **F-10** | Logged in as teacher | Create course (draft/published), add chapter + announcement, then delete course | 201 course; 201 chapter; 201 announcement; delete 200; removed from table | E2E-08 PASS (201/201/200); `test_teacher_course_crud_and_validation`, `test_chapters_and_announcements_crud` PASS; screenshots `22_course_modal.png`, `23_manage_course.png` | **Pass** | FR-CRS-03/07/08 |
| **F-11** | Teacher question bank | Create single-choice (1 correct), update to multiple-choice; submit invalid single-choice with 2 correct | Valid create/update 201/200; invalid → 400; answer key derived correctly (`B`, `A,B,C`) | Create 201, update 200, invalid 400; E2E-07 PASS; `test_question_create_update_and_delete`, `test_question_validation_errors` PASS; screenshot `25_question_drawer.png` | **Pass** | FR-QB-01..06 |
| **F-12** | Question "binary search" already used in exam | Try DELETE and try changing its type; then edit stem with same type | DELETE → 409; type change → 409; stem edit with same type → 200 | 409 / 409 / 200; `test_used_question_is_protected_but_editable` PASS | **Pass** | FR-QB-07 |
| **F-13** | Teacher CS201 | Create exam (draft), add CS201 question *(wrong-course question → 400; duplicate → 409)*, set points; publish; try publish without questions | 201; wrong course 400; duplicate 409; points updated; publish 200; empty exam publish 400 | All verified; E2E-09 PASS; `test_exam_authoring_lifecycle`, `test_cannot_publish_exam_with_past_window` PASS; screenshot `27_exam_builder.png` | **Pass** | FR-EXM-01..06 |
| **F-14** | Student enrolled in MA110 (upcoming) / Arjun enrolled in DS210 (closed quiz) | Start an upcoming exam, then a closed exam | 409 "not started yet" / 409 "has ended"; no attempt created | 409 with both messages; `test_student_cannot_start_exam_outside_its_window_or_enrollment` PASS | **Pass** | FR-EXM-08 |
| **F-15** | Elena (not enrolled in CS305) | Try to view and start the CS305 HTTP test | 403 on both; exam not disclosed | 403 on both; same pytest test PASS; `test_unenrolled_student_is_blocked_from_exams_live_and_discussions` PASS | **Pass** | FR-EXM-07, NFR-SEC-03 |
| **F-16** | Fresh seeded student attempt | Start CS201 Midterm; inspect payload; start again | 200; 7 questions; no `correct_answer`/`is_correct`; second start returns the same attempt id | Verified; E2E-06 PASS; `test_exam_delivery_submission_and_manual_grading` PASS | **Pass** | FR-EXM-09/10 |
| **F-17** | CS201 Midterm in progress | Answer 7/7 questions correctly in the UI; review submit modal (7 answered, 0 unanswered); Submit now | Modal summary shown; POST submit 200; objective 35/45; 77.8 %; status pending review; redirect to result page; short answer not yet counted | 7/7 answered; 35/45 (77.8 %); pending result page; E2E-06 PASS; screenshots `12_exam_taking.png`, `13_exam_submit_modal.png`, `11_result_pending.png` | **Pass** | FR-EXM-11..16, 21 |
| **F-18** | Attempt already submitted | Submit same exam again | 409 "already submitted"; stored answers unchanged | 409; `test_exam_delivery_submission_and_manual_grading` PASS | **Pass** | FR-EXM-09/14 |
| **F-19** | Pending attempt (short answer 10 pts) | Teacher opens grading drawer: grade invalid (99 pts) → 400; grade objective answer → 400; submit valid 9 pts + feedback; re-read attempt | Invalid rejected; valid 200; status graded; score 44/45 (97.8 %), passed true; feedback stored; objective 35 + short 9 | 400/400/200; score 44/45; E2E-10 (45/45 when 10 pts) PASS; `test_exam_delivery_submission_and_manual_grading` PASS; screenshots `28_exam_attempts.png`, `29_grade_drawer.png` | **Pass** | FR-EXM-17..20 |
| **F-20** | BUS150 exam has `show_answers=false`; student Omar has no attempt | Omar takes quiz; Sophia (owner) grades short answer; Omar re-opens result; Daniel (non-owner) tries to view/grade | Result hides `correct_answer`/`is_correct` even after grading; feedback shown; non-owner gets 403 | Hidden fields `null`; score 38/40; feedback visible; 403 for Daniel; `test_hidden_answer_key_and_non_owner_teacher_access` PASS | **Pass** | FR-EXM-20, NFR-SEC-03 |
| **F-21** | CS201 live session is live; student Elena + host Daniel in separate browsers | Student sends chat; host receives without reload; host posts Q&A answer; student receives without reload | Student POST 201; host sees message within polling interval (~2.2 s); host answer POST 201; student sees answer within ~2.2 s | E2E-11 PASS (both directions); `test_live_session_lifecycle_and_realtime_chat` PASS; screenshots `15_live_room_student.png`, `31_live_room_host.png` | **Pass** | FR-LIVE-04..07 |
| **F-22** | Scheduled live session; non-host student; unenrolled student | Host starts (waiting → live stage), then ends; non-host tries `answer`/start/end; unenrolled student opens live room | Start 200 live; end 200 ended + read-only; forbidden actions 403; unenrolled 403 | E2E-12 PASS; `test_live_session_access_for_unenrolled_student`, `test_student_cannot_modify_live_session`, lifecycle test PASS; screenshot `32_live_room_waiting_host.png` | **Pass** | FR-LIVE-02/03/04 |
| **F-23** | Admin logged in | Create user → duplicate 409 → block → unblock → reset password/role → delete; try to block/demote/delete self; try to delete teacher with courses | CRUD works; duplicate 409; self-protection 400; teacher with courses 409 | E2E-13 PASS; `test_admin_user_management_full_lifecycle`, `test_admin_protects_self_last_admin_and_teachers_with_courses` PASS; screenshots `41_admin_users.png`, `42_admin_user_modal.png` | **Pass** | FR-ADM-01..04 |
| **F-24** | Admin | Open Reports, load overview, export CSV, request audit logs | 200; summary 45 users/8 courses; top students sorted; CSV has 9 lines incl. header and CS201; audit list non-empty | E2E-14 PASS (download 9 rows, headers, CS201); `test_admin_reports_and_audit_logs` PASS; screenshot `43_admin_reports.png`; file `test-evidence/course_report_export.csv` | **Pass** | FR-ADM-05/06 |
| **F-25** | Logged in as each role | Load Dashboards and Notifications; student filters notifications and updates bio; reload profile | 200 dashboards with role-specific stats; notifications non-empty role-aware; bio persists after reload | Pytest dashboard/notification tests PASS; E2E-15 PASS; screenshots `04_student_dashboard.png`, `20_teacher_dashboard.png`, `40_admin_dashboard.png`, `16_notifications_student.png`, `17_profile.png` | **Pass** | FR-DASH-01..04, FR-AUTH-08 |
| **F-26** | Backend and frontend running | Open Swagger UI `/api/docs/`; open API `/api/openapi.json`; build frontend | Swagger renders 70 operations; spec is valid OpenAPI 3.0.3; build succeeds | E2E-17 PASS (70 `.opblock`s); spec `paths=48`, 70 operations; screenshot `45_swagger_docs.png` | **Pass** | FR-SYS-01..04 |

**Functional case result: 26 / 26 Passed (100 %), 0 Failed, 0 Blocked.**

---

## 4. Automated Test Results

### 4.1 Unit tests (16/16 passed)

| Test file | Tests | What is verified | Result |
|---|---|---|---|
| `tests/test_unit_grading.py` | 10 | ISO-8601 `Z`/offset parsing → naive UTC; invalid date → ApiError 400; true/false variants (`true`, `YES`, `0`, invalid); choice key normalisation/dedup/sorting; single-choice grading & canonical answer; multiple-choice all-or-nothing (subset/superset fail); true/false grading; short answer returns `None` (manual) and strips whitespace; public question dict strips answer keys. | **10/10 Pass** |
| `tests/test_unit_security.py` | 6 | bcrypt hashes are unique per call, start with `$2`, never contain plaintext; verification accepts correct password and rejects wrong/malformed hashes; JWT claims contain `sub`, `role`, expiry and no password fields; expired token → 401 code 40102; tampered signature → 401; RBAC decorator rejects unauthenticated requests. | **6/6 Pass** |

### 4.2 API / integration tests (41/41 passed)

| Test file | Tests | Coverage summary | Result |
|---|---|---|---|
| `tests/test_api_auth.py` | 7 | Register (201, hashed, token), validation/duplicate, login success/failure, `/auth/me` token checks, profile update & password change, blocked account login/token, logout auth. | **7/7 Pass** |
| `tests/test_api_rbac.py` | 6 | Unauthenticated 401 across modules; student blocked from teacher/admin routes; teacher blocked from admin routes; cross-teacher ownership 403; draft course access; unenrolled student blocked from exams/live/discussions. | **6/6 Pass** |
| `tests/test_api_courses.py` | 6 | Role-aware catalog, search & category filter; detail and enroll/un-enroll flow + progress; teacher course CRUD + validation + admin teacher assignment; chapters & announcements CRUD; discussions/replies permissions; unpublished course enrollment. | **6/6 Pass** |
| `tests/test_api_questions.py` | 5 | Listing/filters/search/ownership; create-update-delete with answer derivation; validation matrix (two correct single, none correct multiple, 1 option, duplicate keys, bad true/false, blank stem, wrong course); true/false & short answer creation; used-question protection & safe edit. | **5/5 Pass** |
| `tests/test_api_exams.py` | 5 | Full exam authoring lifecycle; past-window/schedule validation; student delivery + payload secrecy + resume + submission + analytics + manual grading + lock after attempts + role checks; out-of-window/closed/enrollment start rules; hidden answer key & non-owner teacher isolation. | **5/5 Pass** |
| `tests/test_api_live_admin.py` | 6 | Live lifecycle + chat/Q&A + polling `after_id` + host-only answer + ended read-only + delete rules; unenrolled/outsider access; admin user CRUD/block/unblock/reset/delete; self/last-admin/teacher-with-courses protection; reports/audit logs; student cannot manage live. | **6/6 Pass** |
| `tests/test_api_dashboard.py` | 6 | Public overview & health; student/teacher/admin dashboards against seeded counts; role-aware notifications; `/api/meta` role behaviour. | **6/6 Pass** |

Full verbose output with every test name: `docs/test-evidence/pytest_results.txt` (57 passed in 18.89 s).

### 4.3 End-to-end UI tests (17/17 passed)

Executed by `scripts/e2e_evidence.py` on Chrome 159 (Playwright headless), 1440×900. Machine-readable log: `docs/test-evidence/e2e_results.json`.

| ID | Flow verified | Result | Actual evidence |
|---|---|---|---|
| E2E-01 | Register new student → empty dashboard | Pass | HTTP 201, dashboard greeting, empty-state message |
| E2E-02 | Login + restore session after reload | Pass | Elena dashboard persists after full reload |
| E2E-03 | Student enrolls in AI220 then leaves from detail page | Pass | POST 201, visible in My Courses, DELETE 200, Enroll button returns |
| E2E-04 | Course detail tabs for CS201 | Pass | 6 chapters, 3 announcements, 2 exams, 2 live sessions, 4+ discussions |
| E2E-05 | Create discussion, reply, delete discussion | Pass | POST 201, reply visible, DELETE 200, removed |
| E2E-06 | Timed exam: answer 7/7, submit, pending result | Pass | 200, objective 35/45 = 77.8 %, result pending review |
| E2E-07 | Teacher creates and deletes a question | Pass | 201 with answer key A, deleted 200, row removed |
| E2E-08 | Teacher creates course, adds chapter, deletes course | Pass | 201 / 201 / 200, table updated |
| E2E-09 | Teacher creates exam, adds question, publishes, closes, deletes | Pass | 201 / 201 / 200 / 200 / 200, Published status observed |
| E2E-10 | Teacher grades a pending attempt in drawer | Pass | PUT 200, status Graded, 45/45 (100 %) |
| E2E-11 | Student ↔ host live chat and Q&A across two browser contexts | Pass | Both messages delivered via polling without reload |
| E2E-12 | Host starts scheduled session and ends it | Pass | Waiting room → live stage → ended summary |
| E2E-13 | Admin creates, blocks, deletes a user | Pass | 201, row shows Blocked, DELETE 200, row removed |
| E2E-14 | Admin exports course report CSV | Pass | `starclass-course-report-2026-12-23.csv`, 9 rows, contains CS201 |
| E2E-15 | Notifications filter + profile bio persists | Pass | Timed-live filter works; bio saved (PUT 200) and shown after reload |
| E2E-16 | Student opening admin URL is redirected | Pass | Redirect to `/app/forbidden` with 403 page |
| E2E-17 | Swagger UI renders contract | Pass | 70 operation blocks, OpenAPI 3.0.3 |

---

## 5. Bug Report Log

All defects found during development, API testing and exploratory browser sessions are recorded below. **No Critical or Major bug remains open at code freeze.**

| Bug ID | Title | Steps to reproduce | Expected | Actual (before fix) | Severity | Root cause & fix | Linked case | Status |
|---|---|---|---|---|---|---|---|---|
| **BUG-001** | Seeded attempts all scored 0 | Run seed, open Exam 2 attempts | Scores reflect seeded correct answers (e.g. 25/25) | Every objective answer marked wrong; scores 0 | **Major** | Seed passed string keys (`cs201_q1`) while grader compared integer question IDs. Added `_QUESTION_INDEX` resolution; verified 25/25, 45/45, etc. | F-17, F-19 | **Fixed / Verified** |
| **BUG-002** | Updating a question's options returned 409 | `PUT /api/questions/{id}` with new options | 200 with replaced options | 409 `UNIQUE constraint failed: question_options.question_id, option_key` | **Major** | SQLAlchemy inserted new option rows before deleting old ones. `_apply_payload` now clears options and flushes before appending new ones. | F-11 | **Fixed / Verified** |
| **BUG-003** | Admin reports page returned 500 | Open `/app/admin/reports` (`GET /api/admin/reports`) | 200 with report data | 500 `type object 'Exam' has no attribute 'score'` | **Major** | Top-students aggregate referenced `Exam.score` instead of `ExamAttempt.score`, and raw scores ignored different totals. Rewrote ranking in Python as normalised average percentage. | F-24 | **Fixed / Verified** |
| **BUG-004** | `my_attempt` key missing for unattempted exams | Student `GET /api/exams`, inspect an exam with no attempt | `my_attempt: null` consistently | Key omitted, inconsistent API shape | **Major (contract)** | `serialize_exam_summary` only added the key when an attempt existed. Always emit `my_attempt` (summary or null). | F-16 | **Fixed / Verified** |
| **BUG-005** | Avatar initials clipped/misaligned | View course cards, instructor card, attempts table | Centred white initials in coloured circle | Letters cut off at the circle edge | **Minor (UI)** | Broad descendant `span` rules (e.g. `.course-card-teacher span`) overrode `.avatar-badge` flex centring/colour. Added explicit `!important` layout/colour rules on `.avatar-badge`. | Screenshots 05, 29 | **Fixed / Verified** |
| **BUG-006** | Actions column clipped on Manage Exams / Manage Live at 1440 px | Open `/app/manage/exams` or `/app/manage/live` | All action buttons visible without horizontal scrolling | Rightmost action buttons cut off; horizontal scroll needed | **Minor (UI)** | Wide text buttons in 330 px action column plus wide columns overflowed the 1118 px content area. Converted row actions to compact icon buttons with tooltips, badges for pending counts, and rebalanced column widths. | F-13, F-21 | **Fixed / Verified** |
| **BUG-007** | Modal hint text broke into odd columns | Open New Exam / Schedule Session modal | Icon followed by one readable paragraph | Text fragments wrapped individually around `<strong>` | **Minor (UI)** | `display:flex` on `.modal-hint` treated each text node as a flex item. Wrapped the copy in a single `<span>`. | F-13 | **Fixed / Verified** |
| **BUG-008** | Swagger UI could not render definition | Open `/api/docs/` | Interactive Swagger documentation | "Unable to render this definition: swagger and openapi fields cannot be present…" | **Major (tooling)** | Flasgger merged its Swagger 2.0 default template (`swagger: "2.0"`, `definitions`) with our OpenAPI 3.0.3 file. Added an `after_request` hook that strips `swagger`, `definitions`, `basePath`, `host` from `/api/openapi.json`. | F-26 / E2E-17 | **Fixed / Verified** |
| **BUG-009** | Backend port 5000 conflict | Start backend on default port | API reachable at `:5000` | Another pre-existing local service answered requests; intermittent wrong responses | **Minor (environment)** | Pre-existing local application bound to port 5000 on the dev machine. Switched StarClass default API port to **5050** (run.py, Axios base URL, `.env.example`, docs, scripts) and documented it. | Health check, all E2E | **Fixed / Verified** |
| **BUG-010** | Closed exam returned generic "not available" message | Student starts a closed exam | Message explains the exam has ended | 409 "This exam is not currently available." | **Minor** | Status check ran before time/closed explanation. Added explicit check: closed exam → 409 "This exam has ended." | F-14 | **Fixed / Verified** |

**Severity summary:** Critical 0 · Major 5 (all fixed) · Minor 5 (all fixed) · Open Critical/Major 0.

---

## 6. Requirements Coverage Check

| Requirement area | Covered by functional cases | Automated tests |
|---|---|---|
| Auth & accounts (FR-AUTH) | F-01…F-07, F-25 | `test_api_auth.py` (7), `test_unit_security.py` (6), E2E-01/02/16 |
| Courses & enrollment (FR-CRS) | F-08…F-10 | `test_api_courses.py` (6), `test_api_rbac.py`, E2E-03/04/08 |
| Question bank (FR-QB) | F-11, F-12 | `test_api_questions.py` (5), `test_unit_grading.py` (10), E2E-07 |
| Exams, grading & results (FR-EXM) | F-13…F-20 | `test_api_exams.py` (5), `test_unit_grading.py`, E2E-06/09/10 |
| Live sessions (FR-LIVE) | F-21, F-22 | `test_api_live_admin.py` (live tests), E2E-11/12 |
| Admin (FR-ADM) | F-23, F-24 | `test_api_live_admin.py` (4 admin tests), `test_api_rbac.py`, E2E-13/14 |
| Dashboards & notifications (FR-DASH) | F-25 | `test_api_dashboard.py` (6), E2E-15 |
| System/docs (FR-SYS) | F-26 | Swagger check, E2E-17 |

All Must-have functional requirements and all non-functional requirements in D-1 are covered by at least one functional case and one automated check.

---

## 7. Regression & Code Freeze

### 7.1 Regression strategy
After every bug fix, the affected test file plus related API/E2E cases were re-run. After the final changes (BUG-008/009/010 and UI width fixes), the complete suite was executed again:

1. `python -m pytest -o addopts="" -v` → **57 passed in 18.89 s**.
2. `npm run build` → **Vite production build succeeded** (bundle emitted to `frontend/dist/`).
3. `python scripts/e2e_evidence.py` on a fresh seed → **17/17 passed**.
4. `python scripts/capture_screenshots.py` → final gallery regenerated on a fresh seed.
5. Demo database reset with `python -m starclass.seed --reset` so the delivered workspace starts from clean demonstration data.

### 7.2 Freeze checklist

| Item | Status |
|---|---|
| All Critical / Major bugs closed and verified | ✅ (BUG-001…004, 008 fixed; 0 open) |
| All 57 pytest tests green | ✅ |
| All 17 E2E flows green | ✅ |
| Functional cases 26/26 passed with actual results and evidence | ✅ |
| README, SRS, Design and Test Report updated | ✅ |
| Swagger UI and Postman collection available | ✅ |
| Frontend production build succeeds | ✅ |
| Git commit history ≥ 20 commits, both members, meaningful messages; tag `v1.0-test` | ✅ (see README for placeholder author note) |
| No new features after freeze | ✅ |

---

## 8. Evidence Index

| Evidence | Path |
|---|---|
| Full pytest verbose output (57 tests) | `docs/test-evidence/pytest_results.txt` |
| E2E results (JSON + readable) | `docs/test-evidence/e2e_results.json`, `docs/test-evidence/e2e_results.txt` |
| CSV exported by E2E test | `docs/test-evidence/course_report_export.csv` |
| Test source code | `backend/tests/` (8 files), `scripts/e2e_evidence.py` |
| Screenshot gallery (50 images) | `docs/screenshots/` — see README §Screenshots |
| Swagger UI evidence | `docs/screenshots/45_swagger_docs.png` |
| Postman collection & environment | `docs/api/StarClass.postman_collection.json`, `docs/api/StarClass.postman_environment.json` |
| OpenAPI contract | `backend/starclass/openapi.yaml` |

*End of D-3 Test Report — StarClass v1.0-test.*

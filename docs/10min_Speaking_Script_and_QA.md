# 10-Minute Representation Guide
## StarClass — Speaking Script, Demo Logins & 8 Classmate Questions

| Field | Value |
|---|---|
| **Used with** | `docs/10min_Representation.pptx` (12 slides, 16:9, speaker notes on every slide) |
| **Extra phase deck** | `docs/Project_Phase_Report.pptx` (Phase 1 → Phase 5 report, 12 slides) |
| **Time limit** | 10 minutes presentation + Q&A |
| **Version** | 1.2 (December 2026) |
| **Team** | StudentID1 — Member A (Backend, DB, Testing) · StudentID2 — Member B (Frontend, UX, Documentation) *(replace placeholders)* |

> **How to use this guide:** open the 12-slide `10min_Representation.pptx`, start a phone timer, and speak with the slide changes listed below. Do not read every bullet — the **bold lines** are the one-sentence core of each slide. Practise once alone and twice together before class.

---

## 1. Before you present — 3-minute checklist

1. **Start the app on your laptop**
   ```bat
   cd backend
   python run.py
   ```
   In a second terminal:
   ```bat
   cd frontend
   npm run preview
   ```
   (or double-click `scripts\start_all.bat`).
2. **Open these tabs**
   - App: `http://127.0.0.1:5173`
   - Swagger UI: `http://127.0.0.1:5050/api/docs/`
   - `docs/pdf/10min_Speaking_Script_and_QA.pdf` (this script on your phone/printout)
3. **Open from a phone / another laptop (same Wi-Fi)**
   - Find your laptop's Wi-Fi IPv4 address: open Command Prompt and run `ipconfig` → look at **Wireless LAN adapter Wi-Fi → IPv4 Address** (on the demo laptop it is `10.0.158.187`).
   - On the phone/laptop browser open: **`http://<YOUR-LAPTOP-IP>:5173`** — for example `http://10.0.158.187:5173`.
   - The React app automatically calls the API at `http://<same-IP>:5050/api`; both servers listen on all network interfaces.
   - If the page does not load on another device: make sure both devices are on the same Wi-Fi, and allow Python + Node through Windows Defender Firewall when prompted (or run this once in an **Administrator** terminal:
     `netsh advfirewall firewall add rule name="StarClass Demo" dir=in action=allow protocol=TCP localport=5050,5173`).
   - The IP may change when you switch Wi-Fi; always check `ipconfig` again.
4. **Demo accounts (all seeded with ongoing activity)**
   - Admin: `admin@starclass.edu` / `Admin@12345`
   - **New teacher — Alex Morgan**: `alex.morgan@starclass.edu` / `Teacher@123` (teaches **CS305 Full-Stack Web Development** and **DB230 Database Systems**, 21 students, 14 questions, 5 exams, upcoming live clinic)
   - Teacher — Daniel Chen: `teacher@starclass.edu` / `Teacher@123` (CS201, SWE301, CS499 draft)
   - Other teachers: `mei.lin@starclass.edu` (DL310, DS210, AI220), `james.wilson@starclass.edu` (MA110), `sophia.bennett@starclass.edu` (LANG101, BUS150), `rachel.green@starclass.edu` (CS101, CYB220) — all with `Teacher@123`
   - Active student — Elena Petrova: `student@starclass.edu` / `Student@123` (7 courses, results, live sessions)
   - More students (all `Student@123`): `liam.zhang@student.starclass.edu` (Liam Zhang), `aisha.khan@student.starclass.edu` (Aisha Khan), `noah.williams@student.starclass.edu` (Noah Williams), `sofia.garcia@student.starclass.edu` (Sofia Garcia), `arjun.patel@student.starclass.edu` (Arjun Patel), `chloe.martin@student.starclass.edu` (Chloe Martin), `kenji.tanaka@student.starclass.edu` (Kenji Tanaka)
   - **Fresh student:** register a new account from `/register` → the dashboard is intentionally empty (0 courses, 0 exams) to show clean onboarding.
   - Login page also has one-click demo buttons: **Student**, **Teacher**, **New Teacher · Alex**, **Administrator**.

---

## 2. 10-minute speaking script (slide by slide)

> Total = 10:00. Times are cumulative. Each slide of `10min_Representation.pptx` includes these notes in the PowerPoint speaker notes box.

### Slide 1 — Title (0:00 – 0:30)
**Say:** "Good morning everyone. We are Team StudentID1 and StudentID2. Our project is **StarClass**, a smart learning platform inspired by Chaoxing. It brings courses, study materials, timed exams, live classrooms and administration into one role-based web app for students, teachers and administrators."

**Action:** stand at the title slide; smile; point to the live URL line if presenting on screen.

### Slide 2 — Problem & solution (0:30 – 1:20)
**Say:** "Today learning tools are fragmented. Students juggle materials, deadlines and quizzes across chat groups and separate apps. Teachers rebuild quizzes by hand and lack control during live exams. Administrators have no single, auditable view. **Our solution is one role-based platform with three focused workspaces.** It includes 13 courses with materials and PPT decks, question banks, timed exams and live classrooms. Our standout features are **teacher-controlled exams**, **real synchronised live classroom state**, and **global role-aware search**."

### Slide 3 — Project at a glance (1:20 – 2:00)
**Say:** "By the numbers: **13 courses** — 12 published, including five complete new courses. **47 seeded accounts** — 40 students, six teachers and one admin. **85 questions and 29 exams** — every published course has a Midterm and a Final. **56 downloadable chapter PPT decks**. The system has **17 database tables**, **79 documented API operations**, **72 pytest tests**, **21 Playwright browser flows**, **32 functional cases**, and 12 real bugs found and fixed. All deliverables D-1 to D-5 are in the submission."

### Slide 4 — Architecture (2:00 – 2:50)
**Say:** "We follow the three-tier architecture. **Presentation:** a React 18 single-page app with Ant Design, Axios and Recharts. **Business logic:** a Flask REST API in controllers, services and repositories, with validation, ownership checks and workflows. **Data access:** SQLAlchemy ORM over SQLite, with MySQL 8 DDL also included. Every protected request carries a JWT token and returns a unified JSON envelope. All 79 operations are documented in a self-hosted Swagger UI."

### Slide 5 — Database design (2:50 – 3:30)
**Say:** "The database has **17 related tables in third normal form**. For example, question options are rows instead of repeating columns; enrollment resolves students and courses; exam questions store per-exam points and order. Three release-1.2 additions matter: **`exams.results_released`** gates result visibility, **`live_participant_states`** stores microphone, camera and hand-raise flags per user and session, and **chapters store PPT material files**. Foreign keys are enforced."

### Slide 6 — Student experience & five new courses (3:30 – 4:40)
**Say:** "For students, every chapter now has written notes, curated links and a **downloadable PowerPoint deck** — 56 chapter decks in total. The catalog has **12 published courses**, including five new ones: Software Engineering, Deep Learning, Introduction to Computer Science, Database Systems and Cybersecurity Fundamentals. Each has chapters, 7 questions, a Midterm and a Final. Seeded student Elena has **7 courses** with results and live sessions; a newly registered student starts with a **clean empty dashboard**. That separation makes the ongoing activity clear."

**Action (if you have the app open in a tab):** click **Course Catalog** → open **SWE301 Software Engineering** → **Chapters** → point at the green **Download PPTX** button.

### Slide 7 — Teacher-controlled exams (4:40 – 5:50)
**Say:** "Our assessment feature is genuinely **teacher-controlled**. While a student works, answers **autosave to the server** every second. The teacher's attempts page refreshes every six seconds and lists in-progress attempts first with progress, deadline and last activity. The teacher can **extend by five minutes** or **force-submit** from the autosaved answers. Results are **withheld by default**: the student sees a locked page confirming the submission, and only sees scores, answers and feedback after the teacher clicks **Release results**. That action is written to the audit log."

**Action (optional live demo, 20 s):** log in as `teacher@starclass.edu` / `Teacher@123` → **Exams & Grading** → open **Midterm Exam: Data Structures & Algorithms** (attempts page) → point to the **withheld strip**, the in-progress row, **+5 min / Force submit** and **Release results**.

### Slide 8 — Live classroom (5:50 – 6:50)
**Say:** "In the live classroom, chat and Q&A poll every 2.2 seconds. In release 1.2, **microphone, camera and raise-hand buttons really work**: each click saves state in `live_participant_states`, and every browser converges within three seconds. The host sees **Muted, Camera off and Hand raised badges** in the People tab and can mute or disable any student's camera, or click **Mute all**. Students can unmute themselves again. Screen sharing remains clearly labelled as simulated because we did not add a paid WebRTC media server."

**Action (optional, 20 s):** open `/app/live/10/room` in two windows as student and Daniel; toggle Mute/Camera/Raise hand and open the host People tab.

### Slide 9 — Global search & admin (6:50 – 7:35)
**Say:** "The header search is **role-aware and enforced on the server**. A student only sees published courses plus exams and live sessions from enrolled courses. A teacher also sees their own question bank. An administrator also gets the user directory — for example finding new teacher Rachel Green. Drafts and staff data never leak to students. Administrators also get full oversight, reports, a 14-row CSV export and an audit trail of release, extend, force-submit, live moderation and grading."

**Action (optional, 15 s):** type **Agile** in the header search as student; then log in as admin and search **Rachel**.

### Slide 10 — Security & quality evidence (7:35 – 8:40)
**Say:** "Security is built in at every layer: JWT authentication with bcrypt hashes, role and ownership checks enforced on the server, validation returning clear 400 errors, withheld results masked in every student-facing serializer, and server-side search scoping. For quality, we have **72 passing pytest tests**, including 56 API/integration tests on a fresh seeded in-memory database per test; **21 Playwright browser E2E flows**; **32 documented functional cases**; and **12 real defects found and fixed**. Evidence logs and screenshots are included in the submission."

### Slide 11 — Live demo & accounts (8:40 – 9:40)
**Say:** "Here are the one-click accounts. **Alex Morgan**, our new teacher, owns CS305 and DB230 — 21 students, 14 questions, five exams and an upcoming live clinic; his courses also include downloadable PPTs. **Daniel Chen** handles live-attempt monitoring, grading and releasing CS201 results. **Elena Petrova** is an active student with seven courses. **Liam Zhang** and **Sofia Garcia** show other student histories. A new registration produces the empty dashboard on the right. All demo data is seeded relative to the current time, so exams and live sessions are always ongoing."

### Slide 12 — Conclusion & thank you (9:40 – 10:00)
**Say:** "To conclude: StarClass combines courses, materials, assessment, live classroom state and administration in one polished, responsive platform, backed by strong automated evidence. Next steps would be WebRTC audio/video, WebSocket push instead of polling, and cloud deployment with CI. Thank you for listening — we are ready for your questions."

---

## 3. If the demo tab breaks (calm contingency lines)

- **Backend not running:** show the terminal error, explain the fix is `cd backend && python run.py`; invite the teacher to see `docs/test-evidence/` and the 62 screenshots.
- **Frontend not running:** run `cd frontend && npm run preview` (or open the deployed preview build); Vite serves the static `dist/` including all 56 PPT files under `/course_materials/`.
- **Phone/other laptop cannot connect:** confirm both devices are on the same Wi-Fi, run `ipconfig` to recheck the laptop IP, and temporarily allow Python/Node through Windows Firewall. The app is responsive down to 390 px and works in a phone browser.
- **Time is running short:** skip the optional action cues, keep the bold one-line message of each slide, and finish at slide 12. The script above is timed so slides 1–7 and 10–12 are the minimum core.

---

## 4. Eight questions classmates may ask (with short answers)

### Q1. Why did you choose this topic and stack?
**Answer:** We chose Topic T-08 Online Quiz & Self-Assessment and extended it into a learning platform like Chaoxing. React 18 + Ant Design + Axios is the course-recommended SPA stack, Flask is explicit and testable, SQLAlchemy gives a real ORM, and SQLite runs locally with no setup; we also included MySQL 8 DDL. JWT + bcrypt match the course security requirement.

### Q2. How does the teacher control an exam while students are taking it?
**Answer:** In-progress answers autosave to the server (`PUT /api/exams/{id}/autosave`) and the student page polls `/attempt-state` every six seconds. The teacher's attempts page auto-refreshes every six seconds, lists in-progress attempts first with answered progress and deadline, and offers **+5 min extend** and **Force submit** from autosaved answers. Results are hidden until the teacher clicks **Release results**; every control enforces ownership server-side and writes an audit entry.

### Q3. How do the live microphone, camera and hand-raise buttons actually work?
**Answer:** Each participant's flags are stored in the `live_participant_states` table (unique per session + user). Clicking Mute, Camera or Raise hand calls `PUT /api/live-sessions/{id}/me/state`; the live room polls session state every three seconds, so every browser sees Muted / Camera off / Hand raised. The host uses `PUT .../participants/{user_id}/state` or `POST .../mute-all`. Only live sessions accept changes; screen sharing is clearly marked simulated because we have no WebRTC media server.

### Q4. Where is the PPT/course material in each course?
**Answer:** Every chapter card in a course has a green **Download PPTX** button. We generated **56 chapter slide decks** with python-pptx, stored under `frontend/public/course_materials/`, and the chapters table stores the material filename/title. The database seed also gives every chapter written notes and curated links. Each deck is a real five-slide 16:9 PowerPoint (overview, key ideas, assessment/support, recap, next chapter).

### Q5. How is the database normalized? Why 17 tables?
**Answer:** It is in 3NF: question options are rows in `question_options` (1NF); single surrogate primary keys avoid partial dependencies (2NF); descriptive data lives only in its own table and is referenced by foreign keys (3NF), e.g., exam points depend on the exam-question pair so they live in `exam_questions`. The 17th table `live_participant_states` holds the mic/camera/hand state per session and user, and `exams.results_released` is a one-column release gate. Foreign keys are enabled with `PRAGMA foreign_keys=ON`.

### Q6. Can students cheat or see results early?
**Answer:** The exam payload never contains correct answers, option correctness or explanations; these are revealed only after submission if the exam allows it. Each student has one attempt per exam (unique constraint). While `results_released` is false, every student endpoint — attempt list, attempt detail, exam card, dashboard and notifications — returns null scores and empty answers, and the result page shows a locked status. Changing the local clock does not help because the deadline is computed from server time. Tab switches are counted as an integrity signal.

### Q7. Why does a newly registered student see no courses, while the demo accounts have so much activity?
**Answer:** That is deliberate. New registrations start clean with 0 enrollments, 0 exams and no live sessions, so a first-time user sees clear empty states and onboarding buttons. The seeded demo accounts are designed to look like a live semester: for example Elena has 7 courses, completed and pending attempts, results and live sessions; Alex Morgan has two courses with questions, exams, PPT decks and an upcoming live clinic. We verified both states in tests and E2E.

### Q8. What was the hardest bug and how did you test the project?
**Answer:** One good example is **BUG-011**: during Playwright E2E we noticed the teacher's monitor did not show a live attempt because in-progress attempts were sorted behind completed ones and landed on page 2. We split the sort so live attempts come first. Another is **BUG-012**: a non-participant admin could create an orphan live-state row; we added an explicit participant check. Testing: **72 pytest tests** (16 unit + 56 API/integration, fresh seeded in-memory database per test), **21 Playwright E2E browser flows**, **32 documented functional cases**, Swagger/Postman checks, and a 12-bug log with all fixes verified.

---

## 5. One-line elevator pitch (memorise this)

> **"StarClass is a full-stack, role-based learning platform where students learn with real PPT materials and timed exams, teachers monitor live attempts, extend time, force-submit and release results, and the live classroom's mic, camera and raise-hand state stays synchronised across every device."**

*End of 10-Minute Representation Guide — StarClass v1.2.*

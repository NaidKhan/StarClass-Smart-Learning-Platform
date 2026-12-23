-- ============================================================================
-- StarClass Learning Platform — MySQL 8.0 / InnoDB schema (3NF, 16 tables)
-- Reference DDL equivalent to the SQLite schema used by default.
-- Usage: mysql -u root -p < database/schema_mysql.sql
-- ============================================================================
CREATE DATABASE IF NOT EXISTS starclass CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE starclass;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS audit_logs, discussion_replies, discussions, announcements, live_messages, live_sessions,
  attempt_answers, exam_attempts, exam_questions, exams, question_options, questions, chapters, enrollments, courses, users;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. Users ------------------------------------------------------------------
CREATE TABLE users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  email         VARCHAR(120) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name     VARCHAR(80)  NOT NULL,
  role          ENUM('student','teacher','admin') NOT NULL DEFAULT 'student',
  status        ENUM('active','blocked') NOT NULL DEFAULT 'active',
  student_no    VARCHAR(40)  NULL,
  bio           VARCHAR(300) NOT NULL DEFAULT '',
  avatar_color  VARCHAR(20)  NOT NULL DEFAULT 'indigo',
  created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_users_email (email),
  UNIQUE KEY uq_users_student_no (student_no),
  KEY idx_users_role (role),
  KEY idx_users_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Courses ----------------------------------------------------------------
CREATE TABLE courses (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  title       VARCHAR(140) NOT NULL,
  code        VARCHAR(24)  NOT NULL,
  description TEXT         NOT NULL,
  category    VARCHAR(60)  NOT NULL,
  cover_color VARCHAR(20)  NOT NULL DEFAULT 'indigo',
  teacher_id  INT          NOT NULL,
  status      ENUM('draft','published','archived') NOT NULL DEFAULT 'draft',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_courses_code (code),
  KEY idx_courses_teacher (teacher_id),
  KEY idx_courses_status (status),
  KEY idx_courses_category (category),
  CONSTRAINT fk_courses_teacher FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Enrollments (many-to-many join between students and courses) ------------
CREATE TABLE enrollments (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  course_id   INT      NOT NULL,
  student_id  INT      NOT NULL,
  enrolled_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_enrollments_course_student (course_id, student_id),
  KEY idx_enrollments_student (student_id),
  CONSTRAINT fk_enrollments_course  FOREIGN KEY (course_id)  REFERENCES courses(id) ON DELETE CASCADE,
  CONSTRAINT fk_enrollments_student FOREIGN KEY (student_id) REFERENCES users(id)   ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Chapters ---------------------------------------------------------------
CREATE TABLE chapters (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  course_id    INT          NOT NULL,
  title        VARCHAR(160) NOT NULL,
  content      TEXT         NOT NULL,
  resource_url   VARCHAR(500) NOT NULL DEFAULT '',
  material_file  VARCHAR(255) NOT NULL DEFAULT '',
  material_title VARCHAR(160) NOT NULL DEFAULT '',
  order_index    INT          NOT NULL DEFAULT 0,
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_chapters_course (course_id),
  CONSTRAINT fk_chapters_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Questions --------------------------------------------------------------
CREATE TABLE questions (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  course_id      INT          NOT NULL,
  teacher_id     INT          NOT NULL,
  type           ENUM('single_choice','multiple_choice','true_false','short_answer') NOT NULL,
  difficulty     ENUM('easy','medium','hard') NOT NULL DEFAULT 'medium',
  stem           TEXT         NOT NULL,
  correct_answer TEXT         NOT NULL,
  explanation    TEXT         NOT NULL,
  created_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_questions_course (course_id),
  KEY idx_questions_teacher (teacher_id),
  KEY idx_questions_type (type),
  KEY idx_questions_difficulty (difficulty),
  CONSTRAINT fk_questions_course  FOREIGN KEY (course_id)  REFERENCES courses(id) ON DELETE CASCADE,
  CONSTRAINT fk_questions_teacher FOREIGN KEY (teacher_id) REFERENCES users(id)   ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Question options (1NF: one option per row instead of repeating columns) -
CREATE TABLE question_options (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  question_id INT          NOT NULL,
  option_key  VARCHAR(4)   NOT NULL,
  option_text VARCHAR(500) NOT NULL,
  is_correct  TINYINT(1)   NOT NULL DEFAULT 0,
  UNIQUE KEY uq_question_options_key (question_id, option_key),
  CONSTRAINT fk_question_options_question FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. Exams ------------------------------------------------------------------
CREATE TABLE exams (
  id               INT AUTO_INCREMENT PRIMARY KEY,
  course_id        INT          NOT NULL,
  teacher_id       INT          NOT NULL,
  title            VARCHAR(160) NOT NULL,
  description      TEXT         NOT NULL,
  start_at         DATETIME     NOT NULL,
  end_at           DATETIME     NOT NULL,
  duration_minutes INT          NOT NULL DEFAULT 60,
  pass_score       INT          NOT NULL DEFAULT 60,
  status           ENUM('draft','published','closed') NOT NULL DEFAULT 'draft',
  shuffle_questions TINYINT(1)  NOT NULL DEFAULT 0,
  show_answers     TINYINT(1)   NOT NULL DEFAULT 1,
  results_released TINYINT(1)   NOT NULL DEFAULT 0,
  created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_exams_course (course_id),
  KEY idx_exams_teacher (teacher_id),
  KEY idx_exams_status (status),
  KEY idx_exams_window (start_at, end_at),
  CONSTRAINT fk_exams_course  FOREIGN KEY (course_id)  REFERENCES courses(id) ON DELETE CASCADE,
  CONSTRAINT fk_exams_teacher FOREIGN KEY (teacher_id) REFERENCES users(id)   ON DELETE RESTRICT,
  CONSTRAINT ck_exams_duration CHECK (duration_minutes > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Exam questions (exam ↔ question join with per-exam points & ordering) ---
CREATE TABLE exam_questions (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  exam_id      INT NOT NULL,
  question_id  INT NOT NULL,
  points       INT NOT NULL DEFAULT 5,
  order_index  INT NOT NULL DEFAULT 0,
  UNIQUE KEY uq_exam_questions (exam_id, question_id),
  KEY idx_exam_questions_question (question_id),
  CONSTRAINT fk_exam_questions_exam     FOREIGN KEY (exam_id)     REFERENCES exams(id)     ON DELETE CASCADE,
  CONSTRAINT fk_exam_questions_question FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
  CONSTRAINT ck_exam_questions_points CHECK (points > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. Exam attempts (one attempt per student per exam) ------------------------
CREATE TABLE exam_attempts (
  id               INT AUTO_INCREMENT PRIMARY KEY,
  exam_id          INT       NOT NULL,
  student_id       INT       NOT NULL,
  started_at       DATETIME  NOT NULL,
  expires_at       DATETIME  NOT NULL,
  submitted_at     DATETIME  NULL,
  status           ENUM('in_progress','submitted','graded') NOT NULL DEFAULT 'in_progress',
  objective_score  DOUBLE    NOT NULL DEFAULT 0,
  subjective_score DOUBLE    NOT NULL DEFAULT 0,
  score            DOUBLE    NOT NULL DEFAULT 0,
  tab_switch_count INT       NOT NULL DEFAULT 0,
  graded_by        INT       NULL,
  graded_at        DATETIME  NULL,
  created_at       DATETIME  NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_exam_attempts_exam_student (exam_id, student_id),
  KEY idx_exam_attempts_student (student_id),
  KEY idx_exam_attempts_status (status),
  CONSTRAINT fk_exam_attempts_exam    FOREIGN KEY (exam_id)    REFERENCES exams(id) ON DELETE CASCADE,
  CONSTRAINT fk_exam_attempts_student FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_exam_attempts_grader  FOREIGN KEY (graded_by)  REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10. Attempt answers (one row per question in an attempt) -------------------
CREATE TABLE attempt_answers (
  id               INT AUTO_INCREMENT PRIMARY KEY,
  attempt_id       INT      NOT NULL,
  question_id      INT      NOT NULL,
  answer_text      TEXT     NULL,
  is_correct       TINYINT(1) NULL,
  points_awarded   DOUBLE   NOT NULL DEFAULT 0,
  graded           TINYINT(1) NOT NULL DEFAULT 0,
  teacher_feedback TEXT     NOT NULL,
  updated_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_attempt_answers (attempt_id, question_id),
  KEY idx_attempt_answers_question (question_id),
  CONSTRAINT fk_attempt_answers_attempt  FOREIGN KEY (attempt_id)  REFERENCES exam_attempts(id) ON DELETE CASCADE,
  CONSTRAINT fk_attempt_answers_question FOREIGN KEY (question_id) REFERENCES questions(id)     ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 11. Live sessions ----------------------------------------------------------
CREATE TABLE live_sessions (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  course_id    INT          NOT NULL,
  teacher_id   INT          NOT NULL,
  title        VARCHAR(160) NOT NULL,
  description  TEXT         NOT NULL,
  start_at     DATETIME     NOT NULL,
  end_at       DATETIME     NOT NULL,
  meeting_code VARCHAR(24)  NOT NULL,
  status       ENUM('scheduled','live','ended') NOT NULL DEFAULT 'scheduled',
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_live_sessions_code (meeting_code),
  KEY idx_live_sessions_course (course_id),
  KEY idx_live_sessions_teacher (teacher_id),
  KEY idx_live_sessions_status (status),
  CONSTRAINT fk_live_sessions_course  FOREIGN KEY (course_id)  REFERENCES courses(id) ON DELETE CASCADE,
  CONSTRAINT fk_live_sessions_teacher FOREIGN KEY (teacher_id) REFERENCES users(id)   ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 12. Live messages (chat, Q&A questions and host answers) -------------------
CREATE TABLE live_messages (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  session_id   INT          NOT NULL,
  user_id      INT          NOT NULL,
  content      TEXT         NOT NULL,
  message_type ENUM('chat','question','answer') NOT NULL DEFAULT 'chat',
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_live_messages_session (session_id),
  KEY idx_live_messages_user (user_id),
  CONSTRAINT fk_live_messages_session FOREIGN KEY (session_id) REFERENCES live_sessions(id) ON DELETE CASCADE,
  CONSTRAINT fk_live_messages_user    FOREIGN KEY (user_id)    REFERENCES users(id)         ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 13. Announcements ----------------------------------------------------------
CREATE TABLE announcements (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  course_id  INT          NOT NULL,
  author_id  INT          NOT NULL,
  title      VARCHAR(180) NOT NULL,
  content    TEXT         NOT NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_announcements_course (course_id),
  KEY idx_announcements_author (author_id),
  CONSTRAINT fk_announcements_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
  CONSTRAINT fk_announcements_author FOREIGN KEY (author_id) REFERENCES users(id)   ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 14. Discussions ------------------------------------------------------------
CREATE TABLE discussions (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  course_id  INT          NOT NULL,
  author_id  INT          NOT NULL,
  title      VARCHAR(180) NOT NULL,
  content    TEXT         NOT NULL,
  created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_discussions_course (course_id),
  KEY idx_discussions_author (author_id),
  CONSTRAINT fk_discussions_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
  CONSTRAINT fk_discussions_author FOREIGN KEY (author_id) REFERENCES users(id)   ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 15. Discussion replies -----------------------------------------------------
CREATE TABLE discussion_replies (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  discussion_id INT      NOT NULL,
  author_id     INT      NOT NULL,
  content       TEXT     NOT NULL,
  created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_discussion_replies_discussion (discussion_id),
  KEY idx_discussion_replies_author (author_id),
  CONSTRAINT fk_discussion_replies_discussion FOREIGN KEY (discussion_id) REFERENCES discussions(id) ON DELETE CASCADE,
  CONSTRAINT fk_discussion_replies_author     FOREIGN KEY (author_id)     REFERENCES users(id)        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 16. Audit logs -------------------------------------------------------------
CREATE TABLE audit_logs (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT          NULL,
  action      VARCHAR(80)  NOT NULL,
  entity_type VARCHAR(40)  NOT NULL DEFAULT 'system',
  entity_id   INT          NULL,
  detail      VARCHAR(500) NOT NULL DEFAULT '',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_audit_logs_user (user_id),
  KEY idx_audit_logs_action (action),
  KEY idx_audit_logs_created (created_at),
  CONSTRAINT fk_audit_logs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 17. Live participant states (mic / camera / hand-raise per session + user) --
CREATE TABLE live_participant_states (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  session_id  INT        NOT NULL,
  user_id     INT        NOT NULL,
  is_muted    TINYINT(1) NOT NULL DEFAULT 0,
  is_video_on TINYINT(1) NOT NULL DEFAULT 1,
  hand_raised TINYINT(1) NOT NULL DEFAULT 0,
  updated_at  DATETIME   NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_live_participant_states_session_user (session_id, user_id),
  KEY idx_live_participant_states_session (session_id),
  KEY idx_live_participant_states_user (user_id),
  CONSTRAINT fk_live_participant_states_session FOREIGN KEY (session_id) REFERENCES live_sessions(id) ON DELETE CASCADE,
  CONSTRAINT fk_live_participant_states_user    FOREIGN KEY (user_id)    REFERENCES users(id)         ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

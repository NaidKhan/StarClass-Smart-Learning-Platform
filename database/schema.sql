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

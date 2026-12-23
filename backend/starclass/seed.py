"""Database seeding with rich, realistic demo data for StarClass.

Usage:
    python -m starclass.seed          # create tables + seed only if empty
    python -m starclass.seed --reset  # drop all tables, recreate and reseed
"""
import sys
from datetime import timedelta

from .extensions import db
from .grading import correct_answer_text, correct_keys, grade_objective, is_objective
from .models import (
    Announcement,
    AttemptAnswer,
    AuditLog,
    Chapter,
    Course,
    Discussion,
    DiscussionReply,
    Enrollment,
    Exam,
    ExamAttempt,
    ExamQuestion,
    LiveMessage,
    LiveSession,
    Question,
    QuestionOption,
    User,
)
from .security import hash_password
from .utils import utcnow

# Populated while seeding so attempts can refer to questions by readable string keys or integer IDs.
_QUESTION_INDEX = {}


def _user(email, full_name, role, password, student_no=None, avatar_color="indigo", bio=""):
    user = User(
        email=email, full_name=full_name, role=role, password_hash=hash_password(password),
        student_no=student_no, avatar_color=avatar_color, bio=bio, status="active",
    )
    db.session.add(user)
    return user


def _course(code, title, teacher, category, color, description, status="published", chapters=None):
    course = Course(
        code=code, title=title, teacher_id=teacher.id, category=category, cover_color=color,
        description=description, status=status,
    )
    db.session.add(course)
    db.session.flush()
    for index, (chapter_title, content, resource_url) in enumerate(chapters or []):
        db.session.add(Chapter(
            course_id=course.id, title=chapter_title, content=content,
            resource_url=resource_url, order_index=index,
            material_file=f"{code}_Chapter_{index + 1:02d}_Slides.pptx",
            material_title=f"Chapter {index + 1} lecture slides (PPTX)",
        ))
    return course


def _question(course, teacher, qtype, difficulty, stem, options=None, correct=None, explanation=""):
    question = Question(
        course_id=course.id, teacher_id=teacher.id, type=qtype, difficulty=difficulty,
        stem=stem, correct_answer=(correct or "") if qtype in ("true_false", "short_answer") else "",
        explanation=explanation,
    )
    db.session.add(question)
    db.session.flush()
    if qtype in ("single_choice", "multiple_choice"):
        for index, (text, is_correct) in enumerate(options or []):
            db.session.add(QuestionOption(
                question_id=question.id, option_key=chr(65 + index),
                option_text=text, is_correct=bool(is_correct),
            ))
    db.session.flush()
    return question


def _exam(course, title, start_at, end_at, duration, pass_score, status, show_answers, question_specs,
          description="", shuffle=False, results_released=True):
    exam = Exam(
        course_id=course.id, teacher_id=course.teacher_id, title=title, description=description,
        start_at=start_at, end_at=end_at, duration_minutes=duration, pass_score=pass_score,
        status=status, show_answers=show_answers, shuffle_questions=shuffle,
        results_released=results_released, created_at=start_at - timedelta(days=3),
    )
    db.session.add(exam)
    db.session.flush()
    for index, (question, points) in enumerate(question_specs):
        db.session.add(ExamQuestion(
            exam_id=exam.id, question_id=question.id, points=points, order_index=index,
        ))
    db.session.flush()
    return exam


def _wrong_answer(question):
    if question.type == "single_choice":
        wrong = [option.option_key for option in question.options if not option.is_correct]
        return wrong[0] if wrong else "A"
    if question.type == "multiple_choice":
        keys = correct_keys(question)
        return ",".join(keys[:-1]) if len(keys) > 1 else (keys[0] if keys else "A")
    if question.type == "true_false":
        return "false" if correct_answer_text(question) == "true" else "true"
    return ""


def _attempt(exam, student, correct_ids, submitted_at, short_plan=None, short_grades=None,
             feedback="Good work. Compare your explanation with the model answer to make it even more precise.",
             tab_switch_count=0):
    used_minutes = min(exam.duration_minutes, 24)
    started_at = submitted_at - timedelta(minutes=used_minutes)
    if started_at < exam.start_at:
        started_at = exam.start_at
    expires_at = started_at + timedelta(minutes=exam.duration_minutes)
    attempt = ExamAttempt(
        exam_id=exam.id, student_id=student.id, started_at=started_at, expires_at=expires_at,
        submitted_at=submitted_at, status="submitted", tab_switch_count=tab_switch_count,
        created_at=started_at,
    )
    db.session.add(attempt)
    db.session.flush()

    resolved_correct = {
        (_QUESTION_INDEX[item].id if isinstance(item, str) else item) for item in (correct_ids or set())
    }

    objective_score = 0.0
    subjective_score = 0.0
    has_short = False
    for eq in exam.exam_questions:
        question = eq.question
        if question.type == "short_answer":
            has_short = True
            raw = (short_plan or {}).get(question.id, "I have written my explanation in my own words.")
            normalized, _, _ = grade_objective(question, raw)
            graded = bool(short_grades is not None and question.id in short_grades)
            if graded:
                points = float(short_grades[question.id])
                is_correct = points >= eq.points
                subjective_score += points
            else:
                points = 0.0
                is_correct = None
            answer = AttemptAnswer(
                attempt_id=attempt.id, question_id=question.id, answer_text=normalized,
                is_correct=is_correct, points_awarded=points, graded=graded,
                teacher_feedback=feedback if graded else "",
            )
        else:
            raw = correct_answer_text(question) if question.id in resolved_correct else _wrong_answer(question)
            normalized, is_correct, _ = grade_objective(question, raw)
            points = float(eq.points) if is_correct else 0.0
            objective_score += points
            answer = AttemptAnswer(
                attempt_id=attempt.id, question_id=question.id, answer_text=normalized,
                is_correct=is_correct, points_awarded=points, graded=True, teacher_feedback="",
            )
        db.session.add(answer)

    attempt.objective_score = objective_score
    attempt.subjective_score = subjective_score
    attempt.score = objective_score + subjective_score
    if has_short and short_grades is None:
        attempt.status = "submitted"
        attempt.graded_at = None
    else:
        attempt.status = "graded"
        attempt.graded_at = submitted_at + timedelta(minutes=12)
        attempt.graded_by = exam.teacher_id if has_short else None
    return attempt


def ensure_seed_data(force=False):
    """Create tables and seed demo data when the database is empty."""
    if force:
        db.drop_all()
    db.create_all()
    if db.session.query(User).count() > 0 and not force:
        return False
    seed_database()
    return True


def seed_database():
    now = utcnow()

    # ------------------------------------------------------------------
    # 1. Users
    # ------------------------------------------------------------------
    admin = _user(
        "admin@starclass.edu", "Amelia Carter", "admin", "Admin@12345", avatar_color="slate",
        bio="System administrator at StarClass Learning. Focused on academic operations and platform quality.",
    )
    daniel = _user(
        "teacher@starclass.edu", "Daniel Chen", "teacher", "Teacher@123", avatar_color="indigo",
        bio="Associate Professor of Computer Science. Passionate about algorithms, clean code and full-stack engineering.",
    )
    mei = _user(
        "mei.lin@starclass.edu", "Mei Lin", "teacher", "Teacher@123", avatar_color="teal",
        bio="Data scientist and educator helping students turn raw data into clear, trustworthy insights.",
    )
    james = _user(
        "james.wilson@starclass.edu", "James Wilson", "teacher", "Teacher@123", avatar_color="blue",
        bio="Mathematics lecturer who builds intuition for calculus through visual and applied problems.",
    )
    sophia = _user(
        "sophia.bennett@starclass.edu", "Sophia Bennett", "teacher", "Teacher@123", avatar_color="rose",
        bio="Communication coach and business educator with 12 years of experience in higher education.",
    )
    rachel = _user(
        "rachel.green@starclass.edu", "Rachel Green", "teacher", "Teacher@123", avatar_color="emerald",
        bio="Computer science educator specialising in introductory computing, networks and cybersecurity fundamentals.",
    )
    alex = _user(
        "alex.morgan@starclass.edu", "Alex Morgan", "teacher", "Teacher@123", avatar_color="blue",
        bio="Full-stack engineering mentor with 10 years of industry experience. Teaches web architecture, REST APIs and production-ready React.",
    )

    student_specs = [
        ("student@starclass.edu", "Elena Petrova", "SC2026001", "violet",
         "Sophomore in Computer Science. Aspiring full-stack developer who loves hackathons and data stories."),
        ("liam.zhang@student.starclass.edu", "Liam Zhang", "SC2026002", "indigo", "Computer Science major interested in AI."),
        ("aisha.khan@student.starclass.edu", "Aisha Khan", "SC2026003", "rose", "Data Science enthusiast and peer tutor."),
        ("noah.williams@student.starclass.edu", "Noah Williams", "SC2026004", "teal", "Software engineering student and robotics club member."),
        ("sofia.garcia@student.starclass.edu", "Sofia Garcia", "SC2026005", "amber", "Business analytics student who enjoys marketing strategy."),
        ("arjun.patel@student.starclass.edu", "Arjun Patel", "SC2026006", "blue", "Algorithms competitor and open-source contributor."),
        ("chloe.martin@student.starclass.edu", "Chloe Martin", "SC2026007", "emerald", "English literature and communication student."),
        ("kenji.tanaka@student.starclass.edu", "Kenji Tanaka", "SC2026008", "violet", "Machine learning student building study tools."),
        ("fatima.noor@student.starclass.edu", "Fatima Noor", "SC2026009", "rose", "Marketing and communications major."),
        ("lucas.silva@student.starclass.edu", "Lucas Silva", "SC2026010", "amber", "Computer engineering student."),
        ("maya.chen@student.starclass.edu", "Maya Chen", "SC2026011", "teal", "Statistics and writing tutor."),
        ("omar.hassan@student.starclass.edu", "Omar Hassan", "SC2026012", "emerald", "Mathematics and finance student."),
        ("grace.kim@student.starclass.edu", "Grace Kim", "SC2026013", "blue", "Data science student and student ambassador."),
    ]
    students = {}
    for email, name, student_no, color, bio in student_specs:
        students[email] = _user(
            email, name, "student", "Student@123", student_no=student_no, avatar_color=color, bio=bio,
        )
    db.session.flush()

    elena = students["student@starclass.edu"]
    liam = students["liam.zhang@student.starclass.edu"]
    aisha = students["aisha.khan@student.starclass.edu"]
    noah = students["noah.williams@student.starclass.edu"]
    sofia = students["sofia.garcia@student.starclass.edu"]
    arjun = students["arjun.patel@student.starclass.edu"]
    chloe = students["chloe.martin@student.starclass.edu"]
    kenji = students["kenji.tanaka@student.starclass.edu"]
    fatima = students["fatima.noor@student.starclass.edu"]
    lucas = students["lucas.silva@student.starclass.edu"]
    maya = students["maya.chen@student.starclass.edu"]
    omar = students["omar.hassan@student.starclass.edu"]
    grace = students["grace.kim@student.starclass.edu"]
    all_students = list(students.values())

    # Additional demo students make analytics and enrollment charts more realistic.
    extra_names = [
        "Aarav Sharma", "Isabella Rossi", "Mateo Lopez", "Hana Sato", "Omar Farooq", "Zara Ahmed",
        "Ethan Brown", "Mia Johnson", "Lucas Muller", "Amara Okafor", "Ravi Kumar", "Lina Haddad",
        "Diego Torres", "Nora Svensson", "Yusuf Demir", "Sofia Petrova", "Wei Chen", "Priya Nair",
        "Jack Thompson", "Leila Karimi", "Tomas Costa", "Anya Ivanova", "Kofi Mensah", "Sara Lindqvist",
        "Ali Rezaei", "Emma Dubois", "Daniel Osei",
    ]
    extra_students = []
    for index, full_name in enumerate(extra_names):
        first, last = full_name.lower().split(" ", 1)
        email = f"{first}.{last}@student.starclass.edu"
        extra_students.append(_user(
            email, full_name, "student", "Student@123",
            student_no=f"SC2026{14 + index:03d}",
            avatar_color=["indigo", "teal", "amber", "rose", "blue", "emerald", "violet", "slate"][index % 8],
            bio="StarClass demo student.",
        ))
    db.session.flush()

    # ------------------------------------------------------------------
    # 2. Courses + chapters
    # ------------------------------------------------------------------
    cs201 = _course(
        "CS201", "Data Structures & Algorithms", daniel, "Computer Science", "indigo",
        "Master the core data structures and algorithmic techniques behind efficient software. Learn to analyse complexity, design clean solutions and justify trade-offs in technical interviews.",
        chapters=[
            ("Week 1 · Complexity Analysis",
             "Big-O, Big-Theta and Big-Omega notation. How to count operations in loops and recursive functions, and how to compare algorithms by their growth rates.",
             "https://visualgo.net/en"),
            ("Week 2 · Arrays, Linked Lists & Stacks",
             "Contiguous vs linked storage, dynamic arrays, singly and doubly linked lists, and stack applications including expression evaluation and call stacks.",
             ""),
            ("Week 3 · Queues & Hash Tables",
             "Linear and circular queues, dequeues, hash functions, collision resolution with chaining and open addressing, and amortized analysis.",
             ""),
            ("Week 4 · Trees & Binary Search Trees",
             "Tree terminology, binary tree traversals (pre-order, in-order, post-order and level-order), BST operations and balanced trees.",
             ""),
            ("Week 5 · Graphs & Traversal",
             "Graph representations, breadth-first search, depth-first search, topological sorting and shortest paths in unweighted graphs.",
             ""),
            ("Week 6 · Sorting & Exam Review",
             "Comparison sorting: insertion, merge, quick and heap sort. Stability, lower bounds and a complete midterm review checklist.",
             ""),
        ],
    )
    cs305 = _course(
        "CS305", "Full-Stack Web Development", alex, "Computer Science", "violet",
        "Build modern web applications from database to browser. You will design REST APIs, secure authentication with JWT, and responsive React interfaces that talk to a real backend.",
        chapters=[
            ("Week 1 · How the Web Works", "HTTP methods and status codes, REST resource design, JSON contracts and cross-origin requests.", "https://developer.mozilla.org/en-US/docs/Web/HTTP"),
            ("Week 2 · Backend APIs & Authentication", "Layered backend architecture, password hashing with bcrypt, JWT issuing and role-based access control.", ""),
            ("Week 3 · React Fundamentals", "Components, props, state, hooks, forms and one-way data flow with Axios integration.", "https://react.dev/learn"),
            ("Week 4 · Testing & Deployment", "Unit, API and end-to-end testing; environment variables, build pipelines and cloud deployment.", ""),
        ],
    )
    ds210 = _course(
        "DS210", "Python for Data Science", mei, "Data Science", "teal",
        "Go from Python basics to confident data analysis with NumPy and pandas. Clean messy datasets, visualise patterns and communicate findings through reproducible notebooks.",
        chapters=[
            ("Week 1 · Python & NumPy Foundations", "Lists, dictionaries, comprehensions and vectorised operations with NumPy arrays.", "https://numpy.org/doc/stable/user/quickstart.html"),
            ("Week 2 · Data Wrangling with pandas", "Series, DataFrames, indexing, filtering, groupby aggregation and handling missing values.", "https://pandas.pydata.org/docs/user_guide/10min.html"),
            ("Week 3 · Exploratory Data Analysis", "Summary statistics, distributions, outliers, correlation and choosing the right chart.", ""),
            ("Week 4 · From Analysis to Models", "Train/test splits, baseline models, overfitting and presenting results to non-technical audiences.", ""),
        ],
    )
    ma110 = _course(
        "MA110", "Calculus I", james, "Mathematics", "blue",
        "Develop a rigorous yet intuitive understanding of limits, derivatives and integrals. Each concept is introduced visually and reinforced with applied problem sets.",
        chapters=[
            ("Week 1 · Functions & Limits", "Function families, domain and range, one-sided limits and continuity.", ""),
            ("Week 2 · Derivatives from First Principles", "Rates of change, the limit definition of a derivative and differentiation rules.", ""),
            ("Week 3 · Applications of Derivatives", "Curve sketching, optimisation, related rates and the Mean Value Theorem.", ""),
            ("Week 4 · Introduction to Integration", "Antiderivatives, the Fundamental Theorem of Calculus and area problems.", ""),
        ],
    )
    lang101 = _course(
        "LANG101", "Academic English Writing", sophia, "Language", "rose",
        "Write clear, well-structured academic essays with confidence. Practise thesis development, paragraph cohesion, evidence integration and accurate citation.",
        chapters=[
            ("Week 1 · Building an Argument", "From brainstorming to a focused thesis statement. Understanding audience, purpose and genre.", ""),
            ("Week 2 · Paragraph Development", "Topic sentences, supporting evidence, explanation and linking ideas with transitions.", ""),
            ("Week 3 · Using Sources Ethically", "Summarising, paraphrasing and quoting. In-text citations and building a reference list.", "https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/general_format.html"),
            ("Week 4 · Revision & Editing", "Self-editing checklists for clarity, cohesion, grammar and academic tone.", ""),
        ],
    )
    bus150 = _course(
        "BUS150", "Digital Marketing Principles", sophia, "Business", "amber",
        "Explore how modern brands attract, engage and retain customers online. Learn the 4 Ps, content strategy, SEO, paid media and campaign analytics.",
        chapters=[
            ("Week 1 · Marketing Foundations", "Customer value, the marketing mix and the shift from traditional to digital channels.", ""),
            ("Week 2 · Content & SEO", "Search intent, keyword research, on-page optimisation and building a content plan.", ""),
            ("Week 3 · Paid Media & Social", "Campaign objectives, audience targeting, creative testing and budget allocation.", ""),
            ("Week 4 · Measurement & Optimisation", "The marketing funnel, CTR, conversion rate, customer acquisition cost and A/B testing.", ""),
        ],
    )
    ai220 = _course(
        "AI220", "Introduction to Machine Learning", mei, "Data Science", "emerald",
        "Build a practical foundation in machine learning. Understand supervised and unsupervised learning, evaluate models honestly and avoid the most common pitfalls.",
        chapters=[
            ("Week 1 · What Is Machine Learning?", "Supervised, unsupervised and reinforcement learning with real-world examples.", ""),
            ("Week 2 · Regression & Classification", "Linear regression, logistic regression, decision boundaries and loss functions.", ""),
            ("Week 3 · Model Evaluation", "Training, validation and test splits, cross-validation, accuracy, precision and recall.", ""),
            ("Week 4 · Overfitting & Regularisation", "Bias–variance trade-off, regularisation, tree ensembles and responsible AI.", ""),
        ],
    )
    _course(
        "CS499", "Cloud Native Capstone", daniel, "Computer Science", "slate",
        "A project-based capstone where teams design, deploy and observe a production-grade cloud-native application. (Draft syllabus — enrollment opens soon.)",
        status="draft",
        chapters=[
            ("Week 1 · Project Scoping", "Team formation, problem framing, architecture sketch and risk register.", ""),
        ],
    )
    swe301 = _course(
        "SWE301", "Software Engineering", daniel, "Computer Science", "teal",
        "Learn how real software teams turn user needs into reliable products. Cover requirements engineering, agile planning, architecture, design patterns, testing strategy, DevOps and software maintenance across the full lifecycle.",
        chapters=[
            ("Week 1 · The Software Lifecycle & Agile Values",
             "Waterfall versus iterative delivery, the Agile Manifesto, Scrum roles, sprints, product and sprint backlogs, and definition of done.",
             "https://agilemanifesto.org/"),
            ("Week 2 · Requirements Engineering",
             "Eliciting stakeholder needs, writing testable functional and non-functional requirements, use cases, user stories with acceptance criteria and traceability matrices.",
             ""),
            ("Week 3 · Software Architecture & Design",
             "Layered and three-tier architectures, separation of concerns, MVC, design patterns (Factory, Strategy, Observer, Repository) and documenting design decisions with diagrams.",
             ""),
            ("Week 4 · Quality Assurance & Testing",
             "Verification versus validation, unit, integration, system and acceptance testing, test pyramids, test-driven development, code review and continuous integration.",
             ""),
            ("Week 5 · DevOps, Release & Maintenance",
             "Version control workflows, semantic versioning, CI/CD pipelines, monitoring, technical debt, refactoring, legacy evolution and post-release maintenance.",
             ""),
        ],
    )
    dl310 = _course(
        "DL310", "Deep Learning", mei, "Data Science", "violet",
        "Go beyond classical machine learning to neural networks. Build intuition for backpropagation and optimisation, then train CNNs, sequence models and transformers with modern regularisation and honest evaluation.",
        chapters=[
            ("Week 1 · Neural Networks & Backpropagation",
             "Perceptrons, multilayer networks, activation functions, loss functions and the chain rule behind gradient-based learning.",
             "https://pytorch.org/tutorials/beginner/basics/intro.html"),
            ("Week 2 · Training Deep Networks",
             "Stochastic gradient descent, momentum, Adam, learning-rate schedules, batch normalisation, dropout and early stopping.",
             ""),
            ("Week 3 · Convolutional Neural Networks",
             "Convolution, pooling, receptive fields, classic CNN architectures, data augmentation and transfer learning for vision tasks.",
             ""),
            ("Week 4 · Sequence Models & Attention",
             "Recurrent networks, LSTMs, encoder–decoder models and the attention mechanism that led to transformers.",
             ""),
            ("Week 5 · Transformers, Evaluation & Ethics",
             "Self-attention, transfer learning with pre-trained models, evaluation metrics, data leakage, bias, explainability and responsible deployment.",
             ""),
        ],
    )
    cs101 = _course(
        "CS101", "Introduction to Computer Science", rachel, "Computer Science", "indigo",
        "A friendly first course in computing for every major. Discover how computers represent and process information, how the web works, and how to think algorithmically while writing your first programs responsibly.",
        chapters=[
            ("Week 1 · What Is a Computer?",
             "Hardware versus software, CPU, memory, storage, input/output devices and the fetch–execute cycle explained with everyday analogies.",
             "https://edu.gcfglobal.org/en/computerbasics/"),
            ("Week 2 · Data, Binary & Digital Representation",
             "Bits and bytes, binary numbers, text encoding, images, sound, compression and why data representation affects file size and quality.",
             ""),
            ("Week 3 · Networks & the Internet",
             "Packets, IP addresses, DNS, HTTP, the client–server model, the web browser and basic online safety.",
             ""),
            ("Week 4 · Algorithms & Programming Basics",
             "Sequence, selection and iteration, variables, conditionals, loops, functions and tracing simple programs step by step.",
             ""),
            ("Week 5 · Data, Databases & Responsible Computing",
             "What a database is, tables and keys, privacy, digital footprints, accessibility and using AI tools honestly.",
             ""),
        ],
    )
    db230 = _course(
        "DB230", "Database Systems", alex, "Computer Science", "amber",
        "Design databases that stay correct as applications grow. Move from ER modelling to normalisation, SQL queries, indexes, transactions and concurrency control, and connect a real application through an ORM.",
        chapters=[
            ("Week 1 · Database Concepts & ER Modelling",
             "Entities, attributes, relationships, cardinality, primary and foreign keys, and translating an ER diagram into relation schemas.",
             "https://dev.mysql.com/doc/refman/8.0/en/tutorial.html"),
            ("Week 2 · Relational Model & Normalisation",
             "Functional dependencies, 1NF, 2NF, 3NF and BCNF, anomalies, lossless decomposition and when denormalisation is justified.",
             ""),
            ("Week 3 · SQL Queries & Joins",
             "SELECT, WHERE, ORDER BY, GROUP BY, HAVING, inner and outer joins, subqueries and views with practical business questions.",
             ""),
            ("Week 4 · Indexes, Transactions & Concurrency",
             "B-trees, composite indexes, ACID properties, isolation levels, locking, deadlocks and optimistic versus pessimistic concurrency.",
             ""),
            ("Week 5 · Application Integration & Security",
             "Constraints, triggers, stored procedures, parameterised queries, least-privilege accounts, backups and ORM mapping.",
             ""),
        ],
    )
    cyb220 = _course(
        "CYB220", "Cybersecurity Fundamentals", rachel, "Computer Science", "rose",
        "Understand how attackers think and how defenders respond. Explore the CIA triad, authentication, network threats, web security, cryptography basics and incident response through practical scenarios.",
        chapters=[
            ("Week 1 · Security Mindset & the CIA Triad",
             "Confidentiality, integrity and availability, threats, vulnerabilities, risk, attackers and defence in depth.",
             ""),
            ("Week 2 · Authentication & Access Control",
             "Passwords and hashing, multi-factor authentication, least privilege, role-based access control and secure session management.",
             ""),
            ("Week 3 · Network & Web Security",
             "Phishing, malware, firewalls, HTTPS, common web attacks (XSS, SQL injection, CSRF) and secure coding defences.",
             ""),
            ("Week 4 · Cryptography in Practice",
             "Symmetric and asymmetric encryption, digital signatures, certificates, TLS and the difference between hashing and encryption.",
             ""),
            ("Week 5 · Incident Response & Digital Safety",
             "Preparation, detection, containment, recovery and lessons learned; backups, phishing reporting and responsible disclosure.",
             "https://www.cisa.gov/topics/cybersecurity-best-practices"),
        ],
    )

    # ------------------------------------------------------------------
    # 3. Enrollments
    # ------------------------------------------------------------------
    enroll_map = {
        cs201: all_students,
        cs305: [liam, noah, arjun, kenji, lucas, grace],
        ds210: [elena, liam, aisha, sofia, arjun, kenji, fatima, maya, grace],
        ma110: [elena, liam, noah, arjun, chloe, lucas, maya, omar],
        lang101: [elena, aisha, sofia, chloe, fatima, maya, omar],
        bus150: [aisha, sofia, chloe, fatima, grace, omar],
        ai220: [liam, aisha, noah, arjun, kenji, lucas, grace],
        swe301: [elena, liam, aisha, noah, arjun, chloe, kenji, grace],
        dl310: [elena, liam, aisha, kenji, arjun, maya, grace],
        cs101: [elena, noah, sofia, chloe, fatima, maya, omar, lucas],
        db230: [liam, aisha, arjun, kenji, grace, lucas, omar],
        cyb220: [liam, noah, arjun, kenji, lucas, grace],
    }
    for course, enrolled in enroll_map.items():
        for index, student in enumerate(enrolled):
            db.session.add(Enrollment(
                course_id=course.id, student_id=student.id,
                enrolled_at=now - timedelta(days=45 - (index % 11) * 2, hours=index % 9),
            ))
    # Spread the extra demo students across courses (no attempts so charts stay clean).
    extra_course_map = {
        cs201: lambda i: True,
        ds210: lambda i: i % 2 == 0,
        cs305: lambda i: i % 3 == 0,
        ma110: lambda i: i % 4 == 0,
        lang101: lambda i: i % 5 == 0,
        bus150: lambda i: i % 6 == 0,
        ai220: lambda i: i % 3 == 1,
        swe301: lambda i: i % 2 == 0,
        dl310: lambda i: i % 3 == 1,
        cs101: lambda i: i % 2 == 1,
        db230: lambda i: i % 4 == 0,
        cyb220: lambda i: i % 4 == 1,
    }
    for course, predicate in extra_course_map.items():
        for index, student in enumerate(extra_students):
            if predicate(index):
                db.session.add(Enrollment(
                    course_id=course.id, student_id=student.id,
                    enrolled_at=now - timedelta(days=38 - (index % 12) * 2, hours=(index % 7) + 1),
                ))
    db.session.flush()

    # ------------------------------------------------------------------
    # 4. Question bank (50 questions across 7 courses)
    # ------------------------------------------------------------------
    questions = {}

    def q(key, course, teacher, qtype, difficulty, stem, options=None, correct=None, explanation=""):
        questions[key] = _question(course, teacher, qtype, difficulty, stem, options, correct, explanation)
        _QUESTION_INDEX[key] = questions[key]

    # CS201 (10)
    q("cs201_q1", cs201, daniel, "single_choice", "easy",
      "What is the worst-case time complexity of binary search on a sorted array of n elements?",
      [("O(log n)", True), ("O(n)", False), ("O(n log n)", False), ("O(1)", False)],
      explanation="Binary search halves the remaining search interval on every comparison, so it needs at most floor(log2 n) + 1 comparisons.")
    q("cs201_q2", cs201, daniel, "single_choice", "easy",
      "Which data structure follows the Last-In, First-Out (LIFO) principle?",
      [("Stack", True), ("Queue", False), ("Linked list", False), ("Binary heap", False)],
      explanation="A stack pushes and pops from the same end, so the most recently added element leaves first.")
    q("cs201_q3", cs201, daniel, "multiple_choice", "medium",
      "Which of the following statements about a singly linked list are true? (Select all that apply.)",
      [("It stores elements in contiguous memory locations.", False),
       ("It supports O(1) insertion at the head when a head pointer is available.", True),
       ("Random access to the k-th element takes O(n) time in the worst case.", True),
       ("Each node requires extra memory for a reference to the next node.", True)],
      explanation="Linked lists allocate nodes dynamically and are not contiguous. Head insertion is O(1), while indexing walks the list in O(n).")
    q("cs201_q4", cs201, daniel, "single_choice", "medium",
      "You need a structure that supports push, pop and peek in O(1) time for a function-call history. Which structure is most appropriate?",
      [("Stack", True), ("Queue", False), ("Min-heap", False), ("Hash table", False)],
      explanation="Function calls are nested and unwound in reverse order, which is exactly LIFO behaviour provided by a stack.")
    q("cs201_q5", cs201, daniel, "true_false", "easy",
      "A queue removes elements in First-In, First-Out (FIFO) order.", correct="true",
      explanation="Elements enter at the rear and leave from the front, so the earliest arrival is served first.")
    q("cs201_q6", cs201, daniel, "single_choice", "medium",
      "What is the average-case time complexity of searching for a key in a hash table with a good hash function and a low load factor?",
      [("O(1)", True), ("O(log n)", False), ("O(n)", False), ("O(n log n)", False)],
      explanation="With low collisions the key maps directly to a bucket, giving constant expected lookup time.")
    q("cs201_q7", cs201, daniel, "multiple_choice", "hard",
      "Which statements are true about a Binary Search Tree (BST) with n nodes? (Select all that apply.)",
      [("In-order traversal visits keys in sorted order.", True),
       ("On average, search and insert take O(log n) when the tree is balanced.", True),
       ("The worst-case height of a BST can be O(n).", True),
       ("A BST guarantees O(log n) search even when keys are inserted in sorted order.", False)],
      explanation="Sorted insertions create a degenerate chain of height n. Balancing (e.g. AVL or red-black trees) is needed to guarantee logarithmic height.")
    q("cs201_q8", cs201, daniel, "short_answer", "medium",
      "Explain why a circular queue is preferred over a simple linear array queue. Keep your answer to 2–3 sentences.",
      correct="A circular queue reuses freed slots at the front by wrapping the rear pointer around, which avoids shifting elements. This keeps enqueue and dequeue at O(1) and prevents false overflow when free space exists at the front.",
      explanation="Key points: pointer wrap-around, reuse of slots, O(1) operations and avoiding false overflow / shifting.")
    q("cs201_q9", cs201, daniel, "single_choice", "hard",
      "Which sorting algorithm has O(n log n) worst-case time complexity and is stable?",
      [("Merge sort", True), ("Quick sort", False), ("Heap sort", False), ("Selection sort", False)],
      explanation="Merge sort always splits and merges in O(n log n) and preserves the relative order of equal keys. Heap sort is not stable; quick sort has O(n^2) worst case.")
    q("cs201_q10", cs201, daniel, "true_false", "medium",
      "Depth-First Search (DFS) of a graph always finds the shortest path (fewest edges) between two vertices in an unweighted graph.",
      correct="false",
      explanation="Breadth-First Search finds shortest paths in unweighted graphs. DFS may reach a vertex through a longer route first.")

    # CS305 (7)
    q("cs305_q1", cs305, alex, "single_choice", "easy",
      "Which HTTP method is normally used to update an existing resource in a RESTful API?",
      [("PUT", True), ("GET", False), ("POST", False), ("DELETE", False)],
      explanation="PUT replaces or updates the target resource. POST creates a new subordinate resource, GET reads and DELETE removes.")
    q("cs305_q2", cs305, alex, "true_false", "easy",
      "In a REST API, a 401 status code means the request lacks valid authentication credentials.", correct="true",
      explanation="401 Unauthorized signals missing or invalid authentication. 403 Forbidden means the user is authenticated but not allowed.")
    q("cs305_q3", cs305, alex, "single_choice", "medium",
      "Where should a JWT be sent on protected API requests?",
      [("In the Authorization header using the Bearer scheme", True),
       ("In the URL query string", False), ("Inside the request body as plain text", False),
       ("In a cookie named password", False)],
      explanation="The standard is `Authorization: Bearer <token>`. Query strings leak into logs and bodies are not conventional for credentials.")
    q("cs305_q4", cs305, alex, "multiple_choice", "medium",
      "Which of the following are good practices for storing user passwords? (Select all that apply.)",
      [("Hash passwords with bcrypt before saving them.", True),
       ("Use a unique salt for every password.", True),
       ("Store passwords in plaintext so they can be emailed to users.", False),
       ("Never include passwords in a JWT payload.", True)],
      explanation="bcrypt salts and hashes each password. JWT payloads are only encoded, so secrets must never be placed inside them.")
    q("cs305_q5", cs305, alex, "single_choice", "medium",
      "In React, which hook is used to perform side effects such as fetching data from an API?",
      [("useEffect", True), ("useState", False), ("useContext", False), ("useMemo", False)],
      explanation="useEffect runs after render and is the standard place for data fetching, subscriptions and timers.")
    q("cs305_q6", cs305, alex, "short_answer", "medium",
      "What is the difference between authentication and authorization? Give one example of each.",
      correct="Authentication verifies who a user is, for example logging in with an email and password. Authorization decides what an authenticated user may do, for example only teachers can publish an exam.",
      explanation="Look for: identity verification vs permission decision, plus one concrete example of each.")
    q("cs305_q7", cs305, alex, "single_choice", "hard",
      "A React list renders items with a stable key prop. Why is the key important?",
      [("It helps React identify which items changed, were added or were removed.", True),
       ("It sets the HTML id attribute of every item.", False),
       ("It encrypts the list data before rendering.", False),
       ("It automatically sorts the list alphabetically.", False)],
      explanation="Keys give elements a stable identity across renders so React can reconcile the list efficiently and preserve component state.")

    # DS210 (7)
    q("ds210_q1", ds210, mei, "single_choice", "easy",
      "Which pandas structure is best suited for a two-dimensional table of labeled data?",
      [("DataFrame", True), ("Series", False), ("ndarray", False), ("Dictionary", False)],
      explanation="A DataFrame is a two-dimensional labeled data structure with columns that can hold different types.")
    q("ds210_q2", ds210, mei, "single_choice", "easy",
      "Which pandas method returns the first five rows of a DataFrame by default?",
      [("head()", True), ("first()", False), ("top()", False), ("peek()", False)],
      explanation="df.head() shows the first five rows unless you pass a different number.")
    q("ds210_q3", ds210, mei, "multiple_choice", "medium",
      "Which of the following are typical signs that a machine learning model is overfitting? (Select all that apply.)",
      [("High accuracy on training data but much lower accuracy on validation data.", True),
       ("The model has memorised noise in the training set.", True),
       ("Validation performance improves steadily as training accuracy increases.", False),
       ("A very complex model fits small fluctuations in the training data.", True)],
      explanation="Overfitting appears as a large gap between training and validation performance, caused by fitting noise instead of the underlying pattern.")
    q("ds210_q4", ds210, mei, "true_false", "easy",
      "In supervised learning, every training example includes a label or target value.", correct="true",
      explanation="Supervised learning maps inputs to known targets, so each training example is paired with a label.")
    q("ds210_q5", ds210, mei, "single_choice", "medium",
      "What does df.dropna() do by default?",
      [("Removes rows that contain at least one missing value.", True),
       ("Replaces missing values with zero.", False), ("Removes duplicate column names.", False),
       ("Deletes the entire DataFrame.", False)],
      explanation="With default arguments axis=0 and how='any', dropna removes every row containing a NaN value. Use fillna or a threshold to keep rows.")
    q("ds210_q6", ds210, mei, "short_answer", "medium",
      "Explain the purpose of splitting a dataset into training and test sets.",
      correct="The training set is used to fit the model, while the test set estimates how well the model generalises to unseen data. Keeping the test set separate prevents optimistic performance estimates and helps detect overfitting.",
      explanation="Look for: fit on training, evaluate generalisation on unseen test data, and avoiding overfitting/leakage.")
    q("ds210_q7", ds210, mei, "single_choice", "hard",
      "You have a dataset with a highly skewed target variable. Which visualisation is most useful for inspecting its distribution?",
      [("Histogram", True), ("Scatter plot", False), ("Correlation heatmap", False), ("Network graph", False)],
      explanation="A histogram groups numeric values into bins and directly reveals shape, skew and outliers in a single variable.")

    # MA110 (7)
    q("ma110_q1", ma110, james, "single_choice", "easy",
      "What is the derivative of f(x) = x³ with respect to x?",
      [("3x²", True), ("x²", False), ("3x", False), ("x⁴/4", False)],
      explanation="By the power rule, d/dx (xⁿ) = n·xⁿ⁻¹, so d/dx (x³) = 3x².")
    q("ma110_q2", ma110, james, "single_choice", "easy",
      "What is the limit of (2x + 1) as x approaches 3?",
      [("7", True), ("6", False), ("5", False), ("8", False)],
      explanation="Substituting x = 3 gives 2(3) + 1 = 7; the function is continuous at x = 3.")
    q("ma110_q3", ma110, james, "true_false", "easy",
      "A continuous function on a closed interval [a, b] always attains a maximum and a minimum value on that interval.", correct="true",
      explanation="This is the Extreme Value Theorem.")
    q("ma110_q4", ma110, james, "single_choice", "medium",
      "What is the derivative of sin(x)?",
      [("cos(x)", True), ("−cos(x)", False), ("−sin(x)", False), ("tan(x)", False)],
      explanation="The derivative of sin(x) is cos(x), while the derivative of cos(x) is −sin(x).")
    q("ma110_q5", ma110, james, "multiple_choice", "medium",
      "Which of the following functions are even? (Select all that apply.)",
      [("f(x) = x²", True), ("f(x) = cos(x)", True), ("f(x) = x³", False), ("f(x) = |x|", True)],
      explanation="A function is even when f(−x) = f(x). x², cos(x) and |x| satisfy this; x³ is odd.")
    q("ma110_q6", ma110, james, "short_answer", "medium",
      "State the chain rule for differentiating f(g(x)) with respect to x.",
      correct="d/dx [f(g(x))] = f'(g(x)) · g'(x). Differentiate the outer function at the inner function and multiply by the derivative of the inner function.",
      explanation="Look for the product of the outer derivative evaluated at g(x) and the inner derivative g'(x).")
    q("ma110_q7", ma110, james, "single_choice", "hard",
      "Evaluate the definite integral of 2x from x = 0 to x = 3.",
      [("9", True), ("6", False), ("3", False), ("18", False)],
      explanation="An antiderivative of 2x is x². Evaluating x² from 0 to 3 gives 3² − 0² = 9.")

    # LANG101 (6)
    q("lang_q1", lang101, sophia, "single_choice", "easy",
      "Which sentence states the main argument of an essay?",
      [("Thesis statement", True), ("Topic sentence", False), ("Hook", False), ("Concluding remark", False)],
      explanation="The thesis statement presents the central claim that the rest of the essay develops and supports.")
    q("lang_q2", lang101, sophia, "multiple_choice", "medium",
      "Which of the following are features of academic writing? (Select all that apply.)",
      [("A clear, formal tone", True), ("Claims supported by credible evidence", True),
       ("Heavy use of slang and contractions", False), ("Logical organisation with transitions", True)],
      explanation="Academic writing values clarity, evidence and cohesion. Slang and contractions are generally avoided in formal academic prose.")
    q("lang_q3", lang101, sophia, "true_false", "easy",
      "Every body paragraph should usually begin with a topic sentence that connects to the thesis.", correct="true",
      explanation="A topic sentence signals the paragraph's focus and shows how it supports the thesis.")
    q("lang_q4", lang101, sophia, "single_choice", "medium",
      "What is the main purpose of an in-text citation?",
      [("To credit the original source and let readers locate it.", True),
       ("To make the essay longer.", False), ("To replace the reference list.", False),
       ("To hide the author's identity.", False)],
      explanation="In-text citations acknowledge intellectual debt and point readers to the full reference entry.")
    q("lang_q5", lang101, sophia, "short_answer", "medium",
      "Rewrite the following sentence to avoid plagiarism by using a reporting verb and an in-text citation: “Online learning is better than face-to-face learning.” (Source: Chen, 2024)",
      correct="According to Chen (2024), online learning can be more effective than face-to-face instruction. / Chen (2024) argues that online learning outperforms traditional classroom learning.",
      explanation="Look for a reporting verb (argues, finds, reports), attribution to Chen (2024), and sentence structure in the writer's own words.")
    q("lang_q6", lang101, sophia, "single_choice", "hard",
      "Which technique best improves cohesion between paragraphs?",
      [("Using transition phrases that link the previous idea to the next.", True),
       ("Starting each paragraph with a completely new topic.", False),
       ("Repeating the same sentence in every paragraph.", False),
       ("Removing all pronouns and references.", False)],
      explanation="Cohesion comes from explicit links between ideas, such as transitional phrases and repeated key concepts.")

    # BUS150 (6)
    q("bus_q1", bus150, sophia, "single_choice", "easy",
      "Which of the following is NOT one of the traditional 4 Ps of marketing?",
      [("People", True), ("Product", False), ("Price", False), ("Promotion", False)],
      explanation="The traditional 4 Ps are Product, Price, Place and Promotion. People belongs to the extended 7 Ps services mix.")
    q("bus_q2", bus150, sophia, "multiple_choice", "medium",
      "Which metrics are commonly used to measure the success of digital marketing campaigns? (Select all that apply.)",
      [("Click-through rate", True), ("Conversion rate", True), ("Customer acquisition cost", True),
       ("Employee commuting distance", False)],
      explanation="CTR, conversion rate and CAC are core digital marketing metrics. Commuting distance is unrelated to campaign performance.")
    q("bus_q3", bus150, sophia, "true_false", "easy",
      "Search engine optimisation (SEO) aims to improve a website's visibility in organic search results.", correct="true",
      explanation="SEO improves unpaid (organic) ranking through relevant content, technical health and authority.")
    q("bus_q4", bus150, sophia, "single_choice", "medium",
      "A customer adds a product to an online cart but leaves without buying. What is this called?",
      [("Cart abandonment", True), ("Churn rate", False), ("Upselling", False), ("Retargeting", False)],
      explanation="Cart abandonment measures the share of shoppers who add items to a cart but do not complete checkout.")
    q("bus_q5", bus150, sophia, "single_choice", "medium",
      "In the AIDA model, what does the “D” stand for?",
      [("Desire", True), ("Decision", False), ("Delivery", False), ("Demand", False)],
      explanation="AIDA stands for Attention, Interest, Desire and Action.")
    q("bus_q6", bus150, sophia, "short_answer", "medium",
      "Describe one advantage of content marketing over paid advertising.",
      correct="Content marketing can build long-term trust and organic reach at a lower marginal cost, while paid advertising stops delivering traffic once the budget ends. Content also supports SEO and can be reused across channels.",
      explanation="Look for a concrete advantage such as durable organic traffic, trust building, lower long-run cost or SEO benefits.")

    # AI220 (7)
    q("ai_q1", ai220, mei, "single_choice", "easy",
      "Which type of learning uses labelled training data?",
      [("Supervised learning", True), ("Unsupervised learning", False), ("Reinforcement learning", False),
       ("Dimensionality reduction", False)],
      explanation="Supervised learning learns a mapping from inputs to known target labels.")
    q("ai_q2", ai220, mei, "true_false", "easy",
      "Linear regression is typically used for predicting a continuous target value.", correct="true",
      explanation="Linear regression models the relationship between features and a continuous outcome.")
    q("ai_q3", ai220, mei, "single_choice", "medium",
      "Which metric is commonly used to evaluate a classification model when classes are balanced?",
      [("Accuracy", True), ("Mean squared error", False), ("R-squared", False), ("Silhouette score", False)],
      explanation="Accuracy is the fraction of correct predictions and is intuitive for balanced classes. MSE and R² are regression metrics; silhouette is for clustering.")
    q("ai_q4", ai220, mei, "multiple_choice", "medium",
      "Which of the following are examples of unsupervised learning tasks? (Select all that apply.)",
      [("Clustering customers into segments", True), ("Dimensionality reduction with PCA", True),
       ("Predicting house prices from labelled sales", False), ("Anomaly detection using density estimation", True)],
      explanation="Clustering, PCA and density-based anomaly detection work without target labels. House price prediction is supervised regression.")
    q("ai_q5", ai220, mei, "single_choice", "medium",
      "What is the purpose of a validation set during model development?",
      [("To tune hyperparameters and compare models without touching the test set.", True),
       ("To train the final model parameters.", False), ("To store raw features before cleaning.", False),
       ("To replace the test set after deployment.", False)],
      explanation="The validation set guides model selection, keeping the test set as an unbiased final estimate.")
    q("ai_q6", ai220, mei, "short_answer", "medium",
      "Explain the bias–variance tradeoff in one or two sentences.",
      correct="A high-bias model is too simple and underfits the data, while a high-variance model is too sensitive to the training sample and overfits. Good generalisation requires balancing the two.",
      explanation="Look for underfitting vs overfitting and the idea of balancing model complexity for generalisation.")
    q("ai_q7", ai220, mei, "single_choice", "hard",
      "A model achieves 98% accuracy on the training set and 61% on the validation set. Which action is most likely to help?",
      [("Increase regularisation and simplify the model.", True),
       ("Train for many more epochs on the same data.", False),
       ("Remove the validation set.", False), ("Add more irrelevant features.", False)],
      explanation="The large train–validation gap signals overfitting (high variance). Regularisation and reduced complexity improve generalisation.")

    # SWE301 Software Engineering (7)
    q("swe_q1", swe301, daniel, "single_choice", "easy",
      "Which software development approach delivers working software in short, iterative sprints with continuous feedback?",
      [("Agile / Scrum", True), ("Waterfall", False), ("Big Bang", False), ("V-Model", False)],
      explanation="Agile teams plan and deliver in short sprints, review working software with stakeholders and adapt the backlog continuously.")
    q("swe_q2", swe301, daniel, "multiple_choice", "medium",
      "Which of the following are characteristics of a good software requirement? (Select all that apply.)",
      [("It is testable and verifiable.", True), ("It is unambiguous and specific.", True),
       ("It relies on vague words such as “fast” or “nice”.", False), ("It can be traced to design and tests.", True)],
      explanation="Good requirements are specific, testable, unambiguous and traceable. Vague words make acceptance impossible to verify.")
    q("swe_q3", swe301, daniel, "single_choice", "medium",
      "In Scrum, what is the main purpose of the daily stand-up meeting?",
      [("Synchronise the team, inspect progress and surface blockers for the sprint.", True),
       ("Approve the annual budget.", False), ("Write the final user manual.", False), ("Assign permanent salaries.", False)],
      explanation="The daily scrum is a short planning and synchronisation event focused on progress toward the sprint goal and any impediments.")
    q("swe_q4", swe301, daniel, "true_false", "medium",
      "A unit test verifies a small, isolated piece of code such as a single function or class.", correct="true",
      explanation="Unit tests are fast, isolated checks of individual functions or classes, forming the wide base of the test pyramid.")
    q("swe_q5", swe301, daniel, "single_choice", "medium",
      "Which design pattern hides data-access logic behind a collection-like interface used by business services?",
      [("Repository pattern", True), ("Observer pattern", False), ("Factory pattern", False), ("Adapter pattern", False)],
      explanation="A repository encapsulates persistence queries and returns domain objects, keeping controllers and services independent of SQL details.")
    q("swe_q6", swe301, daniel, "short_answer", "medium",
      "Explain the difference between verification and validation in software testing.",
      correct="Verification checks that the product is built correctly against its specifications (“Are we building the product right?”), while validation checks that the right product is built for user needs (“Are we building the right product?”).",
      explanation="Look for the distinction between conformance to specification (verification) and fitness for user purpose (validation).")
    q("swe_q7", swe301, daniel, "single_choice", "hard",
      "A small change in one module frequently breaks unrelated modules. Which design principle most directly addresses this problem?",
      [("High cohesion and low coupling", True), ("Hard-coding dependencies between modules", False),
       ("Combining all logic into one module", False), ("Skipping regression tests", False)],
      explanation="Loose coupling limits the ripple effect of a change; high cohesion keeps related responsibilities together within a module.")

    # DL310 Deep Learning (7)
    q("dl_q1", dl310, mei, "single_choice", "easy",
      "Which algorithm trains neural networks by propagating errors backwards through the layers?",
      [("Backpropagation", True), ("K-means clustering", False), ("Bubble sort", False), ("Binary search", False)],
      explanation="Backpropagation applies the chain rule to compute gradients of the loss with respect to each weight, layer by layer.")
    q("dl_q2", dl310, mei, "true_false", "easy",
      "Dropout randomly disables a fraction of neurons during training to reduce overfitting.", correct="true",
      explanation="By sampling different sub-networks each step, dropout prevents neurons from co-adapting too strongly and improves generalisation.")
    q("dl_q3", dl310, mei, "single_choice", "medium",
      "Which activation function is widely used in hidden layers because it helps mitigate vanishing gradients for positive inputs?",
      [("ReLU (Rectified Linear Unit)", True), ("Step function", False), ("Sign function", False), ("Identity function only", False)],
      explanation="ReLU has a constant gradient of 1 for positive inputs, which reduces vanishing gradients compared with saturating sigmoid/tanh units.")
    q("dl_q4", dl310, mei, "multiple_choice", "medium",
      "Which techniques help reduce overfitting in deep neural networks? (Select all that apply.)",
      [("Dropout", True), ("Data augmentation", True), ("L2 weight decay (regularisation)", True),
       ("Training for many more epochs on a tiny dataset", False)],
      explanation="Dropout, augmentation and weight decay constrain the model or enrich the data. Longer training on a tiny dataset usually increases overfitting.")
    q("dl_q5", dl310, mei, "single_choice", "medium",
      "What is the main role of a convolutional layer in an image model?",
      [("Detect local spatial patterns using shared filters.", True), ("Store the ground-truth labels.", False),
       ("Compute the final softmax loss only.", False), ("Randomly shuffle image pixels.", False)],
      explanation="Small learnable kernels slide across the image to detect local features such as edges, corners and textures with far fewer parameters than dense layers.")
    q("dl_q6", dl310, mei, "short_answer", "medium",
      "Explain why a validation set is used when training a deep learning model.",
      correct="The validation set is used to tune hyperparameters and compare model architectures without touching the test set. It helps detect overfitting and select a model that generalises to unseen data.",
      explanation="Look for tuning/selection without test-set leakage, overfitting detection and generalisation.")
    q("dl_q7", dl310, mei, "single_choice", "hard",
      "What makes the self-attention mechanism in a Transformer different from a recurrent network?",
      [("Each token can directly attend to all other tokens and weigh their relevance in parallel.", True),
       ("It can only look at the immediately previous token.", False),
       ("It removes the need for any training data.", False),
       ("It processes tokens strictly one at a time without parallelism.", False)],
      explanation="Self-attention computes pairwise relevance scores between all tokens, enabling long-range dependencies and parallel processing across the sequence.")

    # CS101 Introduction to Computer Science (7)
    q("cs101_q1", cs101, rachel, "single_choice", "easy",
      "Which component of a computer performs most arithmetic and logical operations?",
      [("CPU (Central Processing Unit)", True), ("RAM", False), ("Hard disk drive", False), ("Monitor", False)],
      explanation="The CPU's arithmetic logic unit executes calculations and comparisons, while RAM, disks and monitors store or display data.")
    q("cs101_q2", cs101, rachel, "single_choice", "easy",
      "What is the binary representation of the decimal number 5?",
      [("101", True), ("110", False), ("011", False), ("100", False)],
      explanation="5 = 4 + 1 = 1×2² + 0×2¹ + 1×2⁰, which is 101 in binary.")
    q("cs101_q3", cs101, rachel, "true_false", "easy",
      "RAM is volatile memory, which means its contents are lost when the computer is powered off.", correct="true",
      explanation="RAM needs power to maintain its state; storage such as an SSD or hard drive is non-volatile and keeps data without power.")
    q("cs101_q4", cs101, rachel, "multiple_choice", "medium",
      "Which of the following are examples of input devices? (Select all that apply.)",
      [("Keyboard", True), ("Mouse", True), ("Microphone", True), ("Printer", False)],
      explanation="Keyboards, mice and microphones send data into the computer; a printer is an output device.")
    q("cs101_q5", cs101, rachel, "single_choice", "medium",
      "In programming, which control structure repeats a block of code while a condition is true?",
      [("A loop", True), ("A variable", False), ("A comment", False), ("A file extension", False)],
      explanation="Loops such as while and for repeat statements until a condition becomes false or a collection is exhausted.")
    q("cs101_q6", cs101, rachel, "short_answer", "medium",
      "Describe what an algorithm is and give one example from everyday life.",
      correct="An algorithm is a finite, ordered sequence of unambiguous steps that solves a problem. For example, a recipe lists steps to prepare a dish, or a route plan lists turns needed to reach a destination.",
      explanation="Look for finite ordered steps, unambiguity and a concrete everyday example.")
    q("cs101_q7", cs101, rachel, "single_choice", "hard",
      "Which statement best describes how data travels across the internet?",
      [("It is split into packets that are routed independently and reassembled at the destination.", True),
       ("It travels as one continuous signal from sender to receiver with no splitting.", False),
       ("It is sent as one email attachment regardless of size.", False),
       ("It never leaves the sender's computer.", False)],
      explanation="Packet switching breaks messages into packets that may take different routes and are reassembled in order by the receiving device.")

    # DB230 Database Systems (7)
    q("db_q1", db230, alex, "single_choice", "easy",
      "Which key uniquely identifies each row in a relational table?",
      [("Primary key", True), ("Foreign key", False), ("Table alias", False), ("Data type", False)],
      explanation="A primary key is a column or set of columns whose values are unique and non-null for every row.")
    q("db_q2", db230, alex, "multiple_choice", "medium",
      "Which of the following are properties of a database transaction (ACID)? (Select all that apply.)",
      [("Atomicity", True), ("Consistency", True), ("Isolation", True), ("Duplication", False)],
      explanation="ACID stands for Atomicity, Consistency, Isolation and Durability; duplication is not a transaction property.")
    q("db_q3", db230, alex, "single_choice", "medium",
      "A table is in 2NF but contains a non-key column that depends on another non-key column. Which normal form does it violate?",
      [("Third Normal Form (3NF)", True), ("First Normal Form (1NF)", False), ("Second Normal Form (2NF)", False), ("None — it is already 3NF", False)],
      explanation="A transitive dependency (non-key → non-key) violates 3NF. Such a column should move to a separate table referenced by a foreign key.")
    q("db_q4", db230, alex, "true_false", "easy",
      "A foreign key in a child table references the primary key of a parent table to enforce referential integrity.", correct="true",
      explanation="Foreign keys ensure every child row points to an existing parent row and control what happens on parent update or delete.")
    q("db_q5", db230, alex, "single_choice", "medium",
      "Which SQL clause filters groups created by GROUP BY?",
      [("HAVING", True), ("WHERE", False), ("ORDER BY", False), ("FROM", False)],
      explanation="WHERE filters rows before grouping; HAVING filters aggregated groups after GROUP BY.")
    q("db_q6", db230, alex, "short_answer", "medium",
      "Explain what a foreign key is and why it is useful.",
      correct="A foreign key is a column or set of columns in one table that references the primary key of another table. It enforces referential integrity by ensuring child rows refer to existing parent rows and models relationships between tables.",
      explanation="Look for reference to a parent primary key, referential integrity and relationship modelling.")
    q("db_q7", db230, alex, "single_choice", "hard",
      "A database index is created on a frequently filtered column in a large table. What is the main trade-off?",
      [("Faster reads, but extra storage and slower writes.", True), ("Faster writes, but slower reads.", False),
       ("No effect on performance or storage.", False), ("It removes the need for a primary key.", False)],
      explanation="Indexes speed up lookups and joins but must be maintained on INSERT/UPDATE/DELETE and consume additional disk space.")

    # CYB220 Cybersecurity Fundamentals (7)
    q("cyb_q1", cyb220, rachel, "single_choice", "easy",
      "What does the “C” in the CIA triad stand for?",
      [("Confidentiality", True), ("Control", False), ("Certification", False), ("Continuity", False)],
      explanation="The CIA triad is Confidentiality, Integrity and Availability — the three core goals of information security.")
    q("cyb_q2", cyb220, rachel, "true_false", "easy",
      "Multi-factor authentication requires two or more different types of evidence to verify a user's identity.", correct="true",
      explanation="MFA combines factors such as something you know (password), something you have (phone/token) or something you are (biometrics).")
    q("cyb_q3", cyb220, rachel, "single_choice", "medium",
      "Which practice best protects user passwords stored in a database?",
      [("Hashing them with a salted algorithm such as bcrypt.", True), ("Storing them in plaintext for support staff.", False),
       ("Emailing each user's password to the administrator.", False), ("Writing them on a shared spreadsheet.", False)],
      explanation="Salted bcrypt hashes are one-way and unique per password, so a database leak does not reveal the original passwords.")
    q("cyb_q4", cyb220, rachel, "multiple_choice", "medium",
      "Which of the following are common signs of a phishing email? (Select all that apply.)",
      [("An urgent threat demanding immediate action.", True),
       ("A sender domain that imitates a trusted organisation.", True),
       ("An unexpected attachment or login link.", True),
       ("The message always uses the exact official domain and never requests credentials.", False)],
      explanation="Phishing messages create urgency, spoof trusted senders and lure users into clicking links, opening attachments or revealing credentials.")
    q("cyb_q5", cyb220, rachel, "single_choice", "medium",
      "Which protocol encrypts web traffic between a browser and a server?",
      [("HTTPS (HTTP over TLS)", True), ("HTTP", False), ("FTP", False), ("Telnet", False)],
      explanation="HTTPS wraps HTTP in TLS, providing encryption, integrity and server authentication.")
    q("cyb_q6", cyb220, rachel, "short_answer", "medium",
      "Explain the difference between hashing and encryption.",
      correct="Hashing is a one-way function that produces a fixed-length digest and is used to verify integrity or store passwords; it cannot be reversed. Encryption is reversible with a key and protects confidentiality so authorised parties can decrypt the data.",
      explanation="Look for one-way vs reversible and the different security goals (integrity/passwords vs confidentiality).")
    q("cyb_q7", cyb220, rachel, "single_choice", "hard",
      "An attacker tricks a logged-in user's browser into sending an unwanted state-changing request to a banking site. What is this attack called?",
      [("Cross-Site Request Forgery (CSRF)", True), ("SQL injection", False), ("Denial of service", False), ("Brute-force password guessing", False)],
      explanation="CSRF abuses the browser's automatically attached credentials (such as cookies) to submit an unintended request; anti-CSRF tokens or SameSite cookies mitigate it.")

    db.session.flush()

    # ------------------------------------------------------------------
    # 5. Exams + exam questions
    # ------------------------------------------------------------------
    cs201_quiz1 = _exam(
        cs201, "Quiz 1: Complexity & Linear Structures", now - timedelta(days=12), now - timedelta(days=5),
        30, 60, "closed", True,
        [(questions["cs201_q1"], 5), (questions["cs201_q2"], 5), (questions["cs201_q3"], 10), (questions["cs201_q5"], 5)],
        description="A short diagnostic quiz covering Big-O notation, stacks, linked lists and queues. Review your answers after the quiz closes.",
    )
    cs201_midterm = _exam(
        cs201, "Midterm Exam: Data Structures & Algorithms", now - timedelta(hours=6), now + timedelta(days=5),
        60, 70, "published", True,
        [(questions["cs201_q1"], 5), (questions["cs201_q4"], 5), (questions["cs201_q6"], 5),
         (questions["cs201_q7"], 10), (questions["cs201_q8"], 10), (questions["cs201_q9"], 5), (questions["cs201_q10"], 5)],
        description="Covers weeks 1–5: complexity, linear structures, hash tables, trees, graphs and sorting. Includes one short-answer question graded by your instructor.",
        results_released=False,
    )
    cs201_final = _exam(
        cs201, "Final Exam: Algorithms in Practice", now + timedelta(days=6), now + timedelta(days=6, hours=2),
        90, 60, "published", True,
        [(questions["cs201_q2"], 5), (questions["cs201_q3"], 10), (questions["cs201_q5"], 5),
         (questions["cs201_q6"], 5), (questions["cs201_q8"], 10), (questions["cs201_q9"], 5), (questions["cs201_q10"], 5)],
        description="Cumulative final exam covering stacks, linked lists, hashing, trees, graphs and sorting, with one short-answer design question.",
    )
    cs305_test = _exam(
        cs305, "HTTP & REST Fundamentals Test", now - timedelta(days=1), now + timedelta(days=6),
        30, 60, "published", True,
        [(questions["cs305_q1"], 5), (questions["cs305_q2"], 5), (questions["cs305_q3"], 5),
         (questions["cs305_q4"], 10), (questions["cs305_q7"], 5)],
        description="Check your understanding of REST resources, status codes, JWT authentication and React list rendering.",
    )
    ds210_quiz = _exam(
        ds210, "Python Basics Quiz", now - timedelta(days=9), now - timedelta(days=2),
        25, 60, "closed", True,
        [(questions["ds210_q1"], 5), (questions["ds210_q2"], 5), (questions["ds210_q4"], 5), (questions["ds210_q5"], 5)],
        description="A quick check of pandas fundamentals and supervised learning vocabulary.",
    )
    ds210_midterm = _exam(
        ds210, "Data Science Midterm", now - timedelta(hours=8), now + timedelta(days=4),
        45, 60, "published", True,
        [(questions["ds210_q2"], 5), (questions["ds210_q3"], 10), (questions["ds210_q4"], 5),
         (questions["ds210_q5"], 5), (questions["ds210_q6"], 10), (questions["ds210_q7"], 5)],
        description="Covers data wrangling, exploratory analysis and the first steps of the modelling workflow.",
    )
    ma110_quiz = _exam(
        ma110, "Limits & Derivatives Quiz", now + timedelta(days=2), now + timedelta(days=6),
        30, 60, "published", True,
        [(questions["ma110_q1"], 5), (questions["ma110_q2"], 5), (questions["ma110_q3"], 5),
         (questions["ma110_q4"], 5), (questions["ma110_q5"], 10), (questions["ma110_q7"], 5)],
        description="Short quiz on limits, continuity, differentiation rules and even/odd functions.",
    )
    lang_checkpoint = _exam(
        lang101, "Midterm: Academic Writing Checkpoint", now - timedelta(hours=6), now + timedelta(days=3),
        40, 60, "published", True,
        [(questions["lang_q1"], 5), (questions["lang_q2"], 10), (questions["lang_q3"], 5),
         (questions["lang_q4"], 5), (questions["lang_q5"], 10), (questions["lang_q6"], 5)],
        description="Assess your understanding of thesis statements, paragraph cohesion, academic style and ethical source use.",
    )
    bus_quiz = _exam(
        bus150, "Midterm: Marketing Foundations", now - timedelta(hours=9), now + timedelta(days=4),
        30, 60, "published", False,
        [(questions["bus_q1"], 5), (questions["bus_q2"], 10), (questions["bus_q3"], 5),
         (questions["bus_q4"], 5), (questions["bus_q5"], 5), (questions["bus_q6"], 10)],
        description="Covers the marketing mix, SEO, funnel metrics and the AIDA framework. Correct answers are hidden until the window closes.",
    )
    ai_quiz = _exam(
        ai220, "Midterm: Machine Learning Fundamentals", now - timedelta(days=1), now + timedelta(days=5),
        35, 65, "published", True,
        [(questions["ai_q1"], 5), (questions["ai_q2"], 5), (questions["ai_q3"], 5),
         (questions["ai_q4"], 10), (questions["ai_q5"], 5), (questions["ai_q7"], 5)],
        description="Covers learning paradigms, evaluation metrics, the validation split and overfitting.",
    )
    # ---- Midterm & Final exams for every other published course ----------
    cs305_midterm = _exam(
        cs305, "Midterm Exam: Full-Stack Architecture & APIs", now - timedelta(days=2), now + timedelta(days=5),
        45, 60, "published", True,
        [(questions["cs305_q1"], 5), (questions["cs305_q2"], 5), (questions["cs305_q3"], 5),
         (questions["cs305_q4"], 10), (questions["cs305_q5"], 5), (questions["cs305_q6"], 10)],
        description="Midterm covering HTTP/REST, JWT authentication, password hashing, React hooks and the difference between authentication and authorization.",
    )
    cs305_final = _exam(
        cs305, "Final Exam: Full-Stack Capstone", now + timedelta(days=9), now + timedelta(days=9, hours=2),
        60, 60, "published", True,
        [(questions["cs305_q2"], 5), (questions["cs305_q3"], 5), (questions["cs305_q4"], 10),
         (questions["cs305_q5"], 5), (questions["cs305_q6"], 10), (questions["cs305_q7"], 5)],
        description="Final exam covering status codes, JWT handling, password storage, React hooks and list reconciliation.",
    )
    ds210_final = _exam(
        ds210, "Final Exam: Data Science", now + timedelta(days=8), now + timedelta(days=8, hours=2),
        50, 60, "published", True,
        [(questions["ds210_q1"], 5), (questions["ds210_q2"], 5), (questions["ds210_q4"], 5),
         (questions["ds210_q5"], 5), (questions["ds210_q6"], 10), (questions["ds210_q7"], 5)],
        description="Final exam covering pandas DataFrames, missing values, data splitting and visualisation of skewed data.",
    )
    ma110_midterm = _exam(
        ma110, "Midterm Exam: Calculus I", now - timedelta(hours=3), now + timedelta(days=5),
        45, 60, "published", True,
        [(questions["ma110_q1"], 5), (questions["ma110_q2"], 5), (questions["ma110_q3"], 5),
         (questions["ma110_q4"], 5), (questions["ma110_q5"], 10), (questions["ma110_q6"], 10)],
        description="Midterm on limits, continuity, basic derivative rules and the chain rule.",
    )
    ma110_final = _exam(
        ma110, "Final Exam: Calculus I", now + timedelta(days=10), now + timedelta(days=10, hours=2),
        60, 60, "published", True,
        [(questions["ma110_q1"], 5), (questions["ma110_q3"], 5), (questions["ma110_q4"], 5),
         (questions["ma110_q5"], 10), (questions["ma110_q6"], 10), (questions["ma110_q7"], 5)],
        description="Cumulative final covering differentiation, even functions, the chain rule and definite integrals.",
    )
    lang_final = _exam(
        lang101, "Final Exam: Academic Writing", now + timedelta(days=7), now + timedelta(days=7, hours=2),
        50, 60, "published", True,
        [(questions["lang_q1"], 5), (questions["lang_q2"], 10), (questions["lang_q3"], 5),
         (questions["lang_q4"], 5), (questions["lang_q5"], 10), (questions["lang_q6"], 5)],
        description="Final exam assessing thesis statements, academic style, citation ethics, paraphrasing and paragraph cohesion.",
    )
    bus_final = _exam(
        bus150, "Final Exam: Digital Marketing Strategy", now + timedelta(days=9), now + timedelta(days=9, hours=2),
        45, 60, "published", True,
        [(questions["bus_q1"], 5), (questions["bus_q2"], 10), (questions["bus_q3"], 5),
         (questions["bus_q4"], 5), (questions["bus_q5"], 5), (questions["bus_q6"], 10)],
        description="Final exam covering the marketing mix, campaign metrics, SEO, AIDA and content marketing.",
    )
    ai_final = _exam(
        ai220, "Final Exam: Applied Machine Learning", now + timedelta(days=8), now + timedelta(days=8, hours=2),
        45, 60, "published", True,
        [(questions["ai_q1"], 5), (questions["ai_q2"], 5), (questions["ai_q3"], 5),
         (questions["ai_q4"], 10), (questions["ai_q5"], 5), (questions["ai_q7"], 5)],
        description="Final exam covering supervised and unsupervised learning, validation, overfitting and regularisation.",
    )
    swe_midterm = _exam(
        swe301, "Midterm Exam: Software Engineering", now - timedelta(days=1), now + timedelta(days=5),
        50, 60, "published", True,
        [(questions["swe_q1"], 5), (questions["swe_q2"], 10), (questions["swe_q3"], 5),
         (questions["swe_q4"], 5), (questions["swe_q5"], 5), (questions["swe_q6"], 10)],
        description="Midterm covering agile delivery, requirements quality, Scrum events, unit testing, the repository pattern and verification versus validation.",
    )
    swe_final = _exam(
        swe301, "Final Exam: Software Engineering", now + timedelta(days=9), now + timedelta(days=9, hours=2),
        60, 60, "published", True,
        [(questions["swe_q1"], 5), (questions["swe_q2"], 10), (questions["swe_q3"], 5),
         (questions["swe_q4"], 5), (questions["swe_q6"], 10), (questions["swe_q7"], 5)],
        description="Final exam covering agile values, testable requirements, Scrum, unit testing, verification/validation and coupling/cohesion.",
    )
    swe_draft = _exam(
        swe301, "SWE301 Project Defence (Draft)", now + timedelta(days=14), now + timedelta(days=14, hours=2),
        45, 60, "draft", True,
        [(questions["swe_q4"], 5), (questions["swe_q6"], 10)],
        description="Draft assessment for the team project defence. Add more questions from the bank and publish when the rubric is finalized.",
    )
    dl_midterm = _exam(
        dl310, "Midterm Exam: Deep Learning", now - timedelta(hours=5), now + timedelta(days=6),
        50, 60, "published", True,
        [(questions["dl_q1"], 5), (questions["dl_q2"], 5), (questions["dl_q3"], 5),
         (questions["dl_q4"], 10), (questions["dl_q5"], 5), (questions["dl_q6"], 10)],
        description="Midterm on backpropagation, dropout, activation functions, regularisation, convolutions and validation sets.",
    )
    dl_final = _exam(
        dl310, "Final Exam: Deep Learning", now + timedelta(days=10), now + timedelta(days=10, hours=2),
        60, 60, "published", True,
        [(questions["dl_q1"], 5), (questions["dl_q2"], 5), (questions["dl_q4"], 10),
         (questions["dl_q5"], 5), (questions["dl_q6"], 10), (questions["dl_q7"], 5)],
        description="Final exam on training deep networks, regularisation, CNNs, validation and self-attention in Transformers.",
    )
    cs101_midterm = _exam(
        cs101, "Midterm Exam: Introduction to Computer Science", now - timedelta(days=2), now + timedelta(days=5),
        40, 60, "published", True,
        [(questions["cs101_q1"], 5), (questions["cs101_q2"], 5), (questions["cs101_q3"], 5),
         (questions["cs101_q4"], 10), (questions["cs101_q5"], 5), (questions["cs101_q6"], 10)],
        description="Midterm on computer hardware, binary numbers, volatile memory, input devices, loops and algorithms.",
    )
    cs101_final = _exam(
        cs101, "Final Exam: Introduction to Computer Science", now + timedelta(days=8), now + timedelta(days=8, hours=2),
        45, 60, "published", True,
        [(questions["cs101_q1"], 5), (questions["cs101_q2"], 5), (questions["cs101_q3"], 5),
         (questions["cs101_q4"], 10), (questions["cs101_q6"], 10), (questions["cs101_q7"], 5)],
        description="Final exam covering CPU and memory, binary representation, input devices, algorithms and how data travels across the internet.",
    )
    db_midterm = _exam(
        db230, "Midterm Exam: Database Systems", now - timedelta(days=1), now + timedelta(days=5),
        45, 60, "published", True,
        [(questions["db_q1"], 5), (questions["db_q2"], 10), (questions["db_q3"], 5),
         (questions["db_q4"], 5), (questions["db_q5"], 5), (questions["db_q6"], 10)],
        description="Midterm on keys, ACID transactions, normalisation, foreign keys, HAVING and referential integrity.",
    )
    db_final = _exam(
        db230, "Final Exam: Database Systems", now + timedelta(days=9), now + timedelta(days=9, hours=2),
        50, 60, "published", True,
        [(questions["db_q1"], 5), (questions["db_q2"], 10), (questions["db_q3"], 5),
         (questions["db_q4"], 5), (questions["db_q6"], 10), (questions["db_q7"], 5)],
        description="Final exam covering primary keys, ACID, 3NF, foreign keys, index trade-offs and referential integrity.",
    )
    cyb_midterm = _exam(
        cyb220, "Midterm Exam: Cybersecurity Fundamentals", now - timedelta(hours=4), now + timedelta(days=6),
        40, 60, "published", True,
        [(questions["cyb_q1"], 5), (questions["cyb_q2"], 5), (questions["cyb_q3"], 5),
         (questions["cyb_q4"], 10), (questions["cyb_q5"], 5), (questions["cyb_q6"], 10)],
        description="Midterm on the CIA triad, MFA, password hashing, phishing indicators, HTTPS/TLS and hashing versus encryption.",
    )
    cyb_final = _exam(
        cyb220, "Final Exam: Cybersecurity Fundamentals", now + timedelta(days=10), now + timedelta(days=10, hours=2),
        45, 60, "published", True,
        [(questions["cyb_q1"], 5), (questions["cyb_q2"], 5), (questions["cyb_q3"], 5),
         (questions["cyb_q4"], 10), (questions["cyb_q6"], 10), (questions["cyb_q7"], 5)],
        description="Final exam covering security goals, authentication, secure password storage, phishing, hashing and CSRF.",
    )
    db.session.flush()

    # ------------------------------------------------------------------
    # 6. Attempts (auto-graded & pending manual grading)
    # ------------------------------------------------------------------
    # CS201 Quiz 1 (total 25; objective only)
    cs201_quiz1_submit = cs201_quiz1.end_at - timedelta(hours=3)
    _attempt(cs201_quiz1, elena, {"cs201_q1", "cs201_q2", "cs201_q3", "cs201_q5"}, cs201_quiz1_submit)
    for student, correct, offset in [
        (liam, {"cs201_q1", "cs201_q2", "cs201_q5"}, 4),
        (aisha, {"cs201_q1", "cs201_q2", "cs201_q3", "cs201_q5"}, 5),
        (noah, {"cs201_q1", "cs201_q2", "cs201_q5"}, 6),
        (sofia, {"cs201_q2", "cs201_q3", "cs201_q5"}, 7),
        (arjun, {"cs201_q1", "cs201_q2", "cs201_q3", "cs201_q5"}, 8),
        (kenji, {"cs201_q1", "cs201_q2", "cs201_q3"}, 9),
        (grace, {"cs201_q1", "cs201_q2", "cs201_q3", "cs201_q5"}, 10),
    ]:
        _attempt(cs201_quiz1, student, correct, cs201_quiz1_submit - timedelta(hours=offset))

    # CS201 Midterm (total 45; includes short answer q8 = 10 pts)
    short_q8 = {
        "strong": "A circular queue wraps the rear pointer back to index 0 when it reaches the end of the array. That reuses slots freed at the front, keeps enqueue and dequeue at O(1), and avoids shifting every element.",
        "good": "A circular queue reuses free slots at the front by wrapping pointers around, so operations stay O(1) and it avoids false overflow without shifting elements.",
        "ok": "A circular queue connects the end back to the start so it can reuse free spaces and avoid wasting memory at the front.",
        "pending1": "A circular queue reuses free slots by wrapping the rear pointer around to the beginning. This keeps enqueue and dequeue at O(1) and prevents false overflow.",
        "pending2": "Because it wraps around, the queue can reuse slots that were removed from the front instead of shifting all elements, which makes operations faster.",
    }
    cs201_midterm_correct = {"cs201_q1", "cs201_q4", "cs201_q6", "cs201_q7", "cs201_q9", "cs201_q10"}
    _attempt(
        cs201_midterm, liam, {"cs201_q1", "cs201_q4", "cs201_q6", "cs201_q7", "cs201_q9", "cs201_q10"},
        now - timedelta(hours=3), short_plan={questions["cs201_q8"].id: short_q8["pending1"]},
        tab_switch_count=1,
    )
    _attempt(
        cs201_midterm, aisha, {"cs201_q1", "cs201_q4", "cs201_q6", "cs201_q7", "cs201_q9"},
        now - timedelta(hours=5), short_plan={questions["cs201_q8"].id: short_q8["strong"]},
        short_grades={questions["cs201_q8"].id: 9},
        feedback="Excellent use of O(1) language. Add a brief note about false overflow to make the answer complete.",
    )
    _attempt(
        cs201_midterm, noah, {"cs201_q1", "cs201_q4", "cs201_q6", "cs201_q7", "cs201_q10"},
        now - timedelta(hours=6), short_plan={questions["cs201_q8"].id: short_q8["good"]},
        short_grades={questions["cs201_q8"].id: 8},
        feedback="Clear explanation of circular reuse. Mention that enqueue and dequeue remain O(1).",
    )
    _attempt(
        cs201_midterm, sofia, {"cs201_q1", "cs201_q6", "cs201_q7", "cs201_q10"},
        now - timedelta(hours=7), short_plan={questions["cs201_q8"].id: short_q8["ok"]},
        short_grades={questions["cs201_q8"].id: 6},
        feedback="The main idea is right. Explain how the rear pointer wraps around and why operations stay O(1).",
    )
    _attempt(
        cs201_midterm, arjun, cs201_midterm_correct,
        now - timedelta(hours=8), short_plan={questions["cs201_q8"].id: short_q8["strong"]},
        short_grades={questions["cs201_q8"].id: 10},
        feedback="Outstanding answer — concise and technically complete.",
    )
    _attempt(
        cs201_midterm, kenji, {"cs201_q1", "cs201_q4", "cs201_q6", "cs201_q9", "cs201_q10"},
        now - timedelta(hours=9), short_plan={questions["cs201_q8"].id: short_q8["ok"]},
        short_grades={questions["cs201_q8"].id: 6},
        feedback="Good start. Revisit how a circular queue avoids shifting elements.",
    )
    _attempt(
        cs201_midterm, grace, {"cs201_q1", "cs201_q4", "cs201_q6", "cs201_q9", "cs201_q10"},
        now - timedelta(hours=1), short_plan={questions["cs201_q8"].id: short_q8["pending2"]},
        tab_switch_count=2,
    )

    # CS305 test (total 30; objective only)
    cs305_submit = now - timedelta(hours=20)
    _attempt(cs305_test, liam, {"cs305_q1", "cs305_q2", "cs305_q3", "cs305_q4", "cs305_q7"}, cs305_submit)
    _attempt(cs305_test, noah, {"cs305_q1", "cs305_q2", "cs305_q3", "cs305_q7"}, cs305_submit - timedelta(hours=1))
    _attempt(cs305_test, kenji, {"cs305_q2", "cs305_q3", "cs305_q4", "cs305_q7"}, cs305_submit - timedelta(hours=2))
    _attempt(cs305_test, lucas, {"cs305_q1", "cs305_q2", "cs305_q3"}, cs305_submit - timedelta(hours=3))
    _attempt(cs305_test, grace, {"cs305_q1", "cs305_q2", "cs305_q3", "cs305_q4", "cs305_q7"}, cs305_submit - timedelta(hours=4))

    # DS210 Python Basics Quiz (total 20; objective only)
    ds_quiz_submit = ds210_quiz.end_at - timedelta(hours=2)
    _attempt(ds210_quiz, elena, {"ds210_q1", "ds210_q4", "ds210_q5"}, ds_quiz_submit)
    _attempt(ds210_quiz, aisha, {"ds210_q1", "ds210_q2", "ds210_q4", "ds210_q5"}, ds_quiz_submit - timedelta(hours=1))
    _attempt(ds210_quiz, sofia, {"ds210_q1", "ds210_q2", "ds210_q4"}, ds_quiz_submit - timedelta(hours=2))
    _attempt(ds210_quiz, fatima, {"ds210_q1", "ds210_q2", "ds210_q4", "ds210_q5"}, ds_quiz_submit - timedelta(hours=3))
    _attempt(ds210_quiz, maya, {"ds210_q1", "ds210_q2", "ds210_q5"}, ds_quiz_submit - timedelta(hours=4))
    _attempt(ds210_quiz, grace, {"ds210_q1", "ds210_q2", "ds210_q4", "ds210_q5"}, ds_quiz_submit - timedelta(hours=5))

    # DS210 Midterm (total 40; short answer q6 = 10 pts)
    short_ds = {
        "strong": "The training set is used to fit the model parameters, while the test set estimates how well the model generalises to unseen data. Keeping the test set untouched prevents optimistic performance estimates and helps detect overfitting.",
        "good": "We train on the training set and evaluate on the test set to see how the model performs on data it has not seen before, which helps us detect overfitting.",
        "ok": "Splitting the data lets us train on one part and test the model on another part so we know if it works on new data.",
        "pending1": "Training data is used to fit the model, and the test set estimates performance on unseen examples. A separate test set prevents overly optimistic results and helps detect overfitting.",
        "pending2": "The training set teaches the model, while the test set checks generalisation on unseen data so we can detect overfitting and data leakage.",
    }
    ds210_midterm_obj = {"ds210_q2", "ds210_q3", "ds210_q4", "ds210_q5", "ds210_q7"}
    _attempt(
        ds210_midterm, elena, {"ds210_q2", "ds210_q3", "ds210_q4", "ds210_q7"},
        now - timedelta(hours=2), short_plan={questions["ds210_q6"].id: short_ds["pending1"]},
    )
    _attempt(
        ds210_midterm, aisha, ds210_midterm_obj, now - timedelta(hours=3),
        short_plan={questions["ds210_q6"].id: short_ds["strong"]},
        short_grades={questions["ds210_q6"].id: 9},
        feedback="Very strong answer. You could add one sentence about hyperparameter tuning on a separate validation set.",
    )
    _attempt(
        ds210_midterm, sofia, {"ds210_q3", "ds210_q4", "ds210_q5", "ds210_q7"}, now - timedelta(hours=4),
        short_plan={questions["ds210_q6"].id: short_ds["good"]},
        short_grades={questions["ds210_q6"].id: 8},
        feedback="Clear and accurate. Remember that the test set should not be used repeatedly for model selection.",
    )
    _attempt(
        ds210_midterm, fatima, ds210_midterm_obj, now - timedelta(hours=5),
        short_plan={questions["ds210_q6"].id: short_ds["strong"]},
        short_grades={questions["ds210_q6"].id: 10},
        feedback="Excellent — precise and complete.",
    )
    _attempt(
        ds210_midterm, kenji, {"ds210_q2", "ds210_q3", "ds210_q4", "ds210_q5"}, now - timedelta(hours=6),
        short_plan={questions["ds210_q6"].id: short_ds["good"]},
        short_grades={questions["ds210_q6"].id: 8},
        feedback="Good explanation. Mention generalisation explicitly next time.",
    )
    _attempt(
        ds210_midterm, maya, {"ds210_q2", "ds210_q3", "ds210_q5", "ds210_q7"}, now - timedelta(hours=7),
        short_plan={questions["ds210_q6"].id: short_ds["ok"]},
        short_grades={questions["ds210_q6"].id: 7},
        feedback="Core idea present. Expand on how the test set helps detect overfitting.",
    )
    _attempt(
        ds210_midterm, liam, ds210_midterm_obj, now - timedelta(hours=4),
        short_plan={questions["ds210_q6"].id: short_ds["pending2"]}, tab_switch_count=1,
    )

    # LANG101 Checkpoint (total 40; short answer q5 = 10 pts)
    short_lang = {
        "strong": "According to Chen (2024), online learning can be more effective than traditional face-to-face instruction.",
        "good": "Chen (2024) argues that online learning is more effective than face-to-face learning.",
        "ok": "Chen (2024) says online learning is better than face-to-face learning.",
    }
    _attempt(
        lang_checkpoint, aisha, {"lang_q1", "lang_q2", "lang_q3", "lang_q4", "lang_q6"}, now - timedelta(hours=4),
        short_plan={questions["lang_q5"].id: short_lang["strong"]},
        short_grades={questions["lang_q5"].id: 9},
        feedback="Nice work integrating the citation smoothly. Keep the paraphrase in your own words throughout.",
    )
    _attempt(
        lang_checkpoint, chloe, {"lang_q1", "lang_q2", "lang_q3", "lang_q4", "lang_q6"}, now - timedelta(hours=3),
        short_plan={questions["lang_q5"].id: short_lang["good"]},
        short_grades={questions["lang_q5"].id: 8},
        feedback="Good reporting verb. Add a page or paragraph number if the source has one.",
    )
    _attempt(
        lang_checkpoint, fatima, {"lang_q1", "lang_q3", "lang_q4", "lang_q6"}, now - timedelta(hours=2),
        short_plan={questions["lang_q5"].id: short_lang["ok"]},
        short_grades={questions["lang_q5"].id: 7},
        feedback="The citation is present, but the wording stays too close to the original. Practise fuller paraphrasing.",
    )
    _attempt(
        lang_checkpoint, omar, {"lang_q1", "lang_q3", "lang_q4", "lang_q6"}, now - timedelta(hours=2, minutes=30),
        short_plan={questions["lang_q5"].id: short_lang["good"]},
        short_grades={questions["lang_q5"].id: 7},
        feedback="Clear rewrite. Review the features of academic writing from week 2.",
    )
    _attempt(
        lang_checkpoint, maya, {"lang_q1", "lang_q2", "lang_q4", "lang_q6"}, now - timedelta(hours=1),
        short_plan={questions["lang_q5"].id: short_lang["strong"]},
        short_grades={questions["lang_q5"].id: 8},
        feedback="Strong paraphrase and citation. Check the explanation question on cohesion.",
    )

    # BUS150 Marketing Foundations Quiz (total 40; short answer q6 = 10 pts)
    short_bus = {
        "strong": "Content marketing builds durable organic reach and trust over time, whereas paid advertising stops delivering traffic as soon as the budget runs out. Good content also supports SEO and can be reused across channels.",
        "good": "Content marketing can keep bringing in customers for a long time through search and social sharing, while paid ads only work while you keep paying.",
        "ok": "Content marketing is cheaper over time and helps build trust with the audience.",
    }
    _attempt(
        bus_quiz, aisha, {"bus_q1", "bus_q2", "bus_q3", "bus_q4", "bus_q5"}, now - timedelta(hours=6),
        short_plan={questions["bus_q6"].id: short_bus["strong"]},
        short_grades={questions["bus_q6"].id: 8},
        feedback="Good comparison of long-term value and cost. Add a brief mention of SEO to strengthen it.",
    )
    _attempt(
        bus_quiz, sofia, {"bus_q1", "bus_q3", "bus_q4", "bus_q5"}, now - timedelta(hours=5),
        short_plan={questions["bus_q6"].id: short_bus["good"]},
        short_grades={questions["bus_q6"].id: 7},
        feedback="Solid answer. Include one specific channel or metric to make it more concrete.",
    )
    _attempt(
        bus_quiz, chloe, {"bus_q1", "bus_q2", "bus_q4", "bus_q5"}, now - timedelta(hours=4),
        short_plan={questions["bus_q6"].id: short_bus["ok"]},
    )
    _attempt(
        bus_quiz, fatima, {"bus_q1", "bus_q3", "bus_q4", "bus_q5"}, now - timedelta(hours=3),
        short_plan={questions["bus_q6"].id: short_bus["strong"]},
        short_grades={questions["bus_q6"].id: 8},
        feedback="Well argued. Remember that the 4 Ps do not include People.",
    )
    _attempt(
        bus_quiz, grace, {"bus_q1", "bus_q2", "bus_q3", "bus_q4", "bus_q5"}, now - timedelta(hours=2),
        short_plan={questions["bus_q6"].id: short_bus["strong"]},
        short_grades={questions["bus_q6"].id: 9},
        feedback="Excellent answer with a clear comparison and relevant metrics.",
    )

    # AI220 Quiz (total 35; objective only)
    ai_submit = now - timedelta(hours=22)
    _attempt(ai_quiz, liam, {"ai_q1", "ai_q2", "ai_q3", "ai_q4", "ai_q5", "ai_q7"}, ai_submit)
    _attempt(ai_quiz, noah, {"ai_q1", "ai_q2", "ai_q5"}, ai_submit - timedelta(hours=1))
    _attempt(ai_quiz, arjun, {"ai_q1", "ai_q4", "ai_q5", "ai_q7"}, ai_submit - timedelta(hours=2))
    _attempt(ai_quiz, kenji, {"ai_q1", "ai_q2", "ai_q3", "ai_q4", "ai_q5", "ai_q7"}, ai_submit - timedelta(hours=3))
    _attempt(ai_quiz, lucas, {"ai_q1", "ai_q4", "ai_q7"}, ai_submit - timedelta(hours=4))
    _attempt(ai_quiz, grace, {"ai_q1", "ai_q2", "ai_q3", "ai_q5", "ai_q7"}, ai_submit - timedelta(hours=5))

    # ------------------------------------------------------------------
    # 7. Live sessions + live messages
    # ------------------------------------------------------------------
    def _live(course, title, start_at, end_at, status, code, description):
        session = LiveSession(
            course_id=course.id, teacher_id=course.teacher_id, title=title, description=description,
            start_at=start_at, end_at=end_at, status=status, meeting_code=code, created_at=start_at - timedelta(days=2),
        )
        db.session.add(session)
        db.session.flush()
        return session

    def _msg(session, user, content, kind, created_at):
        db.session.add(LiveMessage(
            session_id=session.id, user_id=user.id, content=content, message_type=kind, created_at=created_at,
        ))

    live_cs201 = _live(
        cs201, "Live Workshop: Recursion & Binary Trees", now - timedelta(minutes=25), now + timedelta(minutes=75),
        "live", "SC-7K2M9Q", "Trace recursive traversals together, then solve two BST problems step by step. Bring your questions!",
    )
    for offset, user, content, kind in [
        (24, daniel, "Welcome to today's live workshop! We will trace recursive traversals and then solve two BST problems together.", "chat"),
        (21, daniel, "Warm-up: what is the in-order traversal of a BST with keys 5, 2, 8, 1, 3?", "question"),
        (20, aisha, "It should visit the keys in sorted order: 1, 2, 3, 5, 8.", "chat"),
        (18, elena, "Is that because in-order goes left subtree, node, then right subtree?", "question"),
        (17, daniel, "Exactly, Elena. Left → node → right gives sorted order for any BST.", "answer"),
        (14, liam, "For the second problem, can we solve it iteratively with an explicit stack?", "question"),
        (12, daniel, "Yes — an explicit stack simulates the recursion. We will compare both versions in a few minutes.", "answer"),
        (11, grace, "Good morning everyone! This workshop is already making recursion feel much less mysterious.", "chat"),
        (9, noah, "The visual trace is really helpful, thank you!", "chat"),
        (6, grace, "Could you share the code template after the session?", "question"),
        (5, daniel, "Of course — I will post it under Course Materials right after the live session.", "answer"),
        (4, aisha, "I solved the first BST problem — the hint about sorted in-order traversal helped a lot!", "chat"),
        (2, elena, "Thank you everyone! The iterative version is much clearer now.", "chat"),
    ]:
        _msg(live_cs201, user, content, kind, now - timedelta(minutes=offset))

    live_ds210 = _live(
        ds210, "Live Lab: Cleaning Data with Pandas", now - timedelta(minutes=15), now + timedelta(minutes=65),
        "live", "SC-4P8X2D", "Work along with a messy real-world dataset: missing values, duplicate rows, date parsing and groupby summaries.",
    )
    for offset, user, content, kind in [
        (14, mei, "Welcome to the live lab! Open the notebook in Course Materials and load the messy_sales.csv dataset.", "chat"),
        (11, elena, "Should we drop rows with missing values or impute them first?", "question"),
        (10, mei, "Start by inspecting how many values are missing in each column. Impute only when dropping would lose too much data.", "answer"),
        (8, fatima, "The order_date column is being read as object type in my notebook.", "question"),
        (7, mei, "Use pd.to_datetime(df['order_date'], errors='coerce') and then check for unparsed values.", "answer"),
        (6, sofia, "Imputing the missing discount values with the median worked perfectly for my group.", "chat"),
        (4, grace, "The groupby summary by region works now — super clean output!", "chat"),
        (2, mei, "Great progress everyone. Next we will visualise revenue by region — share your charts when ready.", "chat"),
    ]:
        _msg(live_ds210, user, content, kind, now - timedelta(minutes=offset))

    live_cs201_review = _live(
        cs201, "Midterm Review Office Hours", now + timedelta(hours=22), now + timedelta(hours=23, minutes=30),
        "scheduled", "SC-9R3T6W", "Bring your questions about the midterm topics. We will review hash tables, BST properties and graph traversal.",
    )
    live_cs305_react = _live(
        cs305, "React State & Hooks Workshop", now - timedelta(days=2, hours=1), now - timedelta(days=2),
        "ended", "SC-2H5J8N", "Hands-on workshop building a searchable course list with useState, useEffect and custom hooks.",
    )
    for offset, user, content, kind in [
        (5, alex, "Welcome to the React workshop! We will build a searchable course list together.", "chat"),
        (18, liam, "Should the search filter run on every render or only when the query changes?", "question"),
        (20, alex, "Use useMemo when the filtering is expensive; otherwise filtering during render is perfectly fine for small lists.", "answer"),
        (42, grace, "useEffect cleanup for the debounce timer makes sense now, thank you!", "chat"),
    ]:
        _msg(live_cs305_react, user, content, kind,
             now - timedelta(days=2, hours=1) + timedelta(minutes=offset))

    _live(ds210, "Data Storytelling with Charts", now + timedelta(days=2), now + timedelta(days=2, hours=1, minutes=30),
          "scheduled", "SC-6B1V4C", "Turn exploratory charts into a clear narrative: choosing chart types, annotating insights and presenting to stakeholders.")
    _live(ma110, "Weekly Tutorial: Limits & Continuity", now + timedelta(days=1), now + timedelta(days=1, hours=1),
          "scheduled", "SC-8M3Z5L", "Small-group tutorial on one-sided limits, indeterminate forms and continuity checks.")
    _live(lang101, "Essay Feedback Clinic", now + timedelta(days=3), now + timedelta(days=3, hours=1),
          "scheduled", "SC-3F7Y9H", "Bring a body paragraph for live feedback on thesis alignment, evidence and cohesion.")
    _live(bus150, "Campaign Pitch Review", now + timedelta(days=4), now + timedelta(days=4, hours=1),
          "scheduled", "SC-5Q2D8R", "Teams present a one-minute campaign concept and receive structured feedback from peers and the instructor.")
    _live(ai220, "Model Evaluation Q&A", now + timedelta(days=5), now + timedelta(days=5, hours=1),
          "scheduled", "SC-1N6X3K", "Open Q&A on train/validation/test splits, cross-validation, precision/recall and regularisation.")

    live_swe = _live(
        swe301, "Live Workshop: Agile Requirements & User Stories", now - timedelta(minutes=20), now + timedelta(minutes=80),
        "live", "SC-4AG1LE", "Turn a vague product idea into testable user stories with acceptance criteria. Bring your project backlog!",
    )
    for offset, user, content, kind in [
        (19, daniel, "Welcome to the Software Engineering workshop! We will rewrite vague requirements into testable user stories together.", "chat"),
        (16, daniel, "Warm-up: turn “the app should be fast” into a measurable non-functional requirement.", "question"),
        (14, elena, "Search results should load in under 2 seconds for 95% of requests with 100 concurrent users.", "chat"),
        (12, arjun, "Is that a performance requirement or a constraint?", "question"),
        (11, daniel, "It is a non-functional performance requirement — and it is testable because we can measure it.", "answer"),
        (8, grace, "Our group wrote acceptance criteria with Given/When/Then and it made the story much clearer.", "chat"),
        (5, noah, "Should every user story have at least one acceptance criterion?", "question"),
        (4, daniel, "Yes — if we cannot verify it, it is not ready for the sprint. We will review examples in a moment.", "answer"),
    ]:
        _msg(live_swe, user, content, kind, now - timedelta(minutes=offset))

    _live(dl310, "Live Lab: Building Your First Neural Network", now + timedelta(days=1), now + timedelta(days=1, hours=2),
          "scheduled", "SC-8DL2NN", "Code along in PyTorch: load a dataset, define a two-layer network, train with Adam and inspect the loss curve.")
    _live(cs101, "Live Tutorial: How Computers Represent Data", now + timedelta(days=2), now + timedelta(days=2, hours=1),
          "scheduled", "SC-5CS1B1", "Binary numbers, text encoding and image pixels explained with live demonstrations and Q&A.")
    _live(db230, "Live Clinic: Database Schema Design & 3NF", now + timedelta(days=3), now + timedelta(days=3, hours=1),
          "scheduled", "SC-6DB3NF", "Bring an ER diagram from your project and we will normalise it together to Third Normal Form.")
    _live(cyb220, "Security Case Study: Anatomy of a Phishing Attack", now + timedelta(days=4), now + timedelta(days=4, hours=1),
          "scheduled", "SC-2CYB4U", "Walk through a realistic phishing email, identify the red flags and discuss reporting and response.")

    # ------------------------------------------------------------------
    # 8. Announcements
    # ------------------------------------------------------------------
    def _ann(course, author, title, content, created_at):
        db.session.add(Announcement(
            course_id=course.id, author_id=author.id, title=title, content=content,
            created_at=created_at, updated_at=created_at,
        ))

    _ann(cs201, daniel, "Live workshop today: Recursion & Binary Trees",
         "Join the live workshop at 4:00 PM in the Live Sessions tab. We will trace recursive traversals and work through two BST problems. Please review week 4 materials before joining.",
         now - timedelta(hours=4))
    _ann(cs201, daniel, "Midterm exam window is now open",
         "The midterm exam is open until the end of the week. You have 60 minutes once you start, and the exam includes one short-answer question. Make sure you have reviewed weeks 1–5 before starting.",
         now - timedelta(days=1))
    _ann(cs201, daniel, "Welcome to CS201 — how to succeed this semester",
         "Welcome everyone! Each week you will find lecture notes, a short quiz and a live workshop here. Start with the week 1 chapter, attempt Quiz 1 before Friday, and post questions in the discussion board.",
         now - timedelta(days=10))
    _ann(cs305, alex, "REST API checklist for your project",
         "Before the next studio session, make sure your API returns consistent JSON envelopes and correct HTTP status codes (200, 201, 400, 401, 403, 404, 409). Bring a working curl request for at least two endpoints.",
         now - timedelta(days=2))
    _ann(cs305, alex, "React workshop recording and starter code",
         "The starter code from the React workshop is now available in Course Materials. Remember: components should stay small, and side effects belong in useEffect.",
         now - timedelta(hours=20))
    _ann(ds210, mei, "Data Science Midterm is live",
         "The midterm is available now and closes in four days. It covers pandas operations, exploratory analysis and model evaluation. You may use one handwritten summary sheet.",
         now - timedelta(hours=7))
    _ann(ds210, mei, "Live lab today: Cleaning Data with Pandas",
         "We will work through a messy sales dataset together. Bring your laptop and the notebook from week 2 — we start with missing values and date parsing.",
         now - timedelta(hours=3))
    _ann(ma110, james, "Problem set 4 posted",
         "Problem set 4 on limits and continuity is available. Submit your written solutions at the start of Thursday's tutorial. Show all working clearly.",
         now - timedelta(days=2))
    _ann(ma110, james, "Quiz window opens in two days",
         "Our first quiz will open in two days and stay open for four days. It takes 30 minutes and covers differentiation rules and even/odd functions.",
         now - timedelta(days=1))
    _ann(lang101, sophia, "Academic Writing Checkpoint is open",
         "Complete the writing checkpoint before the weekend. Focus on thesis statements, cohesion and ethical source use. Short answers are reviewed by me within 48 hours.",
         now - timedelta(hours=6))
    _ann(lang101, sophia, "Peer review pairs for week 3",
         "Check the discussion board for your peer review partner. Exchange drafts by Wednesday and leave two strengths plus one improvement suggestion.",
         now - timedelta(days=2))
    _ann(bus150, sophia, "Marketing Foundations Quiz now open",
         "The quiz covers the 4 Ps, SEO basics, the AIDA framework and funnel metrics. It is open for four days; correct answers will be released after the window closes.",
         now - timedelta(hours=8))
    _ann(ai220, mei, "Notebook 3 and quiz reminder",
         "Notebook 3 on model evaluation is posted. Remember to keep the test set untouched until your final evaluation, and complete the fundamentals quiz before the weekend.",
         now - timedelta(days=1))
    _ann(swe301, daniel, "Welcome to Software Engineering",
         "This course follows the full software lifecycle. Start with the week 1 chapter on agile values, then read the requirements engineering notes before our first live workshop.",
         now - timedelta(days=7))
    _ann(swe301, daniel, "Midterm window is open + live workshop today",
         "The Software Engineering midterm is now open for five days. Join today's live workshop on turning vague requirements into testable user stories before you attempt it.",
         now - timedelta(hours=5))
    _ann(dl310, mei, "Deep Learning midterm is live",
         "The Deep Learning midterm covers backpropagation, regularisation, convolutions and validation. It closes in six days; review weeks 1–3 and bring questions to the live lab.",
         now - timedelta(hours=6))
    _ann(dl310, mei, "PyTorch setup before the live lab",
         "Please install PyTorch and Jupyter before the live lab. The week 1 chapter links to the official beginner tutorial — run the first example so we can start coding together.",
         now - timedelta(days=2))
    _ann(cs101, rachel, "Welcome to Introduction to Computer Science",
         "No prior programming experience is needed. Read the week 1 material on computer hardware and try the binary practice in week 2 before the midterm.",
         now - timedelta(days=8))
    _ann(cs101, rachel, "Midterm is open — study guide posted",
         "The midterm is open for five days and covers hardware, binary representation, input devices, loops and algorithms. The week 1–3 chapters are your study guide.",
         now - timedelta(days=1))
    _ann(db230, alex, "Database Systems midterm is now open",
         "The midterm covers keys, ACID, normalisation, foreign keys and SQL grouping. Work through the MySQL tutorial linked in week 1 if you want extra practice.",
         now - timedelta(days=1))
    _ann(db230, alex, "Live clinic: bring your ER diagram",
         "Our next live session is a schema clinic. Post your ER diagram in the discussion board beforehand and we will normalise one or two examples live.",
         now - timedelta(hours=8))
    _ann(cyb220, rachel, "Cybersecurity midterm is open",
         "The midterm covers the CIA triad, MFA, password hashing, phishing signs, HTTPS and the difference between hashing and encryption. It closes in six days.",
         now - timedelta(hours=7))
    _ann(cyb220, rachel, "Phishing awareness week",
         "If you receive a suspicious email on campus, report it instead of clicking. Our live case study session will walk through a realistic phishing message step by step.",
         now - timedelta(days=2))

    # ------------------------------------------------------------------
    # 9. Discussions + replies
    # ------------------------------------------------------------------
    def _disc(course, author, title, content, created_at, replies=None):
        discussion = Discussion(
            course_id=course.id, author_id=author.id, title=title, content=content, created_at=created_at,
        )
        db.session.add(discussion)
        db.session.flush()
        for reply_author, reply_text, reply_time in replies or []:
            db.session.add(DiscussionReply(
                discussion_id=discussion.id, author_id=reply_author.id, content=reply_text, created_at=reply_time,
            ))
        return discussion

    _disc(cs201, elena, "How do you choose between an array and a linked list?",
          "In an interview, how do you quickly decide whether to use an array (Python list) or a linked list? I understand the complexity table but I am not sure how to reason about it out loud.",
          now - timedelta(hours=9), [
              (daniel, "Great question. Start with the operations you need most: indexed access favours arrays, frequent insertion/removal at known positions favours linked lists. Then mention memory overhead and cache locality.", now - timedelta(hours=8)),
              (liam, "Also ask whether you need to insert at the head only — a linked list makes that O(1) without resizing.", now - timedelta(hours=7)),
              (aisha, "The cache locality point is underrated. Arrays usually win in practice even when the big-O looks similar.", now - timedelta(hours=6)),
          ])
    _disc(cs201, liam, "Study group for the midterm on Thursday?",
          "Would anyone like to meet in the library on Thursday at 6 PM to work through the week 4 and 5 practice problems? I can book a study room.",
          now - timedelta(days=1), [
              (sofia, "Count me in! I will bring my notes on BST traversals.", now - timedelta(hours=22)),
              (arjun, "I am in. I can walk through the graph traversal exercises.", now - timedelta(hours=20)),
              (elena, "I would love to join as well — see you there!", now - timedelta(hours=19)),
          ])
    _disc(cs201, aisha, "Confused about amortized analysis of dynamic arrays",
          "Why is appending to a dynamic array O(1) amortized if resizing copies all elements? Can someone explain intuitively?",
          now - timedelta(days=2), [
              (daniel, "Think of it as paying a small extra cost on every cheap append to save up for the occasional expensive resize. Over n appends the total copying work is O(n), so the average per append is O(1).", now - timedelta(days=2, hours=2)),
              (grace, "The doubling is key: if the capacity grew by +1 instead, the total work would be O(n²).", now - timedelta(days=1, hours=23)),
          ])
    _disc(cs201, noah, "Best resources for practising graph traversal?",
          "I want more practice with BFS and DFS before the midterm. Which problems or visualisations do you recommend?",
          now - timedelta(days=3), [
              (kenji, "Try the graph chapter on VisuAlgo for the visual intuition, then solve the standard BFS/DFS templates without looking.", now - timedelta(days=2, hours=22)),
              (daniel, "Good suggestion. Also try tracing BFS by hand on a small graph and write down the queue at each step.", now - timedelta(days=2, hours=20)),
          ])
    _disc(ds210, sofia, "When should I use fillna vs dropna?",
          "In the messy sales dataset, some columns have only a few missing values and others have many. What is the best rule for choosing between fillna and dropna?",
          now - timedelta(hours=10), [
              (mei, "Start by measuring the missing rate per column and asking whether the value is missing at random. Keep important columns when possible, and document every imputation choice.", now - timedelta(hours=9)),
              (fatima, "For our dataset, I imputed the numeric discount column with the median and dropped only rows missing the order date.", now - timedelta(hours=8)),
          ])
    _disc(ds210, elena, "Sharing a great pandas cheat sheet",
          "I found that writing a short chain of groupby → agg → sort_values makes exploratory summaries much easier to read. Happy to share my notebook template if useful!",
          now - timedelta(days=1, hours=5), [
              (mei, "Please share it in the discussion board — it is a great habit for reproducible analysis.", now - timedelta(days=1, hours=4)),
              (grace, "Yes please! I would love to see how you structure it.", now - timedelta(days=1, hours=2)),
          ])
    _disc(cs305, grace, "JWT storage: localStorage vs httpOnly cookie?",
          "In our project we are storing the JWT in localStorage. What are the trade-offs compared with an httpOnly cookie?",
          now - timedelta(days=1), [
              (alex, "localStorage is simple for SPA demos but readable by JavaScript, so XSS can steal the token. httpOnly cookies reduce XSS risk but require CSRF protection. For this course project either is acceptable if you can explain the trade-offs.", now - timedelta(hours=20)),
              (arjun, "Also remember to never put sensitive data inside the JWT payload, since it is only base64url encoded.", now - timedelta(hours=18)),
          ])
    _disc(ma110, chloe, "Chain rule intuition?",
          "Can someone explain the chain rule in plain English? I keep mixing up where to put g'(x).",
          now - timedelta(hours=12), [
              (james, "Think of it as two gears: the outer gear turns based on the inner gear, and the inner gear turns at its own rate. So you multiply the outer rate at g(x) by the inner rate g'(x).", now - timedelta(hours=11)),
              (arjun, "Writing f(g(x)) with explicit inner u = g(x) helps me: dy/dx = dy/du · du/dx.", now - timedelta(hours=10)),
          ])
    _disc(ma110, omar, "Which topic should we prioritise for the quiz?",
          "There are six topics on the checklist. Which ones tend to appear most often in the quiz?",
          now - timedelta(days=1, hours=2), [
              (james, "Make sure you are comfortable with the power rule, derivative of sine, and checking whether a function is even or odd. Do not skip the definition of continuity.", now - timedelta(days=1, hours=1)),
          ])
    _disc(lang101, maya, "How close is too close when paraphrasing?",
          "I am practising the paraphrase exercise and I worry that my sentences still follow the original too closely. Any practical test?",
          now - timedelta(days=2), [
              (sophia, "Try covering the original, writing the idea from memory, then comparing. If more than three or four consecutive words match, rewrite again and add a citation.", now - timedelta(days=1, hours=22)),
          ])
    _disc(bus150, sofia, "Is SEO better than paid ads for a new brand?",
          "For a brand-new online store with a small budget, would you focus on SEO or paid advertising first?",
          now - timedelta(days=1, hours=6), [
              (sophia, "Early on, paid ads can buy fast feedback and traffic while SEO builds slowly. A common strategy is to use paid ads to learn which keywords convert, then invest in content for the winners.", now - timedelta(days=1, hours=5)),
          ])
    _disc(ai220, kenji, "Validation set vs cross-validation",
          "Is a single validation split enough, or should we always use k-fold cross-validation?",
          now - timedelta(days=1, hours=3), [
              (mei, "A single validation split is a reasonable start when data is plentiful. k-fold gives a more reliable estimate on small datasets at the cost of training k models. Never use the test set for either.", now - timedelta(days=1, hours=2)),
          ])
    _disc(swe301, elena, "How detailed should acceptance criteria be?",
          "Our team is writing user stories for the course project. How many acceptance criteria should one story have, and how specific should they be?",
          now - timedelta(hours=8), [
              (daniel, "Aim for the smallest set that makes the story verifiable. Each criterion should describe an observable behaviour — Given a context, When an action happens, Then a measurable outcome occurs.", now - timedelta(hours=7)),
              (arjun, "We also add one negative case per story, such as an invalid input returning a clear error message. It catches edge cases early.", now - timedelta(hours=6)),
          ])
    _disc(swe301, liam, "Kanban vs Scrum for a two-person project?",
          "Does a two-person course team need full Scrum ceremonies, or is a simple Kanban board enough?",
          now - timedelta(days=1, hours=2), [
              (daniel, "Use the principles rather than the ceremony count: a visible backlog, short iterations, a definition of done and a short weekly review. A simple Kanban board with a clear WIP limit works well for two people.", now - timedelta(days=1, hours=1)),
          ])
    _disc(dl310, kenji, "Why does ReLU reduce vanishing gradients?",
          "I understand that sigmoid squashes values, but why is ReLU's gradient better for deep networks?",
          now - timedelta(hours=10), [
              (mei, "For positive inputs ReLU's local gradient is exactly 1, so gradients do not shrink at every layer the way they do through sigmoid's derivative (at most 0.25). The trade-off is that negative units can become inactive; LeakyReLU or GELU address that.", now - timedelta(hours=9)),
              (maya, "Visualising the gradient magnitude per layer in the notebook made this click for me.", now - timedelta(hours=8)),
          ])
    _disc(cs101, sofia, "Binary numbers still confusing",
          "Could someone explain how to convert a decimal number to binary in a simple way? The place-value table in the chapter helped a little.",
          now - timedelta(hours=12), [
              (rachel, "Use repeated division by 2 and read the remainders bottom-to-top, or subtract the largest power of 2 that fits. For example 13 = 8 + 4 + 1 = 1101.", now - timedelta(hours=11)),
              (noah, "The largest-power method is fastest for me: write the powers 8,4,2,1 and mark which ones add up to your number.", now - timedelta(hours=10)),
          ])
    _disc(db230, aisha, "When is denormalisation acceptable?",
          "We normalised our project schema to 3NF. Our teacher mentioned denormalisation — when would we intentionally break 3NF?",
          now - timedelta(hours=9), [
              (alex, "When a measured read-performance need justifies the redundancy and you can keep copies consistent in one transaction. Typical examples are reporting snapshots or a cached aggregate column. Document the reason and add tests to prevent drift.", now - timedelta(hours=8)),
          ])
    _disc(cyb220, lucas, "Hashing vs encryption in one example",
          "If a website stores my password and also sends my payment details, which technique protects each one?",
          now - timedelta(hours=11), [
              (rachel, "The password is hashed with a salt (one-way) because the site only needs to verify it. Payment details must be encrypted in transit with TLS and at rest, because the system needs to read them later — and only authorised services hold the key.", now - timedelta(hours=10)),
          ])

    # ------------------------------------------------------------------
    # 10. Audit logs for admin reports
    # ------------------------------------------------------------------
    for action, entity_type, detail, created_at in [
        ("admin.user_created", "user", "Created teacher account for Mei Lin", now - timedelta(days=20, hours=3)),
        ("course.created", "course", "Created course CS201 - Data Structures & Algorithms", now - timedelta(days=18, hours=5)),
        ("exam.published", "exam", "Published exam 'Midterm Exam: Data Structures & Algorithms'", now - timedelta(days=2, hours=8)),
        ("live.started", "live_session", "Started live session 'Live Workshop: Recursion & Binary Trees'", now - timedelta(minutes=25)),
        ("live.started", "live_session", "Started live session 'Live Lab: Cleaning Data with Pandas'", now - timedelta(minutes=15)),
        ("admin.user_created", "user", "Created student account for Grace Kim", now - timedelta(days=15, hours=2)),
    ]:
        db.session.add(AuditLog(user_id=admin.id, action=action, entity_type=entity_type, detail=detail, created_at=created_at))

    db.session.commit()
    return True


if __name__ == "__main__":
    from . import create_app

    app = create_app()
    with app.app_context():
        reset = "--reset" in sys.argv
        created = ensure_seed_data(force=reset)
        print("Seed complete." if created else "Database already contains data (use --reset to recreate).")

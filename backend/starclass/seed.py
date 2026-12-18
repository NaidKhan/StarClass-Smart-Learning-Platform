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
          description="", shuffle=False):
    exam = Exam(
        course_id=course.id, teacher_id=course.teacher_id, title=title, description=description,
        start_at=start_at, end_at=end_at, duration_minutes=duration, pass_score=pass_score,
        status=status, show_answers=show_answers, shuffle_questions=shuffle, created_at=start_at - timedelta(days=3),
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
        "CS305", "Full-Stack Web Development", daniel, "Computer Science", "violet",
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
    q("cs305_q1", cs305, daniel, "single_choice", "easy",
      "Which HTTP method is normally used to update an existing resource in a RESTful API?",
      [("PUT", True), ("GET", False), ("POST", False), ("DELETE", False)],
      explanation="PUT replaces or updates the target resource. POST creates a new subordinate resource, GET reads and DELETE removes.")
    q("cs305_q2", cs305, daniel, "true_false", "easy",
      "In a REST API, a 401 status code means the request lacks valid authentication credentials.", correct="true",
      explanation="401 Unauthorized signals missing or invalid authentication. 403 Forbidden means the user is authenticated but not allowed.")
    q("cs305_q3", cs305, daniel, "single_choice", "medium",
      "Where should a JWT be sent on protected API requests?",
      [("In the Authorization header using the Bearer scheme", True),
       ("In the URL query string", False), ("Inside the request body as plain text", False),
       ("In a cookie named password", False)],
      explanation="The standard is `Authorization: Bearer <token>`. Query strings leak into logs and bodies are not conventional for credentials.")
    q("cs305_q4", cs305, daniel, "multiple_choice", "medium",
      "Which of the following are good practices for storing user passwords? (Select all that apply.)",
      [("Hash passwords with bcrypt before saving them.", True),
       ("Use a unique salt for every password.", True),
       ("Store passwords in plaintext so they can be emailed to users.", False),
       ("Never include passwords in a JWT payload.", True)],
      explanation="bcrypt salts and hashes each password. JWT payloads are only encoded, so secrets must never be placed inside them.")
    q("cs305_q5", cs305, daniel, "single_choice", "medium",
      "In React, which hook is used to perform side effects such as fetching data from an API?",
      [("useEffect", True), ("useState", False), ("useContext", False), ("useMemo", False)],
      explanation="useEffect runs after render and is the standard place for data fetching, subscriptions and timers.")
    q("cs305_q6", cs305, daniel, "short_answer", "medium",
      "What is the difference between authentication and authorization? Give one example of each.",
      correct="Authentication verifies who a user is, for example logging in with an email and password. Authorization decides what an authenticated user may do, for example only teachers can publish an exam.",
      explanation="Look for: identity verification vs permission decision, plus one concrete example of each.")
    q("cs305_q7", cs305, daniel, "single_choice", "hard",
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
    )
    cs201_final = _exam(
        cs201, "Final Exam: Algorithms in Practice (Draft)", now + timedelta(days=12), now + timedelta(days=12, hours=2),
        90, 60, "draft", True,
        [(questions["cs201_q4"], 10), (questions["cs201_q8"], 15), (questions["cs201_q9"], 10)],
        description="Cumulative final exam. This draft is still being assembled.",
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
        lang101, "Academic Writing Checkpoint", now - timedelta(hours=6), now + timedelta(days=3),
        40, 60, "published", True,
        [(questions["lang_q1"], 5), (questions["lang_q2"], 10), (questions["lang_q3"], 5),
         (questions["lang_q4"], 5), (questions["lang_q5"], 10), (questions["lang_q6"], 5)],
        description="Assess your understanding of thesis statements, paragraph cohesion, academic style and ethical source use.",
    )
    bus_quiz = _exam(
        bus150, "Marketing Foundations Quiz", now - timedelta(hours=9), now + timedelta(days=4),
        30, 60, "published", False,
        [(questions["bus_q1"], 5), (questions["bus_q2"], 10), (questions["bus_q3"], 5),
         (questions["bus_q4"], 5), (questions["bus_q5"], 5), (questions["bus_q6"], 10)],
        description="Covers the marketing mix, SEO, funnel metrics and the AIDA framework. Correct answers are hidden until the window closes.",
    )
    ai_quiz = _exam(
        ai220, "Machine Learning Fundamentals Quiz", now - timedelta(days=1), now + timedelta(days=5),
        35, 65, "published", True,
        [(questions["ai_q1"], 5), (questions["ai_q2"], 5), (questions["ai_q3"], 5),
         (questions["ai_q4"], 10), (questions["ai_q5"], 5), (questions["ai_q7"], 5)],
        description="Covers learning paradigms, evaluation metrics, the validation split and overfitting.",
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
        (5, daniel, "Welcome to the React workshop! We will build a searchable course list together.", "chat"),
        (18, liam, "Should the search filter run on every render or only when the query changes?", "question"),
        (20, daniel, "Use useMemo when the filtering is expensive; otherwise filtering during render is perfectly fine for small lists.", "answer"),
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
    _ann(cs305, daniel, "REST API checklist for your project",
         "Before the next studio session, make sure your API returns consistent JSON envelopes and correct HTTP status codes (200, 201, 400, 401, 403, 404, 409). Bring a working curl request for at least two endpoints.",
         now - timedelta(days=2))
    _ann(cs305, daniel, "React workshop recording and starter code",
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
              (daniel, "localStorage is simple for SPA demos but readable by JavaScript, so XSS can steal the token. httpOnly cookies reduce XSS risk but require CSRF protection. For this course project either is acceptable if you can explain the trade-offs.", now - timedelta(hours=20)),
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

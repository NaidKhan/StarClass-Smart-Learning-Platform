import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ApiOutlined,
  ArrowRightOutlined,
  BarChartOutlined,
  BookOutlined,
  CheckCircleFilled,
  ClockCircleOutlined,
  FileDoneOutlined,
  PlayCircleFilled,
  ReadOutlined,
  SafetyCertificateOutlined,
  SolutionOutlined,
  StarFilled,
  TeamOutlined,
  ThunderboltFilled,
  TrophyOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import Brand from '../components/Brand'
import AvatarBadge from '../components/AvatarBadge'
import CourseCover from '../components/CourseCover'
import { formatNumber, truncate } from '../utils/format'

const API_ORIGIN = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5050/api').replace(/\/api\/?$/, '')

const FALLBACK_STATS = {
  students: 0,
  teachers: 0,
  courses: 0,
  exams: 0,
  live_now: 0,
  live_sessions: 0,
  questions: 0,
}

const FEATURES = [
  {
    icon: <VideoCameraOutlined />,
    tone: 'indigo',
    title: 'Live virtual classrooms',
    text: 'Host or join live sessions with real-time chat, Q&A threads, participant lists and host controls — all inside your browser.',
  },
  {
    icon: <FileDoneOutlined />,
    tone: 'teal',
    title: 'Smart online exams',
    text: 'Timed exams with auto-grading for objective questions, a countdown timer, tab-switch tracking and manual review for short answers.',
  },
  {
    icon: <SolutionOutlined />,
    tone: 'amber',
    title: 'Reusable question bank',
    text: 'Build a searchable library of single choice, multiple choice, true/false and short-answer questions organised by course and difficulty.',
  },
  {
    icon: <BookOutlined />,
    tone: 'rose',
    title: 'Structured courses',
    text: 'Weekly chapters, learning resources, announcements and discussions keep every class organised and easy to follow.',
  },
  {
    icon: <BarChartOutlined />,
    tone: 'blue',
    title: 'Actionable analytics',
    text: 'Dashboards for every role: track progress and scores as a student, spot grading queues as a teacher, and monitor the whole school as an admin.',
  },
  {
    icon: <SafetyCertificateOutlined />,
    tone: 'emerald',
    title: 'Secure role-based access',
    text: 'JWT authentication, bcrypt password hashing and strict student, teacher and administrator permissions protect every endpoint.',
  },
]

const ROLE_CARDS = [
  {
    role: 'student',
    tone: 'indigo',
    title: 'For Students',
    lead: 'Learn at your own pace and never miss a class.',
    points: ['Enroll in courses and follow weekly chapters', 'Take timed exams and review detailed results', 'Join live sessions and ask questions in real time'],
  },
  {
    role: 'teacher',
    tone: 'teal',
    title: 'For Teachers',
    lead: 'Everything you need to run an engaging course.',
    points: ['Create courses, chapters and announcements', 'Build exams from a reusable question bank', 'Host live classes and grade short answers'],
  },
  {
    role: 'admin',
    tone: 'amber',
    title: 'For Administrators',
    lead: 'Complete visibility and control of the platform.',
    points: ['Manage student, teacher and admin accounts', 'Oversee every course, exam and live session', 'Export reports and audit every key action'],
  },
]

const STEPS = [
  { number: '01', title: 'Create your account', text: 'Sign up as a student or teacher in seconds — or explore the admin console with the demo administrator.' },
  { number: '02', title: 'Find your courses', text: 'Browse the catalog, enroll in published courses and open structured weekly learning materials.' },
  { number: '03', title: 'Learn & collaborate', text: 'Join live classes, chat with classmates and teachers, and stay on top of announcements.' },
  { number: '04', title: 'Assess & improve', text: 'Take auto-graded exams, receive feedback on short answers and track your growth over time.' },
]

export default function LandingPage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [overview, setOverview] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadOverview = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/public/overview')
      .then((res) => setOverview(res.data))
      .catch((err) => setError(err.message || 'Unable to load platform overview.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    loadOverview()
  }, [loadOverview])

  const stats = overview?.stats || FALLBACK_STATS
  const courses = overview?.featured_courses || []

  return (
    <div className="landing">
      <header className="landing-nav">
        <div className="landing-container landing-nav-inner">
          <Brand />
          <nav className="landing-links" aria-label="Landing navigation">
            <a href="#features">Features</a>
            <a href="#courses">Courses</a>
            <a href="#roles">Workspaces</a>
            <a href="#how">How it works</a>
          </nav>
          <div className="landing-nav-actions">
            {user ? (
              <Link to="/app/dashboard" className="btn btn-primary btn-sm">
                Open dashboard <ArrowRightOutlined />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn btn-ghost btn-sm">
                  Log in
                </Link>
                <Link to="/register" className="btn btn-primary btn-sm">
                  Get started <ArrowRightOutlined />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main>
        {/* Hero ------------------------------------------------------- */}
        <section className="hero">
          <div className="hero-bg-blob hero-bg-blob-one" />
          <div className="hero-bg-blob hero-bg-blob-two" />
          <div className="landing-container hero-grid">
            <div className="hero-copy">
              <span className="hero-badge">
                <StarFilled /> Smart learning platform for modern campuses
              </span>
              <h1>
                The smarter way to <span className="text-gradient">teach, learn</span> and grow.
              </h1>
              <p>
                StarClass brings your courses, exams and live classrooms together in one beautifully simple
                platform — with focused workspaces for students, teachers and administrators.
              </p>
              <div className="hero-actions">
                <Link to={user ? '/app/dashboard' : '/register'} className="btn btn-primary btn-lg">
                  {user ? 'Go to my workspace' : 'Start learning free'} <ArrowRightOutlined />
                </Link>
                <a href="#courses" className="btn btn-outline btn-lg">
                  <PlayCircleFilled /> Explore courses
                </a>
              </div>
              <div className="hero-trust">
                <div className="hero-avatar-stack">
                  {['Elena Petrova', 'Liam Zhang', 'Aisha Khan', 'Noah Williams', 'Maya Chen'].map((name, index) => (
                    <AvatarBadge
                      key={name}
                      user={{ full_name: name, avatar_color: ['violet', 'indigo', 'rose', 'teal', 'amber'][index] }}
                      size={36}
                    />
                  ))}
                </div>
                <div>
                  <div className="hero-stars">
                    {[1, 2, 3, 4, 5].map((item) => (
                      <StarFilled key={item} />
                    ))}
                    <span>4.9 / 5</span>
                  </div>
                  <p>Loved by students &amp; educators across campus</p>
                </div>
              </div>
            </div>

            <div className="hero-visual" aria-hidden="true">
              <div className="hero-ring" />
              <div className="hero-dashboard">
                <div className="hd-top">
                  <div className="hd-user">
                    <AvatarBadge user={{ full_name: 'Elena Petrova', avatar_color: 'violet' }} size={42} />
                    <div>
                      <strong>Good morning, Elena</strong>
                      <span>You have 2 classes and 1 exam today</span>
                    </div>
                  </div>
                  <span className="hd-streak">
                    <ThunderboltFilled /> 7 day streak
                  </span>
                </div>

                <div className="hd-grid">
                  <div className="hd-card hd-card-live">
                    <div className="hd-card-head">
                      <span className="live-dot" /> LIVE NOW
                    </div>
                    <strong>Data Structures & Algorithms</strong>
                    <span>Recursion & Binary Trees · Prof. Daniel Chen</span>
                    <div className="hd-card-foot">
                      <div className="hd-mini-avatars">
                        {['Liam Zhang', 'Aisha Khan', 'Noah Williams'].map((name, i) => (
                          <AvatarBadge key={name} user={{ full_name: name, avatar_color: ['indigo', 'rose', 'teal'][i] }} size={24} />
                        ))}
                      </div>
                      <span className="hd-join">Join class →</span>
                    </div>
                  </div>
                  <div className="hd-card hd-card-progress">
                    <div className="hd-card-head muted">COURSE PROGRESS</div>
                    <div className="hd-progress-row">
                      <div className="hd-progress-ring">
                        <svg viewBox="0 0 44 44" width="66" height="66">
                          <circle cx="22" cy="22" r="18" fill="none" stroke="#EEF0F8" strokeWidth="6" />
                          <circle
                            cx="22"
                            cy="22"
                            r="18"
                            fill="none"
                            stroke="#5B4BFF"
                            strokeWidth="6"
                            strokeLinecap="round"
                            strokeDasharray="113"
                            strokeDashoffset="31"
                            transform="rotate(-90 22 22)"
                          />
                        </svg>
                        <strong>72%</strong>
                      </div>
                      <div>
                        <strong>4 courses</strong>
                        <span>12 of 16 exams done</span>
                        <span>Avg. score 88%</span>
                      </div>
                    </div>
                  </div>
                  <div className="hd-card hd-card-exam">
                    <div className="hd-card-head muted">NEXT EXAM</div>
                    <strong>Python Data Science Midterm</strong>
                    <span>
                      <ClockCircleOutlined /> 45 min · 40 points
                    </span>
                    <div className="hd-bar">
                      <span style={{ width: '68%' }} />
                    </div>
                    <small>6 questions · auto + manual grading</small>
                  </div>
                  <div className="hd-card hd-card-stats">
                    <div className="hd-stat">
                      <strong>92%</strong>
                      <span>Last result</span>
                    </div>
                    <div className="hd-stat">
                      <strong>#3</strong>
                      <span>Class rank</span>
                    </div>
                    <div className="hd-stat">
                      <strong>12</strong>
                      <span>Live sessions</span>
                    </div>
                  </div>
                </div>
              </div>

              <div className="hero-float hero-float-one">
                <div className="float-icon float-icon-teal">
                  <VideoCameraOutlined />
                </div>
                <div>
                  <strong>Live class started</strong>
                  <span>Prof. Mei Lin · 28 students joined</span>
                </div>
              </div>
              <div className="hero-float hero-float-two">
                <div className="float-icon float-icon-amber">
                  <TrophyOutlined />
                </div>
                <div>
                  <strong>Exam auto-graded</strong>
                  <span>Elena scored 92% · 2 min ago</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Stats band ------------------------------------------------ */}
        <section className="stats-band">
          <div className="landing-container stats-band-grid">
            {[
              { icon: <TeamOutlined />, label: 'Active learners', value: stats.students, suffix: '+' },
              { icon: <ReadOutlined />, label: 'Expert educators', value: stats.teachers, suffix: '' },
              { icon: <BookOutlined />, label: 'Published courses', value: stats.courses, suffix: '' },
              { icon: <FileDoneOutlined />, label: 'Exams delivered', value: stats.exams, suffix: '' },
            ].map((item) => (
              <div className="stats-band-item" key={item.label}>
                <div className="stats-band-icon">{item.icon}</div>
                <div>
                  <strong>{loading ? '—' : `${formatNumber(item.value)}${item.suffix}`}</strong>
                  <span>{item.label}</span>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Features -------------------------------------------------- */}
        <section className="landing-section" id="features">
          <div className="landing-container">
            <div className="section-heading center">
              <span className="section-eyebrow">Everything in one place</span>
              <h2>Built for the way you learn today</h2>
              <p>
                From your first lecture to your final exam, StarClass gives every role the tools they need — without
                the clutter.
              </p>
            </div>
            <div className="features-grid">
              {FEATURES.map((feature) => (
                <article className="feature-card" key={feature.title}>
                  <div className={`feature-icon feature-tone-${feature.tone}`}>{feature.icon}</div>
                  <h3>{feature.title}</h3>
                  <p>{feature.text}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* Courses --------------------------------------------------- */}
        <section className="landing-section landing-section-soft" id="courses">
          <div className="landing-container">
            <div className="section-heading row">
              <div>
                <span className="section-eyebrow">Explore the catalog</span>
                <h2>Popular courses this term</h2>
                <p>Real courses from our demo campus — enroll after logging in as a student.</p>
              </div>
              <Link to={user ? '/app/courses' : '/login?next=%2Fapp%2Fcourses'} className="btn btn-outline">
                Browse all courses <ArrowRightOutlined />
              </Link>
            </div>

            {error ? (
              <div className="landing-error">
                <p>{error}</p>
                <button type="button" className="btn btn-outline btn-sm" onClick={loadOverview}>
                  Try again
                </button>
              </div>
            ) : null}

            <div className="landing-course-grid">
              {loading
                ? Array.from({ length: 6 }).map((_, index) => (
                    <div className="landing-course-card landing-course-skeleton" key={index}>
                      <div className="skeleton-block" style={{ height: 158 }} />
                      <div style={{ padding: 20 }}>
                        <div className="skeleton-line" style={{ width: '35%' }} />
                        <div className="skeleton-line" style={{ width: '85%', height: 18, marginTop: 12 }} />
                        <div className="skeleton-line" style={{ width: '100%' }} />
                        <div className="skeleton-line" style={{ width: '70%' }} />
                      </div>
                    </div>
                  ))
                : courses.map((course) => {
                    const target = user ? `/app/courses/${course.id}` : `/login?next=${encodeURIComponent(`/app/courses/${course.id}`)}`
                    return (
                      <article className="landing-course-card" key={course.id}>
                        <Link to={target} aria-label={`Open ${course.title}`}>
                          <CourseCover course={course} height={158} />
                        </Link>
                        <div className="landing-course-body">
                          <div className="landing-course-meta">
                            <span className="landing-course-code">{course.code}</span>
                            <span className="landing-course-students">
                              <TeamOutlined /> {course.stats?.students_count || 0} enrolled
                            </span>
                          </div>
                          <h3>
                            <Link to={target}>{course.title}</Link>
                          </h3>
                          <p>{truncate(course.description, 96)}</p>
                          <div className="landing-course-footer">
                            <div className="landing-course-teacher">
                              <AvatarBadge user={course.teacher} size={32} />
                              <div>
                                <strong>{course.teacher?.full_name}</strong>
                                <span>{course.category}</span>
                              </div>
                            </div>
                            <Link to={target} className="circle-arrow" aria-label={`View ${course.title}`}>
                              <ArrowRightOutlined />
                            </Link>
                          </div>
                        </div>
                      </article>
                    )
                  })}
            </div>
          </div>
        </section>

        {/* Roles ----------------------------------------------------- */}
        <section className="landing-section" id="roles">
          <div className="landing-container">
            <div className="section-heading center">
              <span className="section-eyebrow">Three focused workspaces</span>
              <h2>One platform. A tailored space for every role.</h2>
              <p>Each role gets its own navigation, permissions and dashboard — so everyone sees exactly what matters to them.</p>
            </div>
            <div className="roles-grid">
              {ROLE_CARDS.map((card) => (
                <article className={`role-card role-card-${card.tone}`} key={card.role}>
                  <div className="role-card-top">
                    <div className="role-card-icon">
                      {card.role === 'student' ? <ReadOutlined /> : card.role === 'teacher' ? <TeamOutlined /> : <SafetyCertificateOutlined />}
                    </div>
                    <h3>{card.title}</h3>
                    <p>{card.lead}</p>
                  </div>
                  <ul>
                    {card.points.map((point) => (
                      <li key={point}>
                        <CheckCircleFilled /> {point}
                      </li>
                    ))}
                  </ul>
                  <Link to={`/login?demo=${card.role}`} className="btn btn-soft">
                    Explore {card.role} workspace <ArrowRightOutlined />
                  </Link>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* How it works --------------------------------------------- */}
        <section className="landing-section landing-section-dark" id="how">
          <div className="landing-container">
            <div className="section-heading center light">
              <span className="section-eyebrow">How StarClass works</span>
              <h2>From sign-up to success in four simple steps</h2>
              <p>No complicated setup. Pick your role, join a course and start learning or teaching right away.</p>
            </div>
            <div className="steps-grid">
              {STEPS.map((step, index) => (
                <div className="step-card" key={step.number}>
                  <div className="step-number">{step.number}</div>
                  <h3>{step.title}</h3>
                  <p>{step.text}</p>
                  {index < STEPS.length - 1 ? <span className="step-connector" /> : null}
                </div>
              ))}
            </div>
            <div className="how-cta">
              <div>
                <h3>Ready to see it in action?</h3>
                <p>Try every role instantly with our demo accounts — no setup required.</p>
              </div>
              <div className="how-cta-actions">
                <Link to="/login?demo=student" className="btn btn-white">
                  Student demo
                </Link>
                <Link to="/login?demo=teacher" className="btn btn-white">
                  Teacher demo
                </Link>
                <Link to="/login?demo=admin" className="btn btn-white">
                  Admin demo
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* Quote / trust -------------------------------------------- */}
        <section className="landing-section">
          <div className="landing-container quote-grid">
            <div className="quote-card">
              <div className="quote-mark">“</div>
              <p>
                My students actually look forward to exams now. The question bank and automatic grading save me hours
                every week, and the live classroom feels like a real seminar.
              </p>
              <div className="quote-author">
                <AvatarBadge user={{ full_name: 'Daniel Chen', avatar_color: 'indigo' }} size={46} />
                <div>
                  <strong>Prof. Daniel Chen</strong>
                  <span>Associate Professor of Computer Science</span>
                </div>
              </div>
            </div>
            <div className="quote-side">
              <div className="quote-side-card">
                <div className="quote-side-icon"><ApiOutlined /></div>
                <div>
                  <strong>60+ REST API endpoints</strong>
                  <span>Documented with Swagger / OpenAPI 3.0 and tested end to end.</span>
                </div>
              </div>
              <div className="quote-side-card">
                <div className="quote-side-icon"><VideoCameraOutlined /></div>
                <div>
                  <strong>Real-time live classroom</strong>
                  <span>Chat, Q&A, participants and host controls with near real-time message polling.</span>
                </div>
              </div>
              <div className="quote-side-card">
                <div className="quote-side-icon"><BarChartOutlined /></div>
                <div>
                  <strong>Insights for every role</strong>
                  <span>Progress, pass rates and grading queues at a glance.</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Final CTA ------------------------------------------------- */}
        <section className="landing-cta">
          <div className="landing-container landing-cta-inner">
            <div>
              <h2>Your best semester starts here.</h2>
              <p>Join StarClass today — free for students and educators in our demo campus.</p>
            </div>
            <div className="landing-cta-actions">
              <Link to="/register" className="btn btn-white btn-lg">
                Create free account <ArrowRightOutlined />
              </Link>
              <Link to="/login" className="btn btn-outline-light btn-lg">
                Sign in
              </Link>
            </div>
          </div>
        </section>
      </main>

      <footer className="landing-footer">
        <div className="landing-container footer-grid">
          <div className="footer-brand">
            <Brand light />
            <p>
              A modern, Chaoxing-inspired learning platform built as a full-stack software engineering course
              project. Courses, exams and live classes — all in one place.
            </p>
          </div>
          <div className="footer-col">
            <h4>Platform</h4>
            <Link to="/login?next=%2Fapp%2Fcourses">Course catalog</Link>
            <Link to="/login?next=%2Fapp%2Fexams">Exam center</Link>
            <Link to="/login?next=%2Fapp%2Flive">Live sessions</Link>
            <Link to="/login?next=%2Fapp%2Fquestions">Question bank</Link>
          </div>
          <div className="footer-col">
            <h4>Workspaces</h4>
            <Link to="/login?demo=student">Student</Link>
            <Link to="/login?demo=teacher">Teacher</Link>
            <Link to="/login?demo=admin">Administrator</Link>
            <Link to="/register">Create account</Link>
          </div>
          <div className="footer-col">
            <h4>Resources</h4>
            <a href={`${API_ORIGIN}/api/docs/`} target="_blank" rel="noreferrer">
              API documentation
            </a>
            <a href={`${API_ORIGIN}/api/health`} target="_blank" rel="noreferrer">
              API health check
            </a>
            <Link to="/login">Sign in</Link>
            <Link to="/register">Register</Link>
          </div>
        </div>
        <div className="landing-container footer-bottom">
          <span>© {new Date().getFullYear()} StarClass Learning · Software Project Training course project.</span>
          <span>Built with React 18, Ant Design, Flask, SQLAlchemy & SQLite.</span>
        </div>
      </footer>
    </div>
  )
}

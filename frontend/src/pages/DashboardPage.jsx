import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Alert, Button, Progress, Table, Tooltip as AntTooltip } from 'antd'
import {
  ArrowRightOutlined,
  BarChartOutlined,
  BellOutlined,
  BookOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  EditOutlined,
  FileDoneOutlined,
  LockOutlined,
  PlusOutlined,
  ReadOutlined,
  RightOutlined,
  SolutionOutlined,
  TeamOutlined,
  ThunderboltOutlined,
  TrophyOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip as ReTooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import StatCard from '../components/StatCard'
import CourseCover, { CourseCoverMini } from '../components/CourseCover'
import AvatarBadge from '../components/AvatarBadge'
import {
  AttemptStatusPill,
  CourseStatusPill,
  LiveStatusPill,
  PhasePill,
  RolePill,
  UserStatusPill,
} from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import {
  formatDateTime,
  formatNumber,
  formatPercent,
  formatShortDateTime,
  formatScore,
  fromNow,
  truncate,
} from '../utils/format'

function greetingText() {
  const hour = new Date().getHours()
  if (hour < 12) return 'Good morning'
  if (hour < 18) return 'Good afternoon'
  return 'Good evening'
}

function useDashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/dashboard')
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message || 'Unable to load dashboard.'))
      .finally(() => setLoading(false))
  }, [])
  useEffect(() => {
    load()
  }, [load])
  return { data, loading, error, reload: load }
}

/* =====================================================================
 * STUDENT DASHBOARD
 * ===================================================================== */
export function StudentDashboard() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const { data, loading, error, reload } = useDashboard()

  if (loading && !data) return <LoadingBlock label="Preparing your learning dashboard..." minHeight={420} />
  if (error && !data) return <ErrorState message={error} onRetry={reload} minHeight={400} />

  const stats = data?.stats || {}
  const courses = data?.enrolled_courses || []
  const exams = data?.upcoming_exams || []
  const sessions = data?.live_sessions || []
  const results = data?.recent_results || []
  const announcements = data?.recent_announcements || []
  const today = new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })

  return (
    <div className="dash-page">
      <section className="welcome-banner welcome-student">
        <div className="welcome-copy">
          <span className="welcome-eyebrow"><ThunderboltOutlined /> {today}</span>
          <h1>{greetingText()}, {user.full_name.split(' ')[0]}! 👋</h1>
          <p>You have <strong>{stats.pending_exams || 0} exam{stats.pending_exams === 1 ? '' : 's'}</strong> waiting and <strong>{stats.live_now || 0} live session{stats.live_now === 1 ? '' : 's'}</strong> happening now. Keep up the great momentum.</p>
          <div className="welcome-actions">
            <Button type="primary" size="large" icon={<ReadOutlined />} onClick={() => navigate('/app/courses')}>
              Browse courses
            </Button>
            <Button size="large" ghost icon={<FileDoneOutlined />} onClick={() => navigate('/app/exams')}>
              Go to exam center
            </Button>
          </div>
        </div>
        <div className="welcome-art" aria-hidden="true">
          <div className="welcome-orb welcome-orb-one" />
          <div className="welcome-orb welcome-orb-two" />
          <div className="welcome-mini-card">
            <div className="welcome-mini-icon"><TrophyOutlined /></div>
            <div>
              <span>Average score</span>
              <strong>{stats.average_score === null || stats.average_score === undefined ? '—' : `${formatScore(stats.average_score)}%`}</strong>
            </div>
          </div>
          <div className="welcome-mini-card welcome-mini-card-two">
            <div className="welcome-mini-icon welcome-mini-icon-teal"><CheckCircleOutlined /></div>
            <div>
              <span>Completed exams</span>
              <strong>{stats.completed_exams || 0}</strong>
            </div>
          </div>
        </div>
      </section>

      <section className="stats-grid stats-grid-4">
        <StatCard icon={<BookOutlined />} tone="indigo" label="Enrolled courses" value={stats.enrolled_courses || 0} hint="Across this semester" />
        <StatCard icon={<FileDoneOutlined />} tone="amber" label="Pending exams" value={stats.pending_exams || 0} hint="Open and upcoming" />
        <StatCard icon={<CheckCircleOutlined />} tone="green" label="Completed exams" value={stats.completed_exams || 0} hint={`${stats.graded_exams || 0} graded so far`} />
        <StatCard icon={<TrophyOutlined />} tone="teal" label="Average score" value={stats.average_score === null || stats.average_score === undefined ? '—' : `${formatScore(stats.average_score)}%`} hint="Across graded exams" />
      </section>

      <div className="dash-columns">
        <div className="dash-col-main">
          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Continue learning</h2>
                <p>Pick up where you left off</p>
              </div>
              <Link to="/app/my-courses" className="link-more">All my courses <ArrowRightOutlined /></Link>
            </div>
            {courses.length === 0 ? (
              <EmptyState
                icon={<ReadOutlined />}
                title="You have not enrolled in any courses yet"
                description="Browse the catalog and enroll in your first course to start learning."
                action={<Button type="primary" onClick={() => navigate('/app/courses')}>Browse catalog</Button>}
                minHeight={220}
              />
            ) : (
              <div className="dash-course-grid">
                {courses.slice(0, 4).map((course) => (
                  <article className="dash-course-card" key={course.id}>
                    <CourseCover course={course} height={96} compact />
                    <div className="dash-course-body">
                      <div className="dash-course-meta">
                        <span>{course.code}</span>
                        <span>{course.category}</span>
                      </div>
                      <h3>{truncate(course.title, 42)}</h3>
                      <div className="dash-course-teacher">
                        <AvatarBadge user={course.teacher} size={24} />
                        <span>{course.teacher?.full_name}</span>
                      </div>
                      <div className="dash-progress">
                        <div className="dash-progress-label">
                          <span>Exam progress</span>
                          <strong>{course.progress?.progress || 0}%</strong>
                        </div>
                        <Progress percent={course.progress?.progress || 0} showInfo={false} strokeColor="#5B4BFF" trailColor="#EEF0F8" size={['100%', 7]} />
                        <small>{course.progress?.exams_taken || 0} of {course.progress?.exams_total || 0} exams completed</small>
                      </div>
                    </div>
                    <button type="button" className="dash-course-link" onClick={() => navigate(`/app/courses/${course.id}`)}>
                      Open course <ArrowRightOutlined />
                    </button>
                  </article>
                ))}
              </div>
            )}
          </section>

          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Open & upcoming exams</h2>
                <p>Stay ahead of every deadline</p>
              </div>
              <Link to="/app/exams" className="link-more">Exam center <ArrowRightOutlined /></Link>
            </div>
            {exams.length === 0 ? (
              <EmptyState
                icon={<CheckCircleOutlined />}
                title="You're all caught up!"
                description="There are no pending exams right now. New exams will appear here when your teachers publish them."
                minHeight={200}
              />
            ) : (
              <div className="exam-mini-list">
                {exams.map((exam) => (
                  <div className="exam-mini-row" key={exam.id}>
                    <div className="exam-mini-date">
                      <span>{new Date(exam.start_at).toLocaleDateString('en-US', { month: 'short' }).toUpperCase()}</span>
                      <strong>{new Date(exam.start_at).getDate()}</strong>
                    </div>
                    <div className="exam-mini-info">
                      <div className="exam-mini-title">
                        <h4>{exam.title}</h4>
                        <PhasePill phase={exam.phase} />
                      </div>
                      <p>
                        {exam.course?.code} · {exam.course?.title} · {exam.duration_minutes} min · {exam.questions_count} questions
                      </p>
                      <small>
                        {exam.phase === 'active'
                          ? `Open now — closes ${formatDateTime(exam.end_at)}`
                          : `Opens ${formatDateTime(exam.start_at)}`}
                      </small>
                    </div>
                    <div className="exam-mini-action">
                      {exam.phase === 'active' ? (
                        <Button
                          type="primary"
                          icon={<FileDoneOutlined />}
                          onClick={() => navigate(exam.my_attempt?.status === 'in_progress' ? `/app/exams/${exam.id}/take` : `/app/exams/${exam.id}/take`)}
                        >
                          {exam.my_attempt?.status === 'in_progress' ? 'Continue exam' : 'Start exam'}
                        </Button>
                      ) : (
                        <Button disabled>Not started</Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>

        <div className="dash-col-side">
          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Live & upcoming</h2>
                <p>Your live classes</p>
              </div>
              <Link to="/app/live" className="link-more">View all</Link>
            </div>
            {sessions.length === 0 ? (
              <EmptyState icon={<VideoCameraOutlined />} title="No live sessions" description="Scheduled sessions will appear here." minHeight={170} />
            ) : (
              <div className="side-list">
                {sessions.slice(0, 3).map((session) => (
                  <div className="live-mini-card" key={session.id}>
                    <div className="live-mini-top">
                      <LiveStatusPill status={session.status} />
                      <span className="live-mini-code">{session.meeting_code}</span>
                    </div>
                    <h4>{session.title}</h4>
                    <p>{session.course?.code} · {session.teacher?.full_name}</p>
                    <div className="live-mini-bottom">
                      <span><ClockCircleOutlined /> {formatShortDateTime(session.start_at)}</span>
                      <Button
                        size="small"
                        type={session.status === 'live' ? 'primary' : 'default'}
                        onClick={() => navigate(`/app/live/${session.id}/room`)}
                      >
                        {session.status === 'live' ? 'Join now' : 'Enter room'}
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Recent results</h2>
                <p>Your latest exam outcomes</p>
              </div>
              <Link to="/app/results" className="link-more">All results</Link>
            </div>
            {results.length === 0 ? (
              <EmptyState icon={<BarChartOutlined />} title="No results yet" description="Complete an exam to see your results here." minHeight={170} />
            ) : (
              <div className="result-mini-list">
                {results.map((attempt) => {
                  const withheld = attempt.results_released === false
                  return (
                  <button
                    type="button"
                    className="result-mini-row"
                    key={attempt.id}
                    onClick={() => navigate(`/app/results/${attempt.id}`)}
                  >
                    <div className={`result-score-badge ${withheld ? 'pending' : attempt.status === 'graded' && attempt.passed ? 'pass' : attempt.status === 'graded' ? 'fail' : 'pending'}`}>
                      <strong>{withheld ? <LockOutlined /> : attempt.status === 'graded' ? `${formatScore(attempt.percentage)}%` : '…'}</strong>
                      <span>{withheld ? 'Held' : attempt.status === 'graded' ? 'Score' : 'Pending'}</span>
                    </div>
                    <div className="result-mini-info">
                      <h4>{attempt.exam_title}</h4>
                      <p>
                        {withheld
                          ? `${attempt.course?.code} · Waiting for your teacher to release results`
                          : attempt.status === 'graded'
                            ? `${attempt.course?.code} · ${formatScore(attempt.score)} / ${attempt.total_points} pts`
                            : `${attempt.course?.code} · Waiting for teacher review`}
                      </p>
                    </div>
                    <RightOutlined className="result-mini-arrow" />
                  </button>
                  )
                })}
              </div>
            )}
          </section>

          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Announcements</h2>
                <p>From your courses</p>
              </div>
              <BellOutlined className="section-row-icon" />
            </div>
            {announcements.length === 0 ? (
              <EmptyState icon={<BellOutlined />} title="No announcements" description="Course news will appear here." minHeight={150} />
            ) : (
              <div className="announce-mini-list">
                {announcements.slice(0, 4).map((item) => (
                  <button
                    type="button"
                    className="announce-mini-row"
                    key={item.id}
                    onClick={() => navigate(`/app/courses/${item.course_id}`)}
                  >
                    <span className="announce-dot" />
                    <div>
                      <div className="announce-mini-meta">
                        <span>{item.course?.code}</span>
                        <span>{fromNow(item.created_at)}</span>
                      </div>
                      <h4>{item.title}</h4>
                      <p>{truncate(item.content, 76)}</p>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </section>
        </div>
      </div>
    </div>
  )
}

/* =====================================================================
 * TEACHER DASHBOARD
 * ===================================================================== */
export function TeacherDashboard() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const { data, loading, error, reload } = useDashboard()

  if (loading && !data) return <LoadingBlock label="Preparing your teaching dashboard..." minHeight={420} />
  if (error && !data) return <ErrorState message={error} onRetry={reload} minHeight={400} />

  const stats = data?.stats || {}
  const performance = data?.course_performance || []
  const chartData = data?.enrollments_chart || []
  const recentAttempts = data?.recent_attempts || []
  const sessions = data?.live_sessions || []
  const pendingAttempts = data?.pending_attempts || []

  const performanceColumns = [
    {
      title: 'Course',
      key: 'course',
      render: (_, row) => (
        <div className="table-course-cell">
          <CourseCoverMini course={row} />
          <div>
            <strong>{row.title}</strong>
            <span>{row.code} · {row.questions_count} questions</span>
          </div>
        </div>
      ),
    },
    { title: 'Students', dataIndex: 'students_count', key: 'students_count', width: 96, render: (value) => <strong>{value}</strong> },
    { title: 'Exams', dataIndex: 'exams_count', key: 'exams_count', width: 80 },
    {
      title: 'Avg. score',
      dataIndex: 'average_percentage',
      key: 'average_percentage',
      width: 108,
      render: (value) => (value === null || value === undefined ? <span className="muted">—</span> : <strong>{formatPercent(value)}</strong>),
    },
    {
      title: 'Pending',
      dataIndex: 'pending_grading_count',
      key: 'pending_grading_count',
      width: 96,
      render: (value) => (value ? <span className="pill pill-amber">{value} to grade</span> : <span className="muted">0</span>),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      width: 110,
      render: (value) => <CourseStatusPill status={value} />,
    },
    {
      title: '',
      key: 'actions',
      width: 82,
      render: (_, row) => (
        <Button size="small" icon={<EditOutlined />} onClick={() => navigate(`/app/manage/courses/${row.id}`)}>
          Manage
        </Button>
      ),
    },
  ]

  const pendingExamId = pendingAttempts[0]?.exam_id

  return (
    <div className="dash-page">
      <section className="welcome-banner welcome-teacher">
        <div className="welcome-copy">
          <span className="welcome-eyebrow"><ThunderboltOutlined /> Teaching workspace</span>
          <h1>{greetingText()}, {user.full_name.split(' ')[0]}! 👋</h1>
          <p>Your courses are active with <strong>{stats.students || 0} students</strong> and <strong>{stats.pending_grading || 0} submission{stats.pending_grading === 1 ? '' : 's'}</strong> waiting for review.</p>
          <div className="welcome-actions">
            <Button type="primary" size="large" icon={<PlusOutlined />} onClick={() => navigate('/app/manage/courses?new=1')}>
              Create a course
            </Button>
            <Button size="large" ghost icon={<FileDoneOutlined />} onClick={() => navigate('/app/manage/exams?new=1')}>
              New exam
            </Button>
            <Button size="large" ghost icon={<SolutionOutlined />} onClick={() => navigate('/app/questions')}>
              Question bank
            </Button>
          </div>
        </div>
        <div className="welcome-art" aria-hidden="true">
          <div className="welcome-orb welcome-orb-one" />
          <div className="welcome-orb welcome-orb-two" />
          <div className="welcome-mini-card">
            <div className="welcome-mini-icon"><TeamOutlined /></div>
            <div>
              <span>Active students</span>
              <strong>{stats.students || 0}</strong>
            </div>
          </div>
          <div className="welcome-mini-card welcome-mini-card-two">
            <div className="welcome-mini-icon welcome-mini-icon-amber"><ClockCircleOutlined /></div>
            <div>
              <span>Awaiting grading</span>
              <strong>{stats.pending_grading || 0}</strong>
            </div>
          </div>
        </div>
      </section>

      <section className="stats-grid stats-grid-5">
        <StatCard icon={<BookOutlined />} tone="indigo" label="My courses" value={stats.courses || 0} hint={`${stats.published_exams || 0} published exams`} />
        <StatCard icon={<TeamOutlined />} tone="blue" label="Students" value={stats.students || 0} hint="Unique enrollments" />
        <StatCard icon={<SolutionOutlined />} tone="teal" label="Question bank" value={stats.questions || 0} hint="Reusable questions" />
        <StatCard icon={<ClockCircleOutlined />} tone="amber" label="Pending grading" value={stats.pending_grading || 0} hint="Short answers to review" />
        <StatCard icon={<TrophyOutlined />} tone="green" label="Average score" value={stats.average_score === null || stats.average_score === undefined ? '—' : `${formatScore(stats.average_score)}%`} hint="Across graded attempts" />
      </section>

      {pendingAttempts.length > 0 ? (
        <div className="grading-callout">
          <div className="grading-callout-icon"><ClockCircleOutlined /></div>
          <div>
            <strong>{pendingAttempts.length} submission{pendingAttempts.length === 1 ? '' : 's'} waiting for manual grading</strong>
            <span>
              {pendingAttempts.slice(0, 2).map((item) => `${item.student?.full_name} · ${item.exam_title}`).join('  |  ')}
            </span>
          </div>
          <Button type="primary" onClick={() => navigate(pendingExamId ? `/app/manage/exams/${pendingExamId}/attempts` : '/app/manage/exams')}>
            Open grading queue <ArrowRightOutlined />
          </Button>
        </div>
      ) : null}

      <div className="dash-grid-2">
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Enrollments by course</h2>
              <p>Students enrolled in each of your courses</p>
            </div>
            <BarChartOutlined className="section-row-icon" />
          </div>
          {chartData.length === 0 ? (
            <EmptyState icon={<BarChartOutlined />} title="No enrollment data yet" minHeight={220} />
          ) : (
            <div className="chart-box" style={{ height: 260 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 8, left: -18, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="4 4" vertical={false} stroke="#EEF0F6" />
                  <XAxis dataKey="name" tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                  <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                  <ReTooltip cursor={{ fill: '#F5F4FF' }} contentStyle={{ borderRadius: 12, border: '1px solid #EEF0F6', boxShadow: '0 10px 30px rgba(16,24,40,.08)' }} />
                  <Bar dataKey="students" name="Students" fill="#5B4BFF" radius={[8, 8, 0, 0]} barSize={36} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Live & upcoming sessions</h2>
              <p>Your scheduled classes</p>
            </div>
            <Link to="/app/manage/live" className="link-more">Manage <ArrowRightOutlined /></Link>
          </div>
          {sessions.length === 0 ? (
            <EmptyState
              icon={<VideoCameraOutlined />}
              title="No upcoming sessions"
              description="Schedule a live class for your students."
              action={<Button type="primary" onClick={() => navigate('/app/manage/live?new=1')}>Schedule session</Button>}
              minHeight={200}
            />
          ) : (
            <div className="side-list">
              {sessions.map((session) => (
                <div className="live-mini-card" key={session.id}>
                  <div className="live-mini-top">
                    <LiveStatusPill status={session.status} />
                    <span className="live-mini-code">{session.meeting_code}</span>
                  </div>
                  <h4>{session.title}</h4>
                  <p>{session.course?.code} · {formatDateTime(session.start_at)}</p>
                  <div className="live-mini-bottom">
                    <span><TeamOutlined /> {session.participant_count} participants</span>
                    <Button
                      size="small"
                      type={session.status === 'live' ? 'primary' : 'default'}
                      danger={false}
                      onClick={() => navigate(`/app/live/${session.id}/room`)}
                    >
                      {session.status === 'live' ? 'Enter live room' : 'Open room'}
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>

      <div className="dash-grid-main">
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Course performance</h2>
              <p>Enrollment, exam activity and grading at a glance</p>
            </div>
            <Link to="/app/manage/courses" className="link-more">All courses <ArrowRightOutlined /></Link>
          </div>
          <Table
            rowKey="id"
            columns={performanceColumns}
            dataSource={performance}
            pagination={false}
            scroll={{ x: 780 }}
            locale={{ emptyText: <EmptyState icon={<BookOutlined />} title="No courses yet" description="Create your first course to get started." minHeight={180} /> }}
          />
        </section>

        <div className="dash-col-side">
          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Grading queue</h2>
                <p>Short answers waiting for review</p>
              </div>
              <Link to="/app/manage/exams" className="link-more">Exams</Link>
            </div>
            {pendingAttempts.length === 0 ? (
              <EmptyState icon={<CheckCircleOutlined />} title="All caught up!" description="No submissions are waiting for manual grading." minHeight={150} />
            ) : (
              <div className="queue-list">
                {pendingAttempts.map((attempt) => (
                  <button
                    type="button"
                    key={attempt.id}
                    className="queue-row"
                    onClick={() => navigate(`/app/manage/exams/${attempt.exam_id}/attempts`)}
                  >
                    <AvatarBadge user={attempt.student} size={38} />
                    <div>
                      <strong>{attempt.student?.full_name}</strong>
                      <span>{truncate(attempt.exam_title, 34)} · {fromNow(attempt.submitted_at)}</span>
                    </div>
                    <span className="pill pill-amber">Grade</span>
                  </button>
                ))}
              </div>
            )}
          </section>

          <section className="surface-card dash-section">
            <div className="section-row">
              <div>
                <h2>Recent submissions</h2>
                <p>Latest exam activity</p>
              </div>
            </div>
            {recentAttempts.length === 0 ? (
              <EmptyState icon={<FileDoneOutlined />} title="No submissions yet" minHeight={150} />
            ) : (
              <div className="queue-list">
                {recentAttempts.slice(0, 5).map((attempt) => (
                  <button
                    type="button"
                    key={attempt.id}
                    className="queue-row"
                    onClick={() => navigate(`/app/manage/exams/${attempt.exam_id}/attempts`)}
                  >
                    <AvatarBadge user={attempt.student} size={38} />
                    <div>
                      <strong>{attempt.student?.full_name}</strong>
                      <span>{truncate(attempt.exam_title, 30)} · {attempt.submitted_at ? fromNow(attempt.submitted_at) : 'In progress'}</span>
                    </div>
                    <div className="queue-score">
                      {attempt.status === 'graded' ? (
                        <>
                          <strong>{formatScore(attempt.percentage)}%</strong>
                          <span>{formatScore(attempt.score)}/{attempt.total_points}</span>
                        </>
                      ) : (
                        <AttemptStatusPill status={attempt.status} />
                      )}
                    </div>
                  </button>
                ))}
              </div>
            )}
          </section>
        </div>
      </div>
    </div>
  )
}

/* =====================================================================
 * ADMIN DASHBOARD
 * ===================================================================== */
const PIE_COLORS = ['#5B4BFF', '#0D9488', '#F59E0B']

export function AdminDashboard() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const { data, loading, error, reload } = useDashboard()

  if (loading && !data) return <LoadingBlock label="Loading platform analytics..." minHeight={420} />
  if (error && !data) return <ErrorState message={error} onRetry={reload} minHeight={400} />

  const stats = data?.stats || {}
  const usersByRole = data?.users_by_role || []
  const categories = data?.courses_by_category || []
  const enrollments = data?.enrollments_by_course || []
  const courseAverages = data?.course_averages || []
  const recentUsers = data?.recent_users || []
  const recentLogs = data?.recent_logs || []

  const userColumns = [
    {
      title: 'User',
      key: 'user',
      render: (_, row) => (
        <div className="table-user-cell">
          <AvatarBadge user={row} size={36} />
          <div>
            <strong>{row.full_name}</strong>
            <span>{row.email}</span>
          </div>
        </div>
      ),
    },
    { title: 'Role', dataIndex: 'role', key: 'role', width: 130, render: (value) => <RolePill role={value} /> },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 110, render: (value) => <UserStatusPill status={value} /> },
    {
      title: 'Joined',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 130,
      render: (value) => <span className="muted">{new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</span>,
    },
  ]

  return (
    <div className="dash-page">
      <section className="welcome-banner welcome-admin">
        <div className="welcome-copy">
          <span className="welcome-eyebrow"><ThunderboltOutlined /> Admin console</span>
          <h1>{greetingText()}, {user.full_name.split(' ')[0]}! 👋</h1>
          <p>The platform has <strong>{formatNumber(stats.total_users || 0)} accounts</strong>, <strong>{stats.courses || 0} courses</strong> and <strong>{stats.live_now || 0} live class{stats.live_now === 1 ? '' : 'es'}</strong> in progress right now.</p>
          <div className="welcome-actions">
            <Button type="primary" size="large" icon={<PlusOutlined />} onClick={() => navigate('/app/admin/users?new=1')}>
              Add user
            </Button>
            <Button size="large" ghost icon={<BarChartOutlined />} onClick={() => navigate('/app/admin/reports')}>
              View reports
            </Button>
          </div>
        </div>
        <div className="welcome-art" aria-hidden="true">
          <div className="welcome-orb welcome-orb-one" />
          <div className="welcome-orb welcome-orb-two" />
          <div className="welcome-mini-card">
            <div className="welcome-mini-icon"><TeamOutlined /></div>
            <div>
              <span>Total accounts</span>
              <strong>{stats.total_users || 0}</strong>
            </div>
          </div>
          <div className="welcome-mini-card welcome-mini-card-two">
            <div className="welcome-mini-icon welcome-mini-icon-teal"><TrophyOutlined /></div>
            <div>
              <span>Avg. exam score</span>
              <strong>{stats.average_percentage === null || stats.average_percentage === undefined ? '—' : `${formatScore(stats.average_percentage)}%`}</strong>
            </div>
          </div>
        </div>
      </section>

      <section className="stats-grid stats-grid-4">
        <StatCard icon={<TeamOutlined />} tone="indigo" label="Total users" value={formatNumber(stats.total_users || 0)} hint={`${stats.students || 0} students · ${stats.teachers || 0} teachers · ${stats.admins || 0} admins`} />
        <StatCard icon={<BookOutlined />} tone="teal" label="Courses" value={stats.courses || 0} hint={`${stats.published_courses || 0} published`} />
        <StatCard icon={<FileDoneOutlined />} tone="amber" label="Exams & questions" value={`${stats.exams || 0} / ${stats.questions || 0}`} hint={`${stats.enrollments || 0} total enrollments`} />
        <StatCard icon={<ClockCircleOutlined />} tone="rose" label="Pending grading" value={stats.pending_grading || 0} hint={`${stats.live_sessions || 0} live sessions scheduled`} />
      </section>

      <div className="dash-grid-3">
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Users by role</h2>
              <p>Account distribution</p>
            </div>
          </div>
          <div className="chart-box donut-layout">
            <ResponsiveContainer width="55%" height={210}>
              <PieChart>
                <Pie data={usersByRole} dataKey="value" nameKey="name" innerRadius={58} outerRadius={86} paddingAngle={3} stroke="none">
                  {usersByRole.map((entry, index) => (
                    <Cell key={entry.key} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <ReTooltip contentStyle={{ borderRadius: 12, border: '1px solid #EEF0F6' }} />
              </PieChart>
            </ResponsiveContainer>
            <div className="donut-legend">
              {usersByRole.map((entry, index) => (
                <div className="donut-legend-row" key={entry.key}>
                  <span className="legend-dot" style={{ background: PIE_COLORS[index % PIE_COLORS.length] }} />
                  <span>{entry.name}</span>
                  <strong>{entry.value}</strong>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Enrollments by course</h2>
              <p>Most popular courses</p>
            </div>
          </div>
          <div className="chart-box" style={{ height: 220 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={enrollments} margin={{ top: 6, right: 6, left: -22, bottom: 0 }}>
                <CartesianGrid strokeDasharray="4 4" vertical={false} stroke="#EEF0F6" />
                <XAxis dataKey="code" tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                <ReTooltip cursor={{ fill: '#F5F4FF' }} contentStyle={{ borderRadius: 12, border: '1px solid #EEF0F6' }} />
                <Bar dataKey="enrollments" name="Students" fill="#0D9488" radius={[8, 8, 0, 0]} barSize={30} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Average score by course</h2>
              <p>Graded exam performance</p>
            </div>
          </div>
          {courseAverages.length === 0 ? (
            <EmptyState icon={<BarChartOutlined />} title="No graded attempts yet" minHeight={200} />
          ) : (
            <div className="chart-box" style={{ height: 220 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={courseAverages} margin={{ top: 6, right: 6, left: -22, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="4 4" vertical={false} stroke="#EEF0F6" />
                  <XAxis dataKey="name" tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                  <ReTooltip cursor={{ fill: '#F5F4FF' }} formatter={(value) => [`${value}%`, 'Average']} contentStyle={{ borderRadius: 12, border: '1px solid #EEF0F6' }} />
                  <Bar dataKey="average" name="Average score" fill="#5B4BFF" radius={[8, 8, 0, 0]} barSize={30} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>
      </div>

      <div className="dash-grid-main">
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Newest accounts</h2>
              <p>Recently registered students, teachers and administrators</p>
            </div>
            <Link to="/app/admin/users" className="link-more">Manage users <ArrowRightOutlined /></Link>
          </div>
          <Table
            rowKey="id"
            columns={userColumns}
            dataSource={recentUsers}
            pagination={false}
            scroll={{ x: 560 }}
            locale={{ emptyText: <EmptyState icon={<TeamOutlined />} title="No users yet" minHeight={180} /> }}
          />
        </section>

        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Recent activity</h2>
              <p>Latest audit log entries</p>
            </div>
            <Link to="/app/admin/reports" className="link-more">Audit log <ArrowRightOutlined /></Link>
          </div>
          {recentLogs.length === 0 ? (
            <EmptyState icon={<BellOutlined />} title="No activity yet" minHeight={180} />
          ) : (
            <div className="audit-list">
              {recentLogs.slice(0, 6).map((log) => (
                <div className="audit-row" key={log.id}>
                  <AvatarBadge user={log.user || { full_name: 'System', avatar_color: 'slate' }} size={34} />
                  <div>
                    <strong>{log.detail || log.action}</strong>
                    <span>{log.user?.full_name || 'System'} · {fromNow(log.created_at)}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()
  if (user.role === 'teacher') return <TeacherDashboard />
  if (user.role === 'admin') return <AdminDashboard />
  return <StudentDashboard />
}

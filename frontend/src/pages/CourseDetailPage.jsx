import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { Button, Input, Modal, Skeleton, Tooltip } from 'antd'
import {
  ArrowLeftOutlined,
  ArrowRightOutlined,
  BookOutlined,
  CalendarOutlined,
  CheckCircleFilled,
  ClockCircleOutlined,
  DeleteOutlined,
  EditOutlined,
  FileDoneOutlined,
  FilePptOutlined,
  DownloadOutlined,
  LinkOutlined,
  LockOutlined,
  MessageOutlined,
  PlayCircleOutlined,
  PlusOutlined,
  ReadOutlined,
  SendOutlined,
  TeamOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import CourseCover from '../components/CourseCover'
import AvatarBadge from '../components/AvatarBadge'
import {
  AttemptStatusPill,
  LiveStatusPill,
  PhasePill,
  RolePill,
} from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import {
  formatDateTime,
  formatMinutes,
  formatScore,
  formatShortDateTime,
  fromNow,
  truncate,
} from '../utils/format'

function EnrollLock({ onEnroll, loading, text }) {
  return (
    <div className="locked-panel">
      <div className="locked-icon"><LockOutlined /></div>
      <h3>Enroll to unlock this content</h3>
      <p>{text || 'Join this course to access exams, live sessions and discussions with your classmates.'}</p>
      <Button type="primary" size="large" loading={loading} onClick={onEnroll} icon={<ArrowRightOutlined />} iconPosition="end">
        Enroll in this course
      </Button>
    </div>
  )
}

export default function CourseDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const activeTab = searchParams.get('tab') || 'overview'
  const { user } = useAuth()

  const [course, setCourse] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [enrollLoading, setEnrollLoading] = useState(false)

  const [discussions, setDiscussions] = useState([])
  const [discussionsLoading, setDiscussionsLoading] = useState(false)
  const [discussionModalOpen, setDiscussionModalOpen] = useState(false)
  const [newDiscussion, setNewDiscussion] = useState({ title: '', content: '' })
  const [postingDiscussion, setPostingDiscussion] = useState(false)
  const [replyDrafts, setReplyDrafts] = useState({})
  const [replyingId, setReplyingId] = useState(null)

  const load = useCallback(
    (silent = false) => {
      if (!silent) setLoading(true)
      setError('')
      api
        .get(`/courses/${id}`)
        .then((res) => setCourse(res.data))
        .catch((err) => setError(err.message || 'Unable to load this course.'))
        .finally(() => {
          if (!silent) setLoading(false)
        })
    },
    [id],
  )

  useEffect(() => {
    load()
  }, [load])

  const loadDiscussions = useCallback(() => {
    if (!course?.can_participate) return
    setDiscussionsLoading(true)
    api
      .get(`/courses/${id}/discussions`)
      .then((res) => setDiscussions(res.data || []))
      .catch((err) => toast.error(err.message || 'Unable to load discussions.'))
      .finally(() => setDiscussionsLoading(false))
  }, [id, course?.can_participate])

  useEffect(() => {
    if (activeTab === 'discussions' && course?.can_participate) loadDiscussions()
  }, [activeTab, course?.can_participate, loadDiscussions])

  const setTab = (tab) => {
    setSearchParams(tab === 'overview' ? {} : { tab }, { replace: true })
  }

  const handleEnroll = async () => {
    setEnrollLoading(true)
    try {
      await api.post(`/courses/${id}/enroll`)
      toast.success('Enrolled successfully! You can now access exams, live sessions and discussions.')
      load(true)
    } catch (err) {
      toast.error(err.message || 'Unable to enroll.')
    } finally {
      setEnrollLoading(false)
    }
  }

  const handleUnenroll = () => {
    const modal = getModal()
    modal?.confirm({
      title: 'Leave this course?',
      content: 'You will lose access to its exams, live sessions and discussions. Your past exam attempts are kept.',
      okText: 'Leave course',
      okButtonProps: { danger: true },
      cancelText: 'Stay enrolled',
      onOk: async () => {
        try {
          await api.delete(`/courses/${id}/enroll`)
          toast.success('You have left the course.')
          load(true)
        } catch (err) {
          toast.error(err.message || 'Unable to leave the course.')
        }
      },
    })
  }

  const handleCreateDiscussion = async () => {
    if (newDiscussion.title.trim().length < 3) {
      toast.warning('Please enter a discussion title (at least 3 characters).')
      return
    }
    if (!newDiscussion.content.trim()) {
      toast.warning('Please write some content for your discussion.')
      return
    }
    setPostingDiscussion(true)
    try {
      await api.post(`/courses/${id}/discussions`, {
        title: newDiscussion.title.trim(),
        content: newDiscussion.content.trim(),
      })
      toast.success('Discussion posted.')
      setDiscussionModalOpen(false)
      setNewDiscussion({ title: '', content: '' })
      loadDiscussions()
      load(true)
    } catch (err) {
      toast.error(err.message || 'Unable to post discussion.')
    } finally {
      setPostingDiscussion(false)
    }
  }

  const handleReply = async (discussionId) => {
    const content = (replyDrafts[discussionId] || '').trim()
    if (!content) {
      toast.warning('Write a reply first.')
      return
    }
    setReplyingId(discussionId)
    try {
      const res = await api.post(`/discussions/${discussionId}/replies`, { content })
      setDiscussions((prev) => prev.map((item) => (item.id === discussionId ? res.data : item)))
      setReplyDrafts((prev) => ({ ...prev, [discussionId]: '' }))
      toast.success('Reply posted.')
    } catch (err) {
      toast.error(err.message || 'Unable to post reply.')
    } finally {
      setReplyingId(null)
    }
  }

  const handleDeleteDiscussion = (discussionId) => {
    const modal = getModal()
    modal?.confirm({
      title: 'Delete this discussion?',
      content: 'This will also remove all replies. This action cannot be undone.',
      okText: 'Delete',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/discussions/${discussionId}`)
          toast.success('Discussion deleted.')
          loadDiscussions()
          load(true)
        } catch (err) {
          toast.error(err.message || 'Unable to delete discussion.')
        }
      },
    })
  }

  const handleDeleteReply = async (replyId) => {
    try {
      const res = await api.delete(`/discussion-replies/${replyId}`)
      const updated = res.data
      setDiscussions((prev) => prev.map((item) => (item.id === updated.id ? updated : item)))
      toast.success('Reply deleted.')
    } catch (err) {
      toast.error(err.message || 'Unable to delete reply.')
    }
  }

  if (loading && !course) return <LoadingBlock label="Loading course details..." minHeight={420} />
  if (error && !course) return <ErrorState message={error} onRetry={() => load()} minHeight={420} />
  if (!course) return null

  const canManage = course.can_manage
  const isStudent = user.role === 'student'
  const canParticipate = course.can_participate
  const tabs = [
    { key: 'overview', label: 'Overview' },
    { key: 'chapters', label: `Chapters (${course.chapters.length})` },
    { key: 'announcements', label: `Announcements (${course.announcements.length})` },
    { key: 'exams', label: `Exams (${canParticipate ? course.exams.length : '—'})` },
    { key: 'live', label: `Live Sessions (${canParticipate ? course.live_sessions.length : '—'})` },
    { key: 'discussions', label: 'Discussions' },
  ]
  const backTarget = user.role === 'student' ? '/app/my-courses' : '/app/manage/courses'

  return (
    <div className="page-stack course-detail-page">
      <div className="detail-back-row">
        <Link to={backTarget} className="back-link"><ArrowLeftOutlined /> {user.role === 'student' ? 'My Courses' : 'Manage Courses'}</Link>
        <span className="muted">/</span>
        <span className="muted">{course.code}</span>
      </div>

      <section className="surface-card course-hero">
        <div className="course-hero-cover">
          <CourseCover course={course} height={210} showStatus={canManage || course.status !== 'published'} />
        </div>
        <div className="course-hero-body">
          <div className="course-hero-tags">
            <span className="tag-soft">{course.category}</span>
            <span className="course-hero-code">{course.code}</span>
            {course.status !== 'published' ? <span className="pill pill-slate">{course.status}</span> : null}
          </div>
          <h1>{course.title}</h1>
          <p className="course-hero-desc">{course.description}</p>
          <div className="course-hero-meta">
            <div className="course-hero-teacher">
              <AvatarBadge user={course.teacher} size={40} />
              <div>
                <strong>{course.teacher?.full_name}</strong>
                <span>Course instructor</span>
              </div>
            </div>
            <div className="course-hero-stats">
              <span><TeamOutlined /> <strong>{course.stats?.students_count || 0}</strong> students</span>
              <span><BookOutlined /> <strong>{course.stats?.chapters_count || 0}</strong> chapters</span>
              <span><FileDoneOutlined /> <strong>{course.stats?.exams_count || 0}</strong> exams</span>
              <span><VideoCameraOutlined /> <strong>{course.stats?.live_sessions_count || 0}</strong> live sessions</span>
            </div>
          </div>
        </div>
        <div className="course-hero-actions">
          {isStudent ? (
            course.is_enrolled ? (
              <>
                <div className="enrolled-badge"><CheckCircleFilled /> You are enrolled</div>
                <Button type="primary" size="large" icon={<PlayCircleOutlined />} onClick={() => setTab('chapters')}>
                  Continue learning
                </Button>
                <Button size="large" onClick={() => setTab('exams')}>View exams</Button>
                <Button type="text" danger onClick={handleUnenroll}>Leave course</Button>
              </>
            ) : (
              <>
                <Button type="primary" size="large" loading={enrollLoading} onClick={handleEnroll} icon={<ArrowRightOutlined />} iconPosition="end">
                  Enroll in this course
                </Button>
                <small className="muted">Free for StarClass students</small>
              </>
            )
          ) : (
            <>
              <Button type="primary" size="large" icon={<EditOutlined />} onClick={() => navigate(`/app/manage/courses/${course.id}`)}>
                Manage course
              </Button>
              <Button size="large" icon={<PlusOutlined />} onClick={() => navigate('/app/manage/exams?new=1')}>
                New exam
              </Button>
            </>
          )}
        </div>
      </section>

      <div className="detail-tabs" role="tablist">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.key}
            className={`detail-tab ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'overview' ? (
        <div className="detail-overview-grid">
          <div className="page-stack">
            <section className="surface-card detail-card">
              <h2>About this course</h2>
              <p className="detail-prose">{course.description}</p>
              <p className="detail-prose">
                This course is designed for {course.category.toLowerCase()} learners who want a clear, structured path.
                Work through the weekly chapters at your own pace, test your understanding with auto-graded exams, and
                join live sessions to ask questions and collaborate with classmates.
              </p>
              <div className="learn-points">
                <div><CheckCircleFilled /> Structured weekly chapters with curated learning resources</div>
                <div><CheckCircleFilled /> Timed online exams with instant objective grading</div>
                <div><CheckCircleFilled /> Live virtual classrooms with real-time Q&amp;A</div>
                <div><CheckCircleFilled /> Class discussions moderated by your instructor</div>
              </div>
            </section>

            <section className="surface-card detail-card">
              <div className="section-row">
                <div>
                  <h2>Course syllabus</h2>
                  <p>{course.chapters.length} chapters · self-paced reading with resources</p>
                </div>
                <Button type="link" onClick={() => setTab('chapters')}>Open chapters <ArrowRightOutlined /></Button>
              </div>
              {course.chapters.length === 0 ? (
                <EmptyState icon={<BookOutlined />} title="Syllabus coming soon" description="Your teacher has not added chapters yet." minHeight={160} />
              ) : (
                <div className="syllabus-list">
                  {course.chapters.slice(0, 6).map((chapter, index) => (
                    <button type="button" className="syllabus-row" key={chapter.id} onClick={() => setTab('chapters')}>
                      <span className="syllabus-num">{String(index + 1).padStart(2, '0')}</span>
                      <span className="syllabus-title">{chapter.title}</span>
                      <span className="syllabus-meta">
                        {[chapter.material_url ? 'PPT slides' : null, chapter.resource_url ? 'Resource link' : null].filter(Boolean).join(' · ') || 'Reading'}
                      </span>
                      <ArrowRightOutlined className="syllabus-arrow" />
                    </button>
                  ))}
                </div>
              )}
            </section>

            <section className="surface-card detail-card">
              <div className="section-row">
                <div>
                  <h2>Latest announcements</h2>
                  <p>Updates from your instructor</p>
                </div>
                <Button type="link" onClick={() => setTab('announcements')}>View all <ArrowRightOutlined /></Button>
              </div>
              {course.announcements.length === 0 ? (
                <EmptyState icon={<MessageOutlined />} title="No announcements yet" minHeight={150} />
              ) : (
                <div className="announce-detail-list">
                  {course.announcements.slice(0, 3).map((item) => (
                    <div className="announce-detail-row" key={item.id}>
                      <AvatarBadge user={item.author} size={36} />
                      <div>
                        <div className="announce-detail-head">
                          <strong>{item.title}</strong>
                          <span>{formatShortDateTime(item.created_at)}</span>
                        </div>
                        <p>{truncate(item.content, 180)}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </div>

          <aside className="page-stack">
            <section className="surface-card detail-card instructor-card">
              <h2>Your instructor</h2>
              <div className="instructor-head">
                <AvatarBadge user={course.teacher} size={64} />
                <div>
                  <strong>{course.teacher_profile?.full_name}</strong>
                  <span>{course.category} · {course.teacher_profile?.courses_count || 1} course{(course.teacher_profile?.courses_count || 1) > 1 ? 's' : ''}</span>
                </div>
              </div>
              <p>{course.teacher_profile?.bio || 'Instructor at StarClass Learning.'}</p>
              <div className="instructor-email"><MessageOutlined /> {course.teacher_profile?.email}</div>
            </section>

            <section className="surface-card detail-card">
              <h2>Course includes</h2>
              <div className="includes-list">
                <div><span className="includes-icon"><BookOutlined /></span><div><strong>{course.chapters.length} chapters</strong><small>Structured reading materials</small></div></div>
                <div><span className="includes-icon"><FileDoneOutlined /></span><div><strong>{course.stats?.exams_count || 0} exams</strong><small>Auto-graded + short answers</small></div></div>
                <div><span className="includes-icon"><VideoCameraOutlined /></span><div><strong>{course.stats?.live_sessions_count || 0} live sessions</strong><small>Interactive classes with chat</small></div></div>
                <div><span className="includes-icon"><TeamOutlined /></span><div><strong>{course.stats?.students_count || 0} classmates</strong><small>Learn together and discuss</small></div></div>
              </div>
            </section>

            <section className="surface-card detail-card detail-next-card">
              <h2>Ready for the next step?</h2>
              <p>
                {isStudent && course.is_enrolled
                  ? 'Open your exams or join a live session to keep your momentum going.'
                  : 'Enroll to unlock exams and live sessions for this course.'}
              </p>
              {isStudent && !course.is_enrolled ? (
                <Button type="primary" block size="large" loading={enrollLoading} onClick={handleEnroll}>Enroll now</Button>
              ) : (
                <Button type="primary" block size="large" icon={<FileDoneOutlined />} onClick={() => setTab('exams')}>Go to exams</Button>
              )}
            </section>
          </aside>
        </div>
      ) : null}

      {activeTab === 'chapters' ? (
        <div className="page-stack">
          {course.chapters.length === 0 ? (
            <div className="surface-card">
              <EmptyState icon={<BookOutlined />} title="No chapters yet" description="Your instructor has not published any chapters for this course." minHeight={280} />
            </div>
          ) : (
            course.chapters.map((chapter, index) => (
              <article className="surface-card chapter-card" key={chapter.id}>
                <div className="chapter-index">{String(index + 1).padStart(2, '0')}</div>
                <div className="chapter-body">
                  <div className="chapter-head">
                    <h2>{chapter.title}</h2>
                    <span className="muted">Chapter {index + 1} of {course.chapters.length}</span>
                  </div>
                  <p className="detail-prose">{chapter.content || 'No written notes have been added for this chapter yet.'}</p>
                  <div className="chapter-material-row">
                    {chapter.material_url ? (
                      <a className="chapter-material" href={chapter.material_url} download>
                        <FilePptOutlined /> {chapter.material_title || 'Lecture slides (PPTX)'} <DownloadOutlined />
                      </a>
                    ) : null}
                    {chapter.resource_url ? (
                      <a className="chapter-resource" href={chapter.resource_url} target="_blank" rel="noreferrer">
                        <LinkOutlined /> Open learning resource <ArrowRightOutlined />
                      </a>
                    ) : null}
                  </div>
                </div>
              </article>
            ))
          )}
        </div>
      ) : null}

      {activeTab === 'announcements' ? (
        <div className="page-stack">
          {canManage ? (
            <div className="inline-tip">
              <span><MessageOutlined /> You can post and edit announcements from the course management page.</span>
              <Button type="primary" size="small" onClick={() => navigate(`/app/manage/courses/${course.id}?tab=announcements`)}>Manage announcements</Button>
            </div>
          ) : null}
          {course.announcements.length === 0 ? (
            <div className="surface-card">
              <EmptyState icon={<MessageOutlined />} title="No announcements yet" description="Important updates from your instructor will appear here." minHeight={260} />
            </div>
          ) : (
            course.announcements.map((item) => (
              <article className="surface-card announcement-card" key={item.id}>
                <AvatarBadge user={item.author} size={44} />
                <div className="announcement-body">
                  <div className="announcement-head">
                    <div>
                      <h3>{item.title}</h3>
                      <span className="muted">{item.author?.full_name} · {formatDateTime(item.created_at)}</span>
                    </div>
                    <RolePill role={item.author?.role || 'teacher'} />
                  </div>
                  <p className="detail-prose">{item.content}</p>
                </div>
              </article>
            ))
          )}
        </div>
      ) : null}

      {activeTab === 'exams' ? (
        !canParticipate ? (
          <div className="surface-card"><EnrollLock loading={enrollLoading} onEnroll={handleEnroll} text="Enroll in this course to see its exams, start attempts and review your results." /></div>
        ) : course.exams.length === 0 ? (
          <div className="surface-card">
            <EmptyState icon={<FileDoneOutlined />} title="No exams yet" description={canManage ? 'Create an exam and add questions from your question bank.' : 'Your instructor has not published any exams for this course yet.'} action={canManage ? <Button type="primary" onClick={() => navigate('/app/manage/exams?new=1')}>Create exam</Button> : null} minHeight={260} />
          </div>
        ) : (
          <div className="exam-card-list">
            {course.exams.map((exam) => {
              const attempt = exam.my_attempt
              const locked = exam.phase === 'upcoming' || exam.phase === 'ended'
              let action
              if (isStudent) {
                if (attempt && ['submitted', 'graded'].includes(attempt.status)) {
                  action = (
                    <Button type="primary" onClick={() => navigate(`/app/results/${attempt.id}`)}>
                      View result {attempt.status === 'graded' ? `· ${formatScore(attempt.percentage)}%` : '· Pending'}
                    </Button>
                  )
                } else if (exam.phase === 'active') {
                  action = (
                    <Button type="primary" icon={<FileDoneOutlined />} onClick={() => navigate(`/app/exams/${exam.id}/take`)}>
                      {attempt?.status === 'in_progress' ? 'Continue exam' : 'Start exam'}
                    </Button>
                  )
                } else if (exam.phase === 'upcoming') {
                  action = <Button disabled icon={<CalendarOutlined />}>Opens {formatShortDateTime(exam.start_at)}</Button>
                } else {
                  action = <Button disabled>{attempt ? 'Ended' : 'Missed'}</Button>
                }
              } else {
                action = (
                  <Button type="primary" onClick={() => navigate(`/app/manage/exams/${exam.id}`)}>
                    Open builder <ArrowRightOutlined />
                  </Button>
                )
              }
              return (
                <article className="surface-card detail-exam-card" key={exam.id}>
                  <div className={`detail-exam-date ${exam.phase}`}>
                    <span>{new Date(exam.start_at).toLocaleDateString('en-US', { month: 'short' }).toUpperCase()}</span>
                    <strong>{new Date(exam.start_at).getDate()}</strong>
                  </div>
                  <div className="detail-exam-body">
                    <div className="detail-exam-tags">
                      <PhasePill phase={exam.phase} />
                      {attempt ? <AttemptStatusPill status={attempt.status} /> : null}
                      {exam.status === 'draft' ? <span className="pill pill-slate">Draft</span> : null}
                    </div>
                    <h3>{exam.title}</h3>
                    <p>{exam.description || 'No description provided.'}</p>
                    <div className="detail-exam-meta">
                      <span><ClockCircleOutlined /> {formatMinutes(exam.duration_minutes)}</span>
                      <span><FileDoneOutlined /> {exam.questions_count} questions</span>
                      <span><BookOutlined /> {exam.total_points} points</span>
                      <span><CheckCircleFilled /> Pass at {exam.pass_score}%</span>
                    </div>
                    <div className="detail-exam-window">
                      <CalendarOutlined /> {formatDateTime(exam.start_at)} — {formatDateTime(exam.end_at)}
                    </div>
                  </div>
                  <div className="detail-exam-action">
                    {action}
                    {attempt && isStudent && ['submitted', 'graded'].includes(attempt.status) ? (
                      <small className="muted">Submitted {fromNow(attempt.submitted_at)}</small>
                    ) : null}
                  </div>
                </article>
              )
            })}
          </div>
        )
      ) : null}

      {activeTab === 'live' ? (
        !canParticipate ? (
          <div className="surface-card"><EnrollLock loading={enrollLoading} onEnroll={handleEnroll} text="Enroll in this course to join live classes, ask questions and chat with classmates." /></div>
        ) : course.live_sessions.length === 0 ? (
          <div className="surface-card">
            <EmptyState icon={<VideoCameraOutlined />} title="No live sessions scheduled" description={canManage ? 'Schedule a live session for your students.' : 'Your instructor has not scheduled any live sessions yet.'} action={canManage ? <Button type="primary" onClick={() => navigate('/app/manage/live?new=1')}>Schedule session</Button> : null} minHeight={260} />
          </div>
        ) : (
          <div className="live-card-grid">
            {course.live_sessions.map((session) => (
              <article className={`surface-card live-card ${session.status === 'live' ? 'live-card-active' : ''}`} key={session.id}>
                <div className="live-card-top">
                  <LiveStatusPill status={session.status} />
                  <span className="live-code"><VideoCameraOutlined /> {session.meeting_code}</span>
                </div>
                <h3>{session.title}</h3>
                <p>{truncate(session.description, 120)}</p>
                <div className="live-card-meta">
                  <span><CalendarOutlined /> {formatDateTime(session.start_at)}</span>
                  <span><TeamOutlined /> {session.participant_count} participants</span>
                </div>
                <div className="live-card-footer">
                  <div className="live-card-host">
                    <AvatarBadge user={session.teacher} size={30} />
                    <span>{session.teacher?.full_name}</span>
                  </div>
                  <Button type={session.status === 'live' ? 'primary' : 'default'} onClick={() => navigate(`/app/live/${session.id}/room`)}>
                    {session.status === 'live' ? 'Join live room' : session.status === 'scheduled' ? 'Enter waiting room' : 'View chat'}
                  </Button>
                </div>
              </article>
            ))}
          </div>
        )
      ) : null}

      {activeTab === 'discussions' ? (
        !canParticipate ? (
          <div className="surface-card"><EnrollLock loading={enrollLoading} onEnroll={handleEnroll} text="Enroll in this course to start discussions and reply to your classmates." /></div>
        ) : (
          <div className="page-stack">
            <div className="discussion-toolbar">
              <div>
                <h2>Class discussions</h2>
                <p>Ask questions, share resources and learn together.</p>
              </div>
              <Button type="primary" icon={<PlusOutlined />} onClick={() => setDiscussionModalOpen(true)}>Start a discussion</Button>
            </div>

            {discussionsLoading ? (
              <div className="surface-card" style={{ padding: 24 }}><Skeleton active paragraph={{ rows: 4 }} /></div>
            ) : discussions.length === 0 ? (
              <div className="surface-card">
                <EmptyState icon={<MessageOutlined />} title="No discussions yet" description="Be the first to start a conversation with your classmates." action={<Button type="primary" icon={<PlusOutlined />} onClick={() => setDiscussionModalOpen(true)}>Start a discussion</Button>} minHeight={260} />
              </div>
            ) : (
              discussions.map((discussion) => {
                const canDelete = user.role === 'admin' || user.id === discussion.author?.id || user.id === course.teacher?.id
                return (
                  <article className="surface-card discussion-card" key={discussion.id}>
                    <div className="discussion-head">
                      <AvatarBadge user={discussion.author} size={42} />
                      <div className="discussion-head-info">
                        <div className="discussion-author">
                          <strong>{discussion.author?.full_name}</strong>
                          <RolePill role={discussion.author?.role || 'student'} />
                          <span className="muted">· {fromNow(discussion.created_at)}</span>
                        </div>
                        <h3>{discussion.title}</h3>
                      </div>
                      {canDelete ? (
                        <Tooltip title="Delete discussion">
                          <Button type="text" danger icon={<DeleteOutlined />} onClick={() => handleDeleteDiscussion(discussion.id)} />
                        </Tooltip>
                      ) : null}
                    </div>
                    <p className="detail-prose">{discussion.content}</p>

                    <div className="discussion-replies">
                      <div className="discussion-replies-label"><MessageOutlined /> {discussion.replies?.length || 0} repl{discussion.replies?.length === 1 ? 'y' : 'ies'}</div>
                      {(discussion.replies || []).map((reply) => {
                        const canDeleteReply = user.role === 'admin' || user.id === reply.author?.id || user.id === course.teacher?.id
                        return (
                          <div className="reply-row" key={reply.id}>
                            <AvatarBadge user={reply.author} size={32} />
                            <div className="reply-bubble">
                              <div className="reply-meta">
                                <strong>{reply.author?.full_name}</strong>
                                {reply.author?.role !== 'student' ? <RolePill role={reply.author?.role} /> : null}
                                <span className="muted">{fromNow(reply.created_at)}</span>
                                {canDeleteReply ? (
                                  <button type="button" className="reply-delete" onClick={() => handleDeleteReply(reply.id)} aria-label="Delete reply">
                                    <DeleteOutlined />
                                  </button>
                                ) : null}
                              </div>
                              <p>{reply.content}</p>
                            </div>
                          </div>
                        )
                      })}
                      <div className="reply-composer">
                        <AvatarBadge user={user} size={32} />
                        <Input.TextArea
                          value={replyDrafts[discussion.id] || ''}
                          onChange={(event) => setReplyDrafts((prev) => ({ ...prev, [discussion.id]: event.target.value }))}
                          placeholder="Write a helpful reply…"
                          autoSize={{ minRows: 1, maxRows: 4 }}
                          maxLength={3000}
                        />
                        <Button
                          type="primary"
                          icon={<SendOutlined />}
                          loading={replyingId === discussion.id}
                          onClick={() => handleReply(discussion.id)}
                        >
                          Reply
                        </Button>
                      </div>
                    </div>
                  </article>
                )
              })
            )}
          </div>
        )
      ) : null}

      <Modal
        title="Start a discussion"
        open={discussionModalOpen}
        onCancel={() => setDiscussionModalOpen(false)}
        onOk={handleCreateDiscussion}
        okText="Post discussion"
        confirmLoading={postingDiscussion}
        okButtonProps={{ icon: <SendOutlined /> }}
      >
        <div className="form-stack">
          <label className="field-label">Title</label>
          <Input
            value={newDiscussion.title}
            onChange={(event) => setNewDiscussion((prev) => ({ ...prev, title: event.target.value }))}
            placeholder="e.g. Tips for remembering tree traversals?"
            maxLength={180}
            showCount
          />
          <label className="field-label">Details</label>
          <Input.TextArea
            value={newDiscussion.content}
            onChange={(event) => setNewDiscussion((prev) => ({ ...prev, content: event.target.value }))}
            placeholder="Describe your question or share your thoughts with the class…"
            rows={5}
            maxLength={5000}
            showCount
          />
        </div>
      </Modal>
    </div>
  )
}

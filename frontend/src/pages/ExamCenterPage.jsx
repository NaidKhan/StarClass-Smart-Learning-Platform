import { useCallback, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Input, Progress, Select } from 'antd'
import {
  ArrowRightOutlined,
  CalendarOutlined,
  CheckCircleFilled,
  ClockCircleOutlined,
  FileDoneOutlined,
  LockOutlined,
  ReloadOutlined,
  SearchOutlined,
  TrophyOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { AttemptStatusPill, PhasePill } from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import {
  formatDateTime,
  formatMinutes,
  formatPercent,
  formatScore,
  formatShortDateTime,
  truncate,
} from '../utils/format'

const TABS = [
  { key: 'all', label: 'All exams' },
  { key: 'active', label: 'Open now' },
  { key: 'upcoming', label: 'Upcoming' },
  { key: 'ended', label: 'Ended' },
]

export default function ExamCenterPage() {
  const navigate = useNavigate()
  const [exams, setExams] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [tab, setTab] = useState('active')
  const [search, setSearch] = useState('')
  const [courseFilter, setCourseFilter] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/exams', { params: { per_page: 50 } })
      .then((res) => setExams(res.data.items || []))
      .catch((err) => setError(err.message || 'Unable to load exams.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const courses = useMemo(() => {
    const map = new Map()
    exams.forEach((exam) => {
      if (exam.course && !map.has(exam.course.id)) map.set(exam.course.id, exam.course)
    })
    return Array.from(map.values())
  }, [exams])

  const counts = useMemo(
    () => ({
      all: exams.length,
      active: exams.filter((exam) => exam.phase === 'active').length,
      upcoming: exams.filter((exam) => exam.phase === 'upcoming').length,
      ended: exams.filter((exam) => exam.phase === 'ended').length,
    }),
    [exams],
  )

  const stats = useMemo(() => {
    const openNow = exams.filter((exam) => exam.phase === 'active' && !['submitted', 'graded'].includes(exam.my_attempt?.status)).length
    const completed = exams.filter((exam) => ['submitted', 'graded'].includes(exam.my_attempt?.status)).length
    const graded = exams.filter((exam) => exam.my_attempt?.status === 'graded')
    const avg = graded.length ? graded.reduce((sum, exam) => sum + (exam.my_attempt?.percentage || 0), 0) / graded.length : null
    return { openNow, completed, graded: graded.length, avg }
  }, [exams])

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase()
    const phaseOrder = { active: 0, upcoming: 1, ended: 2 }
    return exams
      .filter((exam) => {
        if (tab !== 'all' && exam.phase !== tab) return false
        if (courseFilter && String(exam.course?.id) !== String(courseFilter)) return false
        if (term && !`${exam.title} ${exam.course?.code} ${exam.course?.title}`.toLowerCase().includes(term)) return false
        return true
      })
      .sort((a, b) => {
        const byPhase = phaseOrder[a.phase] - phaseOrder[b.phase]
        if (byPhase !== 0) return byPhase
        if (a.phase === 'active') return new Date(a.end_at) - new Date(b.end_at)
        return new Date(a.start_at) - new Date(b.start_at)
      })
  }, [exams, tab, search, courseFilter])

  const resetFilters = () => {
    setSearch('')
    setCourseFilter('')
    setTab('all')
  }

  return (
    <div className="page-stack">
      <PageHeader
        title="Exam Center"
        subtitle="View your upcoming, open and completed exams. Your timer starts when you begin an attempt."
        extra={
          <Button icon={<ReloadOutlined />} onClick={load} loading={loading}>
            Refresh
          </Button>
        }
      />

      <div className="summary-strip summary-strip-4">
        <div className="summary-strip-item">
          <span><FileDoneOutlined /> Open exams to take</span>
          <strong>{stats.openNow}</strong>
        </div>
        <div className="summary-strip-item">
          <span><CalendarOutlined /> Upcoming exams</span>
          <strong>{counts.upcoming}</strong>
        </div>
        <div className="summary-strip-item">
          <span><CheckCircleFilled /> Completed attempts</span>
          <strong>{stats.completed}</strong>
        </div>
        <div className="summary-strip-item">
          <span><TrophyOutlined /> Graded average</span>
          <strong>{stats.avg === null ? '—' : formatPercent(stats.avg)}</strong>
        </div>
      </div>

      <div className="exam-center-controls">
        <div className="phase-tabs" role="tablist">
          {TABS.map((item) => (
            <button
              key={item.key}
              type="button"
              role="tab"
              aria-selected={tab === item.key}
              className={`phase-tab ${tab === item.key ? 'active' : ''}`}
              onClick={() => setTab(item.key)}
            >
              {item.label} <span>{counts[item.key]}</span>
            </button>
          ))}
        </div>
        <div className="exam-center-filters">
          <Input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            prefix={<SearchOutlined />}
            placeholder="Search exams or courses…"
            allowClear
            style={{ width: 260 }}
          />
          <Select
            value={courseFilter || undefined}
            onChange={(value) => setCourseFilter(value || '')}
            placeholder="All courses"
            allowClear
            style={{ width: 220 }}
            options={courses.map((course) => ({ value: course.id, label: `${course.code} · ${truncate(course.title, 24)}` }))}
          />
        </div>
      </div>

      {loading ? (
        <LoadingBlock label="Loading your exams..." minHeight={320} />
      ) : error ? (
        <ErrorState message={error} onRetry={load} minHeight={320} />
      ) : filtered.length === 0 ? (
        <div className="surface-card">
          <EmptyState
            icon={<FileDoneOutlined />}
            title={exams.length === 0 ? 'No exams available yet' : 'No exams match this view'}
            description={exams.length === 0 ? 'When your teachers publish exams for your enrolled courses, they will appear here.' : 'Try another tab, clear the search box or choose a different course.'}
            action={exams.length === 0 ? null : <Button onClick={resetFilters}>Show all exams</Button>}
            minHeight={320}
          />
        </div>
      ) : (
        <div className="exam-center-list">
          {filtered.map((exam) => {
            const attempt = exam.my_attempt
            const completed = attempt && ['submitted', 'graded'].includes(attempt.status)
            const withheld = completed && exam.results_released === false
            const inProgress = attempt?.status === 'in_progress'
            let action
            let helper = null
            if (completed && withheld) {
              action = (
                <Button size="large" icon={<LockOutlined />} onClick={() => navigate(`/app/results/${attempt.id}`)}>
                  View submission status
                </Button>
              )
              helper = 'Score hidden until your teacher releases results'
            } else if (completed) {
              action = (
                <Button type="primary" size="large" icon={<ArrowRightOutlined />} iconPosition="end" onClick={() => navigate(`/app/results/${attempt.id}`)}>
                  {attempt.status === 'graded' ? 'View result' : 'View submission'}
                </Button>
              )
              helper = attempt.status === 'graded'
                ? `Submitted ${formatShortDateTime(attempt.submitted_at)}`
                : 'Waiting for teacher review of short answers'
            } else if (exam.phase === 'active') {
              action = (
                <Button type="primary" size="large" icon={<FileDoneOutlined />} onClick={() => navigate(`/app/exams/${exam.id}/take`)}>
                  {inProgress ? 'Continue exam' : 'Start exam'}
                </Button>
              )
              helper = `Closes ${formatDateTime(exam.end_at)}`
            } else if (exam.phase === 'upcoming') {
              action = <Button size="large" disabled icon={<CalendarOutlined />}>Opens {formatShortDateTime(exam.start_at)}</Button>
              helper = `Scheduled for ${formatDateTime(exam.start_at)}`
            } else {
              action = <Button size="large" disabled>{attempt ? 'Attempt ended' : 'Not attempted'}</Button>
              helper = `Closed ${formatDateTime(exam.end_at)}`
            }

            return (
              <article className={`surface-card exam-center-card phase-${exam.phase}`} key={exam.id}>
                <div className="exam-center-date">
                  <span>{new Date(exam.start_at).toLocaleDateString('en-US', { month: 'short' }).toUpperCase()}</span>
                  <strong>{new Date(exam.start_at).getDate()}</strong>
                  <small>{new Date(exam.start_at).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })}</small>
                </div>

                <div className="exam-center-body">
                  <div className="exam-center-tags">
                    <PhasePill phase={exam.phase} />
                    {attempt ? <AttemptStatusPill status={attempt.status} /> : null}
                    <span className="tag-soft">{exam.course?.code}</span>
                    <span className="muted">{exam.course?.title}</span>
                  </div>
                  <h3>{exam.title}</h3>
                  <p>{truncate(exam.description || 'No description provided.', 168)}</p>
                  <div className="exam-center-meta">
                    <span><ClockCircleOutlined /> {formatMinutes(exam.duration_minutes)}</span>
                    <span><FileDoneOutlined /> {exam.questions_count} questions</span>
                    <span><TrophyOutlined /> {exam.total_points} points</span>
                    <span><CheckCircleFilled /> Pass at {exam.pass_score}%</span>
                    <span className="muted">By {exam.teacher?.full_name}</span>
                  </div>
                </div>

                <div className="exam-center-side">
                  {completed && withheld ? (
                    <div className="exam-score-circle pending">
                      <strong><LockOutlined /></strong>
                      <span>Results withheld by teacher</span>
                    </div>
                  ) : completed && attempt.status === 'graded' ? (
                    <div className={`exam-score-circle ${attempt.percentage >= exam.pass_score ? 'pass' : 'fail'}`}>
                      <strong>{formatScore(attempt.percentage)}%</strong>
                      <span>{formatScore(attempt.score)} / {attempt.total_points} pts</span>
                    </div>
                  ) : completed && attempt.status === 'submitted' ? (
                    <div className="exam-score-circle pending">
                      <strong>{formatScore(attempt.score)}</strong>
                      <span>Objective pts · pending review</span>
                    </div>
                  ) : null}
                  {completed && attempt.status === 'graded' && !withheld ? (
                    <Progress
                      percent={attempt.percentage}
                      showInfo={false}
                      strokeColor={attempt.percentage >= exam.pass_score ? '#16A34A' : '#EF4444'}
                      trailColor="#EEF0F8"
                      size={['100%', 6]}
                    />
                  ) : null}
                  {action}
                  {helper ? <small className="exam-center-helper">{helper}</small> : null}
                </div>
              </article>
            )
          })}
        </div>
      )}
    </div>
  )
}

import { useCallback, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Input, Select } from 'antd'
import {
  ArrowRightOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
  PlayCircleOutlined,
  ReloadOutlined,
  SearchOutlined,
  TeamOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import AvatarBadge from '../components/AvatarBadge'
import { LiveStatusPill } from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { COVER_GRADIENTS, formatDateTime, formatShortDateTime, truncate } from '../utils/format'

const TABS = [
  { key: 'all', label: 'All sessions' },
  { key: 'live', label: 'Live now' },
  { key: 'scheduled', label: 'Upcoming' },
  { key: 'ended', label: 'Ended' },
]

export default function LiveListPage() {
  const navigate = useNavigate()
  const [sessions, setSessions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [tab, setTab] = useState('all')
  const [search, setSearch] = useState('')
  const [courseFilter, setCourseFilter] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/live-sessions', { params: { per_page: 50 } })
      .then((res) => setSessions(res.data.items || []))
      .catch((err) => setError(err.message || 'Unable to load live sessions.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const courses = useMemo(() => {
    const map = new Map()
    sessions.forEach((session) => {
      if (session.course && !map.has(session.course.id)) map.set(session.course.id, session.course)
    })
    return Array.from(map.values())
  }, [sessions])

  const counts = useMemo(
    () => ({
      all: sessions.length,
      live: sessions.filter((item) => item.status === 'live').length,
      scheduled: sessions.filter((item) => item.status === 'scheduled').length,
      ended: sessions.filter((item) => item.status === 'ended').length,
    }),
    [sessions],
  )

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase()
    const order = { live: 0, scheduled: 1, ended: 2 }
    return sessions
      .filter((session) => {
        if (tab !== 'all' && session.status !== tab) return false
        if (courseFilter && String(session.course?.id) !== String(courseFilter)) return false
        if (term && !`${session.title} ${session.course?.code} ${session.course?.title} ${session.teacher?.full_name}`.toLowerCase().includes(term)) return false
        return true
      })
      .sort((a, b) => {
        const byStatus = order[a.status] - order[b.status]
        if (byStatus !== 0) return byStatus
        if (a.status === 'live') return new Date(a.start_at) - new Date(b.start_at)
        if (a.status === 'scheduled') return new Date(a.start_at) - new Date(b.start_at)
        return new Date(b.start_at) - new Date(a.start_at)
      })
  }, [sessions, tab, search, courseFilter])

  const resetFilters = () => {
    setTab('all')
    setSearch('')
    setCourseFilter('')
  }

  return (
    <div className="page-stack">
      <PageHeader
        title="Live Sessions"
        subtitle="Join live classes, ask questions and chat with your classmates and teacher in real time."
        extra={
          <Button icon={<ReloadOutlined />} onClick={load} loading={loading}>
            Refresh
          </Button>
        }
      />

      <div className="summary-strip summary-strip-3">
        <div className="summary-strip-item"><span><span className="live-dot" /> Live right now</span><strong>{counts.live}</strong></div>
        <div className="summary-strip-item"><span><CalendarOutlined /> Upcoming sessions</span><strong>{counts.scheduled}</strong></div>
        <div className="summary-strip-item"><span><ClockCircleOutlined /> Past sessions</span><strong>{counts.ended}</strong></div>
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
            placeholder="Search live sessions…"
            allowClear
            style={{ width: 250 }}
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
        <LoadingBlock label="Loading live sessions..." minHeight={320} />
      ) : error ? (
        <ErrorState message={error} onRetry={load} minHeight={320} />
      ) : filtered.length === 0 ? (
        <div className="surface-card">
          <EmptyState
            icon={<VideoCameraOutlined />}
            title={sessions.length === 0 ? 'No live sessions available yet' : 'No sessions match this view'}
            description={sessions.length === 0 ? 'When your teachers schedule live classes for your courses, they will appear here.' : 'Try another tab, clear the search or pick a different course.'}
            action={sessions.length > 0 ? <Button onClick={resetFilters}>Show all sessions</Button> : null}
            minHeight={320}
          />
        </div>
      ) : (
        <div className="live-room-grid">
          {filtered.map((session) => {
            const gradient = COVER_GRADIENTS[session.course?.cover_color] || COVER_GRADIENTS.indigo
            return (
              <article className={`surface-card live-room-card ${session.status === 'live' ? 'is-live' : ''}`} key={session.id}>
                <div className="live-room-cover" style={{ background: gradient }}>
                  <div className="live-room-cover-top">
                    <LiveStatusPill status={session.status} />
                    <span className="live-room-code">{session.meeting_code}</span>
                  </div>
                  <div className="live-room-cover-icon"><VideoCameraOutlined /></div>
                  <div className="live-room-cover-bottom">
                    <span>{session.course?.code}</span>
                    <span>{session.course?.category}</span>
                  </div>
                </div>
                <div className="live-room-body">
                  <div className="live-room-tags">
                    <span className="tag-soft">{session.course?.code}</span>
                    <span className="muted">{truncate(session.course?.title, 36)}</span>
                  </div>
                  <h3>{session.title}</h3>
                  <p>{truncate(session.description || 'No description provided.', 118)}</p>
                  <div className="live-room-host">
                    <AvatarBadge user={session.teacher} size={36} />
                    <div>
                      <strong>{session.teacher?.full_name}</strong>
                      <span>Host teacher</span>
                    </div>
                  </div>
                  <div className="live-room-meta">
                    <span><CalendarOutlined /> {formatShortDateTime(session.start_at)}</span>
                    <span><TeamOutlined /> {session.participant_count} participants</span>
                  </div>
                  <div className="live-room-note">
                    {session.status === 'live' && <><span className="live-dot" /> Class is in progress — join now to chat and ask questions.</>}
                    {session.status === 'scheduled' && <>Starts {formatDateTime(session.start_at)}. You can enter the waiting room early.</>}
                    {session.status === 'ended' && <>Ended {formatDateTime(session.end_at)}. Chat history is available to read.</>}
                  </div>
                  <Button
                    type={session.status === 'live' ? 'primary' : 'default'}
                    size="large"
                    block
                    icon={session.status === 'live' ? <PlayCircleOutlined /> : <ArrowRightOutlined />}
                    iconPosition="end"
                    onClick={() => navigate(`/app/live/${session.id}/room`)}
                  >
                    {session.status === 'live' ? 'Join live room' : session.status === 'scheduled' ? 'Enter waiting room' : 'View session chat'}
                  </Button>
                </div>
              </article>
            )
          })}
        </div>
      )}
    </div>
  )
}

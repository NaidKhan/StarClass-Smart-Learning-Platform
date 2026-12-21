import { useCallback, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from 'antd'
import {
  BellOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  FileDoneOutlined,
  MessageOutlined,
  ReloadOutlined,
  RightOutlined,
  SafetyCertificateOutlined,
  TeamOutlined,
  TrophyOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { formatDateTime, fromNow } from '../utils/format'

const TYPE_META = {
  live: { label: 'Live classes', icon: <VideoCameraOutlined />, tone: 'rose' },
  exam: { label: 'Exams', icon: <FileDoneOutlined />, tone: 'indigo' },
  result: { label: 'Results', icon: <TrophyOutlined />, tone: 'green' },
  announcement: { label: 'Announcements', icon: <MessageOutlined />, tone: 'teal' },
  grading: { label: 'Grading', icon: <ClockCircleOutlined />, tone: 'amber' },
  system: { label: 'System', icon: <SafetyCertificateOutlined />, tone: 'slate' },
  user: { label: 'Users', icon: <TeamOutlined />, tone: 'blue' },
}

export default function NotificationsPage() {
  const navigate = useNavigate()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('all')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/notifications')
      .then((res) => setItems(res.data.items || []))
      .catch((err) => setError(err.message || 'Unable to load notifications.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const counts = useMemo(() => {
    const map = { all: items.length }
    items.forEach((item) => {
      map[item.type] = (map[item.type] || 0) + 1
    })
    return map
  }, [items])

  const availableTypes = useMemo(() => {
    const seen = new Set(items.map((item) => item.type))
    return Object.keys(TYPE_META).filter((key) => seen.has(key))
  }, [items])

  const filtered = filter === 'all' ? items : items.filter((item) => item.type === filter)

  return (
    <div className="page-stack">
      <PageHeader
        title="Notifications"
        subtitle="Live classes, open exams, fresh results, grading requests and important updates — all in one feed."
        extra={
          <Button icon={<ReloadOutlined />} loading={loading} onClick={load}>
            Refresh
          </Button>
        }
      />

      <div className="notif-filter-row">
        <button type="button" className={`notif-chip ${filter === 'all' ? 'active' : ''}`} onClick={() => setFilter('all')}>
          <BellOutlined /> All <span>{counts.all || 0}</span>
        </button>
        {availableTypes.map((type) => (
          <button
            key={type}
            type="button"
            className={`notif-chip ${filter === type ? 'active' : ''}`}
            onClick={() => setFilter(type)}
          >
            {TYPE_META[type].icon} {TYPE_META[type].label} <span>{counts[type] || 0}</span>
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingBlock label="Loading your notifications..." minHeight={320} />
      ) : error ? (
        <ErrorState message={error} onRetry={load} minHeight={320} />
      ) : filtered.length === 0 ? (
        <div className="surface-card">
          <EmptyState
            icon={<CheckCircleOutlined />}
            title={items.length === 0 ? 'You are all caught up!' : 'No notifications in this category'}
            description={items.length === 0 ? 'New grades, live sessions and announcements will appear here as they happen.' : 'Choose another category to see more updates.'}
            action={filter !== 'all' ? <Button onClick={() => setFilter('all')}>Show all notifications</Button> : null}
            minHeight={320}
          />
        </div>
      ) : (
        <div className="notif-list">
          {filtered.map((item) => {
            const meta = TYPE_META[item.type] || TYPE_META.system
            return (
              <article className={`surface-card notif-card notif-${meta.tone}`} key={item.id}>
                <div className={`notif-icon notif-icon-${meta.tone}`}>{meta.icon}</div>
                <div className="notif-body">
                  <div className="notif-meta">
                    <span className="tag-soft">{meta.label}</span>
                    <span title={formatDateTime(item.created_at)}>{fromNow(item.created_at)}</span>
                  </div>
                  <h3>{item.title}</h3>
                  <p>{item.description}</p>
                </div>
                {item.link ? (
                  <Button className="notif-action" onClick={() => navigate(item.link)} icon={<RightOutlined />} iconPosition="end">
                    Open
                  </Button>
                ) : null}
              </article>
            )
          })}
        </div>
      )}
    </div>
  )
}

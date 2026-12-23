import { useCallback, useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Input, Progress, Table } from 'antd'
import {
  ArrowRightOutlined,
  BarChartOutlined,
  CheckCircleFilled,
  ClockCircleOutlined,
  FileDoneOutlined,
  LockOutlined,
  ReadOutlined,
  SearchOutlined,
  TrophyOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { CourseCoverMini } from '../components/CourseCover'
import { AttemptStatusPill } from '../components/StatusTags'
import { EmptyState, ErrorState } from '../components/Feedback'
import { formatDateTime, formatPercent, formatScore, truncate } from '../utils/format'

const TABS = [
  { key: 'all', label: 'All attempts' },
  { key: 'graded', label: 'Graded' },
  { key: 'submitted', label: 'Pending review' },
]

export default function ResultsPage() {
  const navigate = useNavigate()
  const [attempts, setAttempts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [tab, setTab] = useState('all')
  const [search, setSearch] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/attempts/my')
      .then((res) => setAttempts(res.data || []))
      .catch((err) => setError(err.message || 'Unable to load your results.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const stats = useMemo(() => {
    const graded = attempts.filter((item) => item.status === 'graded')
    const pending = attempts.filter((item) => item.status === 'submitted')
    const avg = graded.length ? graded.reduce((sum, item) => sum + item.percentage, 0) / graded.length : null
    const best = graded.length ? Math.max(...graded.map((item) => item.percentage)) : null
    const passed = graded.filter((item) => item.passed).length
    return { total: attempts.length, graded: graded.length, pending: pending.length, avg, best, passed }
  }, [attempts])

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase()
    return attempts.filter((item) => {
      if (tab !== 'all' && item.status !== tab) return false
      if (term && !`${item.exam_title} ${item.course?.code} ${item.course?.title}`.toLowerCase().includes(term)) return false
      return true
    })
  }, [attempts, tab, search])

  const columns = [
    {
      title: 'Exam',
      key: 'exam',
      render: (_, row) => (
        <div className="table-course-cell">
          <CourseCoverMini course={row.course} />
          <div>
            <strong>{truncate(row.exam_title, 46)}</strong>
            <span>{row.course?.code} · {truncate(row.course?.title, 34)}</span>
          </div>
        </div>
      ),
    },
    {
      title: 'Submitted',
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 190,
      render: (value) => (value ? <span className="muted">{formatDateTime(value)}</span> : <span className="muted">Not submitted</span>),
    },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 148, render: (value) => <AttemptStatusPill status={value} /> },
    {
      title: 'Score',
      key: 'score',
      width: 230,
      render: (_, row) => {
        if (row.status === 'in_progress') return <span className="muted">Attempt in progress · autosaving</span>
        if (row.results_released === false && ['submitted', 'graded'].includes(row.status)) {
          return (
            <div className="table-two-line">
              <strong><LockOutlined /> Awaiting teacher release</strong>
              <span>Submitted {formatDateTime(row.submitted_at)} — score hidden until released</span>
            </div>
          )
        }
        if (row.status === 'submitted') {
          return (
            <div className="table-two-line">
              <strong>{formatScore(row.score)} / {row.total_points} pts (objective)</strong>
              <span>Short answers awaiting review</span>
            </div>
          )
        }
        return (
          <div className="result-score-cell">
            <div className="result-score-cell-top">
              <strong>{formatScore(row.score)} / {row.total_points} pts</strong>
              <span className={row.passed ? 'text-success' : 'text-danger'}>
                {formatPercent(row.percentage)} · {row.passed ? 'Passed' : 'Not passed'}
              </span>
            </div>
            <Progress
              percent={row.percentage}
              showInfo={false}
              strokeColor={row.passed ? '#16A34A' : '#EF4444'}
              trailColor="#EEF0F8"
              size={['100%', 6]}
            />
          </div>
        )
      },
    },
    {
      title: 'Action',
      key: 'action',
      width: 140,
      render: (_, row) => {
        const withheld = row.results_released === false && ['submitted', 'graded'].includes(row.status)
        return (
        <Button
          type={row.status === 'submitted' && !withheld ? 'primary' : 'default'}
          icon={<ArrowRightOutlined />}
          iconPosition="end"
          onClick={() => navigate(row.status === 'in_progress' ? `/app/exams/${row.exam_id}/take` : `/app/results/${row.id}`)}
        >
          {row.status === 'in_progress' ? 'Continue exam' : withheld ? 'View status' : row.status === 'submitted' ? 'View submission' : 'View result'}
        </Button>
        )
      },
    },
  ]

  return (
    <div className="page-stack">
      <PageHeader
        title="My Results"
        subtitle="Review your exam scores, percentage, pass status and teacher feedback."
        extra={
          <Button icon={<ReadOutlined />} onClick={() => navigate('/app/exams')}>
            Go to Exam Center
          </Button>
        }
      />

      <div className="summary-strip summary-strip-4">
        <div className="summary-strip-item"><span><FileDoneOutlined /> Attempts</span><strong>{stats.total}</strong></div>
        <div className="summary-strip-item"><span><CheckCircleFilled /> Passed</span><strong>{stats.passed} <small>/ {stats.graded} graded</small></strong></div>
        <div className="summary-strip-item"><span><BarChartOutlined /> Average score</span><strong>{stats.avg === null ? '—' : formatPercent(stats.avg)}</strong></div>
        <div className="summary-strip-item"><span><TrophyOutlined /> Best score</span><strong>{stats.best === null ? '—' : formatPercent(stats.best)}</strong></div>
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
              {item.label}
              <span>{item.key === 'all' ? stats.total : item.key === 'graded' ? stats.graded : stats.pending}</span>
            </button>
          ))}
        </div>
        <div className="exam-center-filters">
          <Input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            prefix={<SearchOutlined />}
            placeholder="Search by exam or course…"
            allowClear
            style={{ width: 280 }}
          />
        </div>
      </div>

      <div className="surface-card table-card">
        {error ? (
          <ErrorState message={error} onRetry={load} />
        ) : (
          <Table
            rowKey="id"
            loading={loading}
            columns={columns}
            dataSource={filtered}
            scroll={{ x: 940 }}
            pagination={{ pageSize: 8, showSizeChanger: false, hideOnSinglePage: true }}
            locale={{
              emptyText: (
                <EmptyState
                  icon={<ClockCircleOutlined />}
                  title={attempts.length === 0 ? 'No exam attempts yet' : 'No attempts match this view'}
                  description={attempts.length === 0 ? 'When you take an exam, your score and detailed review will appear here.' : 'Try another tab or clear the search box.'}
                  action={attempts.length === 0 ? <Button type="primary" icon={<FileDoneOutlined />} onClick={() => navigate('/app/exams')}>Browse exams</Button> : null}
                  minHeight={280}
                />
              ),
            }}
          />
        )}
      </div>
    </div>
  )
}

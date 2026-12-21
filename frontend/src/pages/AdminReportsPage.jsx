import { useCallback, useEffect, useState } from 'react'
import { Button, Table, Tooltip } from 'antd'
import {
  BarChartOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  DownloadOutlined,
  FileDoneOutlined,
  ReloadOutlined,
  SafetyCertificateOutlined,
  TeamOutlined,
  TrophyOutlined,
} from '@ant-design/icons'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip as ReTooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import StatCard from '../components/StatCard'
import AvatarBadge from '../components/AvatarBadge'
import { CourseCoverMini } from '../components/CourseCover'
import { CourseStatusPill, RolePill } from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { toast } from '../utils/feedback'
import { formatDateTime, formatNumber, formatPercent, formatScore, fromNow } from '../utils/format'

const BAR_COLORS = ['#5B4BFF', '#0D9488', '#F59E0B', '#E11D48', '#2563EB', '#7C3AED', '#059669', '#475569']

export default function AdminReportsPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/admin/reports')
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message || 'Unable to load reports.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const exportCsv = () => {
    if (!data) return
    const headers = [
      'Course ID', 'Course Code', 'Course Title', 'Category', 'Status', 'Teacher',
      'Students', 'Exams', 'Questions', 'Live Sessions', 'Graded Attempts',
      'Pending Grading', 'Average Percentage', 'Pass Rate',
    ]
    const escape = (value) => `"${String(value ?? '').replace(/"/g, '""')}"`
    const lines = [headers.map(escape).join(',')]
    data.courses.forEach((row) => {
      lines.push([
        row.id, row.code, row.title, row.category, row.status, row.teacher?.full_name,
        row.students_count, row.exams_count, row.questions_count, row.live_sessions_count,
        row.attempts_count, row.pending_grading_count,
        row.average_percentage ?? '', row.pass_rate ?? '',
      ].map(escape).join(','))
    })
    const blob = new Blob([`\uFEFF${lines.join('\r\n')}`], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `starclass-course-report-${new Date().toISOString().slice(0, 10)}.csv`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
    toast.success('Course performance report exported as CSV.')
  }

  if (loading && !data) return <LoadingBlock label="Generating reports..." minHeight={420} />
  if (error && !data) return <ErrorState message={error} onRetry={load} minHeight={420} />
  if (!data) return null

  const { summary, courses, top_students: topStudents, recent_audit_logs: auditLogs } = data
  const chartData = courses
    .filter((course) => course.average_percentage !== null)
    .slice(0, 8)
    .map((course) => ({
      name: course.code,
      average: course.average_percentage,
      passRate: course.pass_rate || 0,
    }))

  const courseColumns = [
    {
      title: 'Course',
      key: 'course',
      render: (_, row) => (
        <div className="table-course-cell">
          <CourseCoverMini course={row} />
          <div>
            <strong>{row.title}</strong>
            <span>{row.code} · {row.category}</span>
          </div>
        </div>
      ),
    },
    {
      title: 'Teacher',
      key: 'teacher',
      width: 148,
      render: (_, row) => <span>{row.teacher?.full_name || '—'}</span>,
    },
    { title: 'Students', dataIndex: 'students_count', key: 'students', width: 88, sorter: (a, b) => a.students_count - b.students_count, render: (value) => <strong>{value}</strong> },
    { title: 'Exams', dataIndex: 'exams_count', key: 'exams', width: 76 },
    { title: 'Attempts', dataIndex: 'attempts_count', key: 'attempts', width: 88 },
    {
      title: 'Avg. score',
      dataIndex: 'average_percentage',
      key: 'average_percentage',
      width: 104,
      sorter: (a, b) => (a.average_percentage ?? -1) - (b.average_percentage ?? -1),
      render: (value) => (value === null ? <span className="muted">—</span> : <strong>{formatPercent(value)}</strong>),
    },
    {
      title: 'Pass rate',
      dataIndex: 'pass_rate',
      key: 'pass_rate',
      width: 98,
      render: (value) => (value === null ? <span className="muted">—</span> : formatPercent(value)),
    },
    {
      title: 'Pending',
      dataIndex: 'pending_grading_count',
      key: 'pending',
      width: 88,
      render: (value) => (value ? <span className="pill pill-amber">{value}</span> : <span className="muted">0</span>),
    },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 116, render: (value) => <CourseStatusPill status={value} /> },
  ]

  const studentColumns = [
    {
      title: '#',
      key: 'rank',
      width: 48,
      render: (_, __, index) => <span className={`rank-badge rank-${index + 1}`}>{index + 1}</span>,
    },
    {
      title: 'Student',
      key: 'student',
      render: (_, row) => (
        <div className="table-user-cell">
          <AvatarBadge user={row} size={34} />
          <div>
            <strong>{row.full_name}</strong>
            <span>{row.student_no || row.email}</span>
          </div>
        </div>
      ),
    },
    { title: 'Graded attempts', dataIndex: 'attempts', key: 'attempts', width: 132, align: 'center' },
    {
      title: 'Average score',
      dataIndex: 'average_score',
      key: 'average_score',
      width: 124,
      align: 'right',
      render: (value) => <strong>{formatPercent(value)}</strong>,
    },
  ]

  return (
    <div className="page-stack">
      <PageHeader
        title="Reports & Audit Log"
        subtitle="Course performance, top students and a traceable record of key platform actions."
        extra={
          <div className="builder-head-actions">
            <Button icon={<ReloadOutlined />} onClick={load} loading={loading}>Refresh</Button>
            <Button type="primary" icon={<DownloadOutlined />} onClick={exportCsv}>Export CSV</Button>
          </div>
        }
      />

      <div className="report-meta-line">
        <span><ClockCircleOutlined /> Report generated {formatDateTime(data.generated_at)}</span>
        <span>·</span>
        <span>All figures are calculated live from the database.</span>
      </div>

      <section className="stats-grid stats-grid-4">
        <StatCard icon={<TeamOutlined />} tone="indigo" label="Total users" value={formatNumber(summary.total_users)} hint={`${summary.students} students · ${summary.teachers} teachers · ${summary.admins} admins`} />
        <StatCard icon={<FileDoneOutlined />} tone="teal" label="Courses" value={summary.total_courses} hint="Across all categories and statuses" />
        <StatCard icon={<CheckCircleOutlined />} tone="amber" label="Graded attempts" value={formatNumber(summary.total_attempts)} hint="Submitted attempts with final grades" />
        <StatCard icon={<TrophyOutlined />} tone="green" label="Average score" value={summary.average_percentage === null ? '—' : formatPercent(summary.average_percentage)} hint="Average percentage across graded courses" />
      </section>

      <section className="surface-card dash-section">
        <div className="section-row">
          <div>
            <h2>Course performance overview</h2>
            <p>Average exam percentage and pass rate for each graded course</p>
          </div>
          <BarChartOutlined className="section-row-icon" />
        </div>
        {chartData.length === 0 ? (
          <EmptyState icon={<BarChartOutlined />} title="No graded exams yet" description="Once students submit exams and teachers finalize grading, course performance will appear here." minHeight={220} />
        ) : (
          <div className="chart-box" style={{ height: 300 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 10, right: 16, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="4 4" vertical={false} stroke="#EEF0F6" />
                <XAxis dataKey="name" tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                <YAxis domain={[0, 100]} tickLine={false} axisLine={false} tick={{ fill: '#667085', fontSize: 12 }} />
                <ReTooltip cursor={{ fill: '#F5F4FF' }} formatter={(value, name) => [`${formatScore(value)}%`, name === 'average' ? 'Average score' : 'Pass rate']} contentStyle={{ borderRadius: 12, border: '1px solid #EEF0F6', boxShadow: '0 10px 30px rgba(16,24,40,.08)' }} />
                <Bar dataKey="average" name="Average score" radius={[8, 8, 0, 0]} barSize={28}>
                  {chartData.map((entry, index) => <Cell key={entry.name} fill={BAR_COLORS[index % BAR_COLORS.length]} />)}
                </Bar>
                <Bar dataKey="passRate" name="Pass rate" radius={[8, 8, 0, 0]} barSize={28} fill="#CBD5E1" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </section>

      <section className="surface-card table-card">
        <div className="section-row section-row-pad">
          <div>
            <h2>Course performance details</h2>
            <p>Enrollment, exam activity, average scores and pending grading for every course</p>
          </div>
          <span className="pill pill-indigo">{courses.length} courses</span>
        </div>
        <Table
          rowKey="id"
          columns={courseColumns}
          dataSource={courses}
          scroll={{ x: 1180 }}
          pagination={false}
          locale={{ emptyText: <EmptyState icon={<FileDoneOutlined />} title="No courses found" minHeight={200} /> }}
        />
      </section>

      <div className="dash-grid-main">
        <section className="surface-card table-card">
          <div className="section-row section-row-pad">
            <div>
              <h2>Top students</h2>
              <p>Ranked by average score across graded attempts</p>
            </div>
            <TrophyOutlined className="section-row-icon" />
          </div>
          <Table
            rowKey="id"
            columns={studentColumns}
            dataSource={topStudents}
            pagination={false}
            locale={{ emptyText: <EmptyState icon={<TrophyOutlined />} title="No graded attempts yet" minHeight={200} /> }}
          />
        </section>

        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Audit log</h2>
              <p>Most recent platform actions</p>
            </div>
            <SafetyCertificateOutlined className="section-row-icon" />
          </div>
          {auditLogs.length === 0 ? (
            <EmptyState icon={<SafetyCertificateOutlined />} title="No audit entries yet" minHeight={180} />
          ) : (
            <div className="audit-timeline">
              {auditLogs.map((log) => (
                <div className="audit-timeline-row" key={log.id}>
                  <div className="audit-timeline-dot" />
                  <div className="audit-timeline-body">
                    <div className="audit-timeline-head">
                      <strong>{log.action.replace(/[._]/g, ' ')}</strong>
                      <Tooltip title={formatDateTime(log.created_at)}>
                        <span>{fromNow(log.created_at)}</span>
                      </Tooltip>
                    </div>
                    <p>{log.detail}</p>
                    <small>
                      {log.user ? (
                        <><AvatarBadge user={log.user} size={18} /> {log.user.full_name} <RolePill role={log.user.role} /></>
                      ) : 'System'}
                    </small>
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

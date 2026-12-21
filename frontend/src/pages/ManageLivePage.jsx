import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Button, DatePicker, Form, Input, Modal, Select, Table, Tooltip } from 'antd'
import {
  CalendarOutlined,
  CopyOutlined,
  DeleteOutlined,
  EditOutlined,
  PlayCircleOutlined,
  PlusOutlined,
  ReloadOutlined,
  SearchOutlined,
  StopOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import { LiveStatusPill } from '../components/StatusTags'
import { EmptyState, ErrorState } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import { dayjs, formatDateTime, truncate } from '../utils/format'

const { RangePicker } = DatePicker

export default function ManageLivePage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [form] = Form.useForm()

  const [sessions, setSessions] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [courses, setCourses] = useState([])
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [courseFilter, setCourseFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [actingId, setActingId] = useState(null)

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/live-sessions', {
        params: { search, course_id: courseFilter || undefined, status: statusFilter || undefined, per_page: 50 },
      })
      .then((res) => {
        setSessions(res.data.items || [])
        setTotal(res.data.total || 0)
      })
      .catch((err) => setError(err.message || 'Unable to load live sessions.'))
      .finally(() => setLoading(false))
  }, [search, courseFilter, statusFilter])

  useEffect(() => {
    load()
  }, [load])

  useEffect(() => {
    api
      .get('/courses', { params: { per_page: 100 } })
      .then((res) => setCourses(res.data.items || []))
      .catch(() => {})
  }, [])

  const openCreate = useCallback(() => {
    setEditing(null)
    form.resetFields()
    form.setFieldsValue({
      course_id: courseFilter ? Number(courseFilter) : (courses.find((course) => course.status === 'published')?.id || courses[0]?.id),
      title: '',
      description: '',
      dateRange: [dayjs().add(1, 'day').startOf('hour'), dayjs().add(1, 'day').startOf('hour').add(1, 'hour')],
    })
    setModalOpen(true)
  }, [form, courseFilter, courses])

  useEffect(() => {
    if (searchParams.get('new') === '1') {
      openCreate()
      setSearchParams({}, { replace: true })
    }
  }, [searchParams, setSearchParams, openCreate])

  const openEdit = (session) => {
    if (session.status !== 'scheduled') {
      toast.warning('Only scheduled sessions can be edited. Live and ended sessions keep their original schedule.')
      return
    }
    setEditing(session)
    form.setFieldsValue({
      course_id: session.course_id,
      title: session.title,
      description: session.description || '',
      dateRange: [dayjs(session.start_at), dayjs(session.end_at)],
    })
    setModalOpen(true)
  }

  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      const [start, end] = values.dateRange
      const payload = {
        course_id: values.course_id,
        title: values.title.trim(),
        description: values.description?.trim() || '',
        start_at: start.toISOString(),
        end_at: end.toISOString(),
      }
      setSaving(true)
      if (editing) {
        await api.put(`/live-sessions/${editing.id}`, payload)
        toast.success('Live session updated.')
      } else {
        const res = await api.post('/live-sessions', payload)
        toast.success(`Live session scheduled. Meeting code: ${res.data.meeting_code}`)
      }
      setModalOpen(false)
      load()
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save the live session.')
    } finally {
      setSaving(false)
    }
  }

  const handleStart = (session) => {
    getModal()?.confirm({
      title: `Start “${session.title}” now?`,
      message: 'Students will be notified that the live session is in progress. You will enter the live room immediately.',
      okText: 'Start session',
      icon: <PlayCircleOutlined style={{ color: '#5B4BFF' }} />,
      onOk: async () => {
        setActingId(session.id)
        try {
          await api.post(`/live-sessions/${session.id}/start`)
          toast.success('Live session started. You are the host.')
          navigate(`/app/live/${session.id}/room`)
        } catch (err) {
          toast.error(err.message || 'Unable to start the session.')
        } finally {
          setActingId(null)
        }
      },
    })
  }

  const handleEnd = (session) => {
    getModal()?.confirm({
      title: `End “${session.title}”?`,
      message: 'Chat will become read-only for everyone and the session cannot be restarted. You can schedule a new session if needed.',
      okText: 'End session',
      okButtonProps: { danger: true },
      onOk: async () => {
        setActingId(session.id)
        try {
          await api.post(`/live-sessions/${session.id}/end`)
          toast.success('Live session ended.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to end the session.')
        } finally {
          setActingId(null)
        }
      },
    })
  }

  const handleDelete = (session) => {
    if (session.status === 'live') {
      toast.warning('End the live session before deleting it.')
      return
    }
    getModal()?.confirm({
      title: `Delete “${session.title}”?`,
      message: 'The session and its entire chat history will be permanently removed.',
      okText: 'Delete session',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/live-sessions/${session.id}`)
          toast.success('Live session deleted.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to delete the session.')
        }
      },
    })
  }

  const copyCode = async (code) => {
    try {
      await navigator.clipboard.writeText(code)
      toast.success(`Meeting code ${code} copied.`)
    } catch {
      toast.info(`Meeting code: ${code}`)
    }
  }

  const resetFilters = () => {
    setSearchInput('')
    setSearch('')
    setCourseFilter('')
    setStatusFilter('')
  }

  const hasFilters = Boolean(search || courseFilter || statusFilter)

  const columns = [
    {
      title: 'Session',
      key: 'session',
      render: (_, row) => (
        <div className="exam-table-cell">
          <div className={`exam-table-icon live-table-icon ${row.status === 'live' ? 'live' : ''}`}><VideoCameraOutlined /></div>
          <div>
            <strong>{row.title}</strong>
            <span>{row.course?.code} · {truncate(row.course?.title, 34)}</span>
          </div>
        </div>
      ),
    },
    {
      title: 'Schedule',
      key: 'schedule',
      width: 194,
      render: (_, row) => (
        <div className="table-two-line">
          <strong><CalendarOutlined /> {formatDateTime(row.start_at)}</strong>
          <span>to {formatDateTime(row.end_at)}</span>
        </div>
      ),
    },
    {
      title: 'Code',
      dataIndex: 'meeting_code',
      key: 'meeting_code',
      width: 142,
      render: (value) => (
        <button type="button" className="code-copy-btn" onClick={() => copyCode(value)} title="Copy meeting code">
          {value} <CopyOutlined />
        </button>
      ),
    },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 110, render: (value) => <LiveStatusPill status={value} /> },
    {
      title: 'Activity',
      key: 'activity',
      width: 112,
      render: (_, row) => (
        <div className="table-two-line">
          <strong>{row.messages_count} messages</strong>
          <span>{row.participant_count} invited</span>
        </div>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      width: 196,
      render: (_, row) => (
        <div className="table-actions">
          {row.status === 'scheduled' ? (
            <Button size="small" type="primary" icon={<PlayCircleOutlined />} loading={actingId === row.id} onClick={() => handleStart(row)}>
              Start
            </Button>
          ) : row.status === 'live' ? (
            <Button size="small" type="primary" icon={<VideoCameraOutlined />} onClick={() => navigate(`/app/live/${row.id}/room`)}>
              Enter
            </Button>
          ) : (
            <Button size="small" icon={<SearchOutlined />} onClick={() => navigate(`/app/live/${row.id}/room`)}>
              View chat
            </Button>
          )}
          {row.status === 'live' ? (
            <Tooltip title="End session">
              <Button size="small" danger icon={<StopOutlined />} loading={actingId === row.id} onClick={() => handleEnd(row)} />
            </Tooltip>
          ) : null}
          <Tooltip title={row.status === 'scheduled' ? 'Edit schedule' : 'Only scheduled sessions can be edited'}>
            <Button size="small" icon={<EditOutlined />} disabled={row.status !== 'scheduled'} onClick={() => openEdit(row)} />
          </Tooltip>
          <Tooltip title={row.status === 'live' ? 'End the session before deleting' : 'Delete session'}>
            <Button size="small" danger icon={<DeleteOutlined />} disabled={row.status === 'live'} onClick={() => handleDelete(row)} />
          </Tooltip>
        </div>
      ),
    },
  ]

  return (
    <div className="page-stack">
      <PageHeader
        title="Live Sessions"
        subtitle={user.role === 'admin' ? 'Oversee every live class across the platform and step in when needed.' : 'Schedule live classes, open the virtual classroom and host real-time chat and Q&A.'}
        extra={
          <Button type="primary" size="large" icon={<PlusOutlined />} onClick={openCreate}>
            Schedule session
          </Button>
        }
      />

      <div className="filter-bar">
        <Input.Search
          value={searchInput}
          onChange={(event) => {
            setSearchInput(event.target.value)
            if (!event.target.value) setSearch('')
          }}
          onSearch={(value) => setSearch(value.trim())}
          placeholder="Search sessions by title or description…"
          allowClear
          enterButton={<><SearchOutlined /> Search</>}
          size="large"
          className="filter-search"
        />
        <Select
          value={courseFilter || undefined}
          onChange={(value) => setCourseFilter(value || '')}
          placeholder="All courses"
          allowClear
          size="large"
          className="filter-select"
          options={courses.map((course) => ({ value: String(course.id), label: `${course.code} · ${truncate(course.title, 24)}` }))}
        />
        <Select
          value={statusFilter || undefined}
          onChange={(value) => setStatusFilter(value || '')}
          placeholder="All statuses"
          allowClear
          size="large"
          className="filter-select filter-select-sm"
          options={[
            { value: 'scheduled', label: 'Scheduled' },
            { value: 'live', label: 'Live now' },
            { value: 'ended', label: 'Ended' },
          ]}
        />
        {hasFilters ? <Button size="large" icon={<ReloadOutlined />} onClick={resetFilters}>Reset</Button> : null}
      </div>

      <div className="surface-card table-card">
        {error ? (
          <ErrorState message={error} onRetry={load} />
        ) : (
          <Table
            rowKey="id"
            loading={loading}
            columns={columns}
            dataSource={sessions}
            scroll={{ x: 900 }}
            pagination={{ pageSize: 7, showSizeChanger: false, hideOnSinglePage: true, showTotal: (count) => `${count} session${count === 1 ? '' : 's'}` }}
            locale={{
              emptyText: (
                <EmptyState
                  icon={<VideoCameraOutlined />}
                  title={hasFilters ? 'No live sessions match your filters' : 'No live sessions yet'}
                  description={hasFilters ? 'Try changing your search or filters.' : 'Schedule your first live class and invite your students.'}
                  action={hasFilters ? <Button onClick={resetFilters}>Clear filters</Button> : <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>Schedule session</Button>}
                  minHeight={280}
                />
              ),
            }}
          />
        )}
      </div>

      <Modal
        title={editing ? 'Edit live session' : 'Schedule a live session'}
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={handleSave}
        okText={editing ? 'Save changes' : 'Schedule session'}
        confirmLoading={saving}
        width={680}
        destroyOnClose
      >
        <Form form={form} layout="vertical" requiredMark={false} className="modal-form">
          <div className="form-row-2">
            <Form.Item label="Session title" name="title" rules={[{ required: true, message: 'Session title is required.' }, { min: 3, max: 160 }]}>
              <Input placeholder="e.g. Live Workshop: Recursion & Trees" />
            </Form.Item>
            <Form.Item label="Course" name="course_id" rules={[{ required: true, message: 'Select a course.' }]}>
              <Select placeholder="Select course" options={courses.map((course) => ({ value: course.id, label: `${course.code} · ${course.title}` }))} />
            </Form.Item>
          </div>
          <Form.Item label="Description" name="description">
            <Input.TextArea rows={3} maxLength={3000} showCount placeholder="What will you cover? What should students prepare or bring?" />
          </Form.Item>
          <Form.Item
            label="Session time"
            name="dateRange"
            rules={[
              { required: true, message: 'Select the session start and end time.' },
              {
                validator: (_, value) => {
                  if (!value || value.length !== 2) return Promise.resolve()
                  if (!value[1].isAfter(value[0])) return Promise.reject(new Error('The end time must be after the start time.'))
                  return Promise.resolve()
                },
              },
            ]}
          >
            <RangePicker showTime={{ format: 'HH:mm' }} format="MMM D, YYYY HH:mm" style={{ width: '100%' }} size="large" />
          </Form.Item>
        </Form>
        <div className="modal-hint">
          <VideoCameraOutlined />
          <span>A unique meeting code (e.g. SC-7K2M9Q) is generated automatically. Students in this course can enter the waiting room before you start.</span>
        </div>
      </Modal>
    </div>
  )
}

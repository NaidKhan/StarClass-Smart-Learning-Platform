import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import {
  Badge,
  Button,
  DatePicker,
  Form,
  Input,
  InputNumber,
  Modal,
  Select,
  Switch,
  Table,
  Tooltip,
} from 'antd'
import {
  CheckCircleOutlined,
  ClockCircleOutlined,
  DeleteOutlined,
  EditOutlined,
  FileDoneOutlined,
  PlusOutlined,
  ReloadOutlined,
  RocketOutlined,
  SearchOutlined,
  StopOutlined,
  UnorderedListOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import { ExamStatusPill, PhasePill } from '../components/StatusTags'
import { EmptyState, ErrorState } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import { dayjs, formatDateTime, formatMinutes, truncate } from '../utils/format'

const { RangePicker } = DatePicker

export default function ManageExamsPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [form] = Form.useForm()

  const [exams, setExams] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [courses, setCourses] = useState([])
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [courseFilter, setCourseFilter] = useState(searchParams.get('course_id') || '')
  const [statusFilter, setStatusFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/exams', {
        params: { search, course_id: courseFilter || undefined, status: statusFilter || undefined, per_page: 50 },
      })
      .then((res) => {
        setExams(res.data.items || [])
        setTotal(res.data.total || 0)
      })
      .catch((err) => setError(err.message || 'Unable to load exams.'))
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
      dateRange: [dayjs().add(1, 'hour').startOf('hour'), dayjs().add(1, 'day').startOf('hour')],
      duration_minutes: 45,
      pass_score: 60,
      shuffle_questions: false,
      show_answers: true,
    })
    setModalOpen(true)
  }, [form, courseFilter, courses])

  useEffect(() => {
    if (searchParams.get('new') === '1') {
      const initialCourse = searchParams.get('course_id') || ''
      if (initialCourse) setCourseFilter(initialCourse)
      openCreate()
      setSearchParams({}, { replace: true })
    }
  }, [searchParams, setSearchParams, openCreate])

  const openEdit = (exam) => {
    if (exam.attempts_count > 0) {
      toast.warning('This exam already has student attempts and can no longer be edited. You can still close it.')
      return
    }
    setEditing(exam)
    form.setFieldsValue({
      course_id: exam.course_id,
      title: exam.title,
      description: exam.description || '',
      dateRange: [dayjs(exam.start_at), dayjs(exam.end_at)],
      duration_minutes: exam.duration_minutes,
      pass_score: exam.pass_score,
      shuffle_questions: exam.shuffle_questions,
      show_answers: exam.show_answers,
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
        duration_minutes: values.duration_minutes,
        pass_score: values.pass_score,
        shuffle_questions: Boolean(values.shuffle_questions),
        show_answers: Boolean(values.show_answers),
      }
      setSaving(true)
      if (editing) {
        await api.put(`/exams/${editing.id}`, payload)
        toast.success('Exam updated successfully.')
        setModalOpen(false)
        load()
      } else {
        const res = await api.post('/exams', payload)
        toast.success('Exam created as a draft. Now add questions from your question bank.')
        setModalOpen(false)
        navigate(`/app/manage/exams/${res.data.id}`)
      }
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save the exam.')
    } finally {
      setSaving(false)
    }
  }

  const handlePublish = (exam) => {
    const isReopen = exam.status === 'closed'
    getModal()?.confirm({
      title: isReopen ? `Reopen “${exam.title}”?` : `Publish “${exam.title}”?`,
      content: isReopen
        ? 'Students will be able to take this exam again during its scheduled window (if the window has not ended).'
        : 'Published exams become visible to enrolled students. You can still edit questions until the first student starts.',
      okText: isReopen ? 'Reopen exam' : 'Publish exam',
      onOk: async () => {
        try {
          await api.post(`/exams/${exam.id}/publish`)
          toast.success(isReopen ? 'Exam reopened.' : 'Exam published.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to publish the exam.')
        }
      },
    })
  }

  const handleClose = (exam) => {
    getModal()?.confirm({
      title: `Close “${exam.title}”?`,
      content: 'Students will no longer be able to start new attempts. Existing submissions can still be graded.',
      okText: 'Close exam',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.post(`/exams/${exam.id}/close`)
          toast.success('Exam closed.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to close the exam.')
        }
      },
    })
  }

  const handleDelete = (exam) => {
    getModal()?.confirm({
      title: `Delete “${exam.title}”?`,
      content: 'This permanently deletes the exam and all of its questions. Exams with student attempts cannot be deleted.',
      okText: 'Delete exam',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/exams/${exam.id}`)
          toast.success('Exam deleted.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to delete the exam.')
        }
      },
    })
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
      title: 'Exam',
      key: 'exam',
      render: (_, row) => (
        <div className="exam-table-cell">
          <div className="exam-table-icon"><FileDoneOutlined /></div>
          <div>
            <strong>{row.title}</strong>
            <span>{row.course?.code} · {formatMinutes(row.duration_minutes)} · {row.questions_count} Q · {row.total_points} pts · pass {row.pass_score}%</span>
          </div>
        </div>
      ),
    },
    {
      title: 'Schedule window',
      key: 'schedule',
      width: 196,
      render: (_, row) => (
        <div className="table-two-line">
          <strong>{formatDateTime(row.start_at)}</strong>
          <span>to {formatDateTime(row.end_at)}</span>
        </div>
      ),
    },
    {
      title: 'Attempts',
      key: 'attempts',
      width: 108,
      render: (_, row) => (
        <div className="table-two-line">
          <strong>{row.attempts_count}</strong>
          <span>{row.pending_grading_count ? `${row.pending_grading_count} to grade` : 'No pending'}</span>
        </div>
      ),
    },
    {
      title: 'Status',
      key: 'status',
      width: 144,
      render: (_, row) => (
        <div className="table-tags">
          <ExamStatusPill status={row.status} />
          <PhasePill phase={row.phase} />
        </div>
      ),
    },
    {
      title: 'Actions',
      key: 'actions',
      width: 204,
      render: (_, row) => (
        <div className="table-actions">
          <Tooltip title="Open exam builder (questions & settings)">
            <Button size="small" type="primary" ghost icon={<UnorderedListOutlined />} onClick={() => navigate(`/app/manage/exams/${row.id}`)} />
          </Tooltip>
          <Badge count={row.pending_grading_count} size="small" offset={[-2, 2]}>
            <Tooltip title={`Attempts & grading — ${row.attempts_count} attempt${row.attempts_count === 1 ? '' : 's'}`}>
              <Button size="small" icon={<CheckCircleOutlined />} onClick={() => navigate(`/app/manage/exams/${row.id}/attempts`)} />
            </Tooltip>
          </Badge>
          {row.status === 'draft' ? (
            <Tooltip title="Publish exam">
              <Button size="small" type="primary" icon={<RocketOutlined />} onClick={() => handlePublish(row)} />
            </Tooltip>
          ) : row.status === 'published' ? (
            <Tooltip title="Close exam">
              <Button size="small" icon={<StopOutlined />} onClick={() => handleClose(row)} />
            </Tooltip>
          ) : (
            <Tooltip title="Reopen exam">
              <Button size="small" icon={<RocketOutlined />} onClick={() => handlePublish(row)} />
            </Tooltip>
          )}
          <Tooltip title={row.attempts_count > 0 ? 'Attempts exist — editing is locked' : 'Edit exam settings'}>
            <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(row)} />
          </Tooltip>
          <Tooltip title={row.attempts_count > 0 ? 'Attempts exist — close instead of deleting' : 'Delete exam'}>
            <Button size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(row)} />
          </Tooltip>
        </div>
      ),
    },
  ]

  return (
    <div className="page-stack">
      <PageHeader
        title={user.role === 'admin' ? 'Exams Oversight' : 'Exams & Grading'}
        subtitle={user.role === 'admin' ? 'Monitor every exam across the platform, review attempts and track grading.' : 'Create exams, assemble questions, publish to students and grade short answers.'}
        extra={
          <Button type="primary" size="large" icon={<PlusOutlined />} onClick={openCreate}>
            New exam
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
          placeholder="Search exams by title or description…"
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
            { value: 'draft', label: 'Draft' },
            { value: 'published', label: 'Published' },
            { value: 'closed', label: 'Closed' },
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
            dataSource={exams}
            scroll={{ x: 880 }}
            pagination={{ pageSize: 7, showSizeChanger: false, hideOnSinglePage: true, showTotal: (count) => `${count} exam${count === 1 ? '' : 's'}` }}
            locale={{
              emptyText: (
                <EmptyState
                  icon={<FileDoneOutlined />}
                  title={hasFilters ? 'No exams match your filters' : 'No exams yet'}
                  description={hasFilters ? 'Try changing your search or filters.' : 'Create your first exam, then add questions from your question bank.'}
                  action={hasFilters ? <Button onClick={resetFilters}>Clear filters</Button> : <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>New exam</Button>}
                  minHeight={280}
                />
              ),
            }}
          />
        )}
      </div>

      <Modal
        title={editing ? 'Edit exam settings' : 'Create a new exam'}
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={handleSave}
        okText={editing ? 'Save changes' : 'Create draft & add questions'}
        confirmLoading={saving}
        width={720}
        destroyOnClose
      >
        <Form form={form} layout="vertical" requiredMark={false} className="modal-form">
          <div className="form-row-2">
            <Form.Item label="Exam title" name="title" rules={[{ required: true, message: 'Exam title is required.' }, { min: 3, max: 160 }]}>
              <Input placeholder="e.g. Midterm Exam: Data Structures" />
            </Form.Item>
            <Form.Item label="Course" name="course_id" rules={[{ required: true, message: 'Select a course.' }]}>
              <Select
                placeholder="Select course"
                options={courses.map((course) => ({ value: course.id, label: `${course.code} · ${course.title}` }))}
              />
            </Form.Item>
          </div>
          <Form.Item label="Description" name="description">
            <Input.TextArea rows={2} maxLength={5000} showCount placeholder="What does this exam cover? Any instructions for students?" />
          </Form.Item>
          <Form.Item
            label="Exam window (open and close time)"
            name="dateRange"
            rules={[
              { required: true, message: 'Select the exam window.' },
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
          <div className="form-row-3">
            <Form.Item label="Duration (minutes)" name="duration_minutes" rules={[{ required: true, message: 'Enter duration.' }]}>
              <InputNumber min={1} max={600} style={{ width: '100%' }} addonAfter="min" />
            </Form.Item>
            <Form.Item label="Pass score (%)" name="pass_score" rules={[{ required: true, message: 'Enter pass score.' }]}>
              <InputNumber min={0} max={100} style={{ width: '100%' }} addonAfter="%" />
            </Form.Item>
            <Form.Item label="Question order">
              <Form.Item name="shuffle_questions" valuePropName="checked" noStyle>
                <Switch checkedChildren="Shuffled" unCheckedChildren="Fixed order" />
              </Form.Item>
            </Form.Item>
          </div>
          <Form.Item label="After submission" style={{ marginBottom: 0 }}>
            <div className="switch-row">
              <Form.Item name="show_answers" valuePropName="checked" noStyle>
                <Switch checkedChildren="Show correct answers" unCheckedChildren="Hide correct answers" />
              </Form.Item>
              <span className="muted">Controls whether students can review correct answers and explanations after submitting.</span>
            </div>
          </Form.Item>
        </Form>
        <div className="modal-hint">
          <ClockCircleOutlined />
          <span>New exams start as <strong>draft</strong>. After creating, you will add questions from the question bank and publish when ready.</span>
        </div>
      </Modal>
    </div>
  )
}

import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Button, Form, Input, Modal, Select, Table, Tooltip } from 'antd'
import {
  AppstoreOutlined,
  DeleteOutlined,
  EditOutlined,
  PlusOutlined,
  ReloadOutlined,
  SearchOutlined,
  SettingOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import CourseCover, { CourseCoverMini } from '../components/CourseCover'
import { CourseStatusPill } from '../components/StatusTags'
import { EmptyState, ErrorState } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import { COVER_GRADIENTS, formatDate, formatDateTime } from '../utils/format'

const CATEGORIES = ['Computer Science', 'Data Science', 'Mathematics', 'Language', 'Business', 'Engineering', 'General']
const COLORS = ['indigo', 'violet', 'teal', 'amber', 'rose', 'blue', 'emerald', 'slate']
const STATUSES = [
  { value: 'draft', label: 'Draft' },
  { value: 'published', label: 'Published' },
  { value: 'archived', label: 'Archived' },
]

export default function ManageCoursesPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [form] = Form.useForm()
  const coverColor = Form.useWatch('cover_color', form)

  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [category, setCategory] = useState('')
  const [meta, setMeta] = useState({ teachers: [] })
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/courses', { params: { search, status, category, per_page: 50 } })
      .then((res) => setCourses(res.data.items || []))
      .catch((err) => setError(err.message || 'Unable to load courses.'))
      .finally(() => setLoading(false))
  }, [search, status, category])

  useEffect(() => {
    load()
  }, [load])

  useEffect(() => {
    if (user.role === 'admin') {
      api.get('/meta').then((res) => setMeta(res.data)).catch(() => {})
    }
  }, [user.role])

  const openCreate = useCallback(() => {
    setEditing(null)
    form.resetFields()
    form.setFieldsValue({
      status: 'published',
      category: 'Computer Science',
      cover_color: 'indigo',
      teacher_id: meta.teachers?.[0]?.id,
    })
    setModalOpen(true)
  }, [form, meta.teachers])

  useEffect(() => {
    if (searchParams.get('new') === '1') {
      openCreate()
      setSearchParams({}, { replace: true })
    }
  }, [searchParams, setSearchParams, openCreate])

  const openEdit = (course) => {
    setEditing(course)
    form.setFieldsValue({
      title: course.title,
      code: course.code,
      description: course.description,
      category: course.category,
      cover_color: course.cover_color,
      status: course.status,
      teacher_id: course.teacher?.id,
    })
    setModalOpen(true)
  }

  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      setSaving(true)
      const payload = { ...values }
      if (user.role !== 'admin') delete payload.teacher_id
      if (editing) {
        await api.put(`/courses/${editing.id}`, payload)
        toast.success('Course updated successfully.')
      } else {
        const res = await api.post('/courses', payload)
        toast.success(`Course ${res.data.code} created successfully.`)
      }
      setModalOpen(false)
      load()
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save the course.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = (course) => {
    const modal = getModal()
    modal?.confirm({
      title: `Delete “${course.title}”?`,
      content: 'This will permanently remove the course, its chapters, questions, exams, live sessions and enrollments. This cannot be undone.',
      okText: 'Delete course',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/courses/${course.id}`)
          toast.success('Course deleted.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to delete the course.')
        }
      },
    })
  }

  const handleSearch = (value) => setSearch(value.trim())
  const resetFilters = () => {
    setSearchInput('')
    setSearch('')
    setStatus('')
    setCategory('')
  }

  const columns = [
    {
      title: 'Course',
      key: 'course',
      render: (_, row) => (
        <div className="table-course-cell">
          <CourseCoverMini course={row} />
          <div>
            <strong>{row.title}</strong>
            <span>{row.code} · Updated {formatDate(row.updated_at)}</span>
          </div>
        </div>
      ),
    },
    { title: 'Category', dataIndex: 'category', key: 'category', width: 150, render: (value) => <span className="tag-soft">{value}</span> },
    ...(user.role === 'admin'
      ? [
          {
            title: 'Teacher',
            key: 'teacher',
            width: 170,
            render: (_, row) => (
              <div className="table-teacher-cell">
                <strong>{row.teacher?.full_name}</strong>
                <span>{row.teacher?.email}</span>
              </div>
            ),
          },
        ]
      : []),
    { title: 'Students', dataIndex: ['stats', 'students_count'], key: 'students', width: 92, render: (value) => <strong>{value}</strong> },
    { title: 'Exams', dataIndex: ['stats', 'exams_count'], key: 'exams', width: 80 },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 124, render: (value) => <CourseStatusPill status={value} /> },
    {
      title: 'Actions',
      key: 'actions',
      width: 190,
      render: (_, row) => (
        <div className="table-actions">
          <Tooltip title="Manage content">
            <Button size="small" type="primary" ghost icon={<SettingOutlined />} onClick={() => navigate(`/app/manage/courses/${row.id}`)}>
              Manage
            </Button>
          </Tooltip>
          <Tooltip title="Edit details">
            <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(row)} />
          </Tooltip>
          <Tooltip title="Delete course">
            <Button size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(row)} />
          </Tooltip>
        </div>
      ),
    },
  ]

  return (
    <div className="page-stack">
      <PageHeader
        title={user.role === 'admin' ? 'All Courses' : 'My Courses'}
        subtitle={user.role === 'admin' ? 'Create, edit and oversee every course on the platform.' : 'Create courses, organise chapters and publish announcements for your students.'}
        extra={
          <Button type="primary" size="large" icon={<PlusOutlined />} onClick={openCreate}>
            New course
          </Button>
        }
      />

      <div className="filter-bar">
        <Input.Search
          value={searchInput}
          onChange={(event) => {
            setSearchInput(event.target.value)
            if (!event.target.value) handleSearch('')
          }}
          onSearch={handleSearch}
          placeholder="Search by title, code or description…"
          allowClear
          enterButton={<><SearchOutlined /> Search</>}
          size="large"
          className="filter-search"
        />
        <Select
          value={category || undefined}
          onChange={(value) => setCategory(value || '')}
          placeholder="All categories"
          allowClear
          size="large"
          className="filter-select"
          suffixIcon={<AppstoreOutlined />}
          options={CATEGORIES.map((item) => ({ value: item, label: item }))}
        />
        <Select
          value={status || undefined}
          onChange={(value) => setStatus(value || '')}
          placeholder="All statuses"
          allowClear
          size="large"
          className="filter-select filter-select-sm"
          options={[
            { value: 'draft', label: 'Draft' },
            { value: 'published', label: 'Published' },
            { value: 'archived', label: 'Archived' },
          ]}
        />
        {(search || status || category) && (
          <Button size="large" icon={<ReloadOutlined />} onClick={resetFilters}>Reset</Button>
        )}
      </div>

      <div className="surface-card table-card">
        {error ? (
          <ErrorState message={error} onRetry={load} />
        ) : (
          <Table
            rowKey="id"
            loading={loading}
            columns={columns}
            dataSource={courses}
            pagination={{ pageSize: 8, showSizeChanger: false, hideOnSinglePage: true }}
            scroll={{ x: 980 }}
            locale={{
              emptyText: (
                <EmptyState
                  icon={<AppstoreOutlined />}
                  title={search || status || category ? 'No courses match your filters' : 'No courses yet'}
                  description={search || status || category ? 'Try changing your search or filters.' : 'Create your first course to start teaching on StarClass.'}
                  action={<Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>New course</Button>}
                  minHeight={260}
                />
              ),
            }}
          />
        )}
      </div>

      <Modal
        title={editing ? 'Edit course' : 'Create a new course'}
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={handleSave}
        okText={editing ? 'Save changes' : 'Create course'}
        confirmLoading={saving}
        width={700}
        destroyOnClose
      >
        <Form form={form} layout="vertical" requiredMark={false} className="modal-form">
          <div className="form-row-2">
            <Form.Item label="Course title" name="title" rules={[{ required: true, message: 'Title is required.' }, { min: 3, max: 140 }]}>
              <Input placeholder="e.g. Data Structures & Algorithms" />
            </Form.Item>
            <Form.Item
              label="Course code"
              name="code"
              rules={[
                { required: true, message: 'Course code is required.' },
                { pattern: /^[A-Za-z0-9][A-Za-z0-9-]{1,23}$/, message: '2–24 letters, numbers or hyphens.' },
              ]}
            >
              <Input placeholder="e.g. CS201" style={{ textTransform: 'uppercase' }} />
            </Form.Item>
          </div>
          <div className="form-row-3">
            <Form.Item label="Category" name="category" rules={[{ required: true }]}>
              <Select options={CATEGORIES.map((item) => ({ value: item, label: item }))} />
            </Form.Item>
            <Form.Item label="Status" name="status" rules={[{ required: true }]}>
              <Select options={STATUSES} />
            </Form.Item>
            {user.role === 'admin' ? (
              <Form.Item label="Teacher" name="teacher_id" rules={[{ required: true, message: 'Select a teacher.' }]}>
                <Select
                  placeholder="Select teacher"
                  options={(meta.teachers || []).map((teacher) => ({ value: teacher.id, label: teacher.full_name }))}
                />
              </Form.Item>
            ) : (
              <Form.Item label="Instructor">
                <Input value={user.full_name} disabled />
              </Form.Item>
            )}
          </div>
          <Form.Item label="Description" name="description" rules={[{ required: true, message: 'Description is required.' }, { min: 10, max: 4000, message: 'Use 10–4000 characters.' }]}>
            <Input.TextArea rows={4} maxLength={4000} showCount placeholder="What will students learn in this course?" />
          </Form.Item>
          <Form.Item name="cover_color" hidden><Input /></Form.Item>
          <div className="field-label">Cover theme</div>
          <div className="color-swatches">
            {COLORS.map((color) => (
              <button
                key={color}
                type="button"
                className={`color-swatch ${coverColor === color ? 'selected' : ''}`}
                style={{ background: COVER_GRADIENTS[color] }}
                onClick={() => form.setFieldValue('cover_color', color)}
                aria-label={color}
              >
                <span>{color}</span>
              </button>
            ))}
          </div>
        </Form>
      </Modal>
    </div>
  )
}

import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { Button, Form, Input, InputNumber, Modal, Progress, Table, Tooltip } from 'antd'
import {
  ArrowLeftOutlined,
  DeleteOutlined,
  EditOutlined,
  EyeOutlined,
  FileDoneOutlined,
  FilePptOutlined,
  LinkOutlined,
  MessageOutlined,
  PlusOutlined,
  ReadOutlined,
  TeamOutlined,
  UserDeleteOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import AvatarBadge from '../components/AvatarBadge'
import CourseCover from '../components/CourseCover'
import { CourseStatusPill, RolePill } from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import { formatDate, formatPercent, fromNow, truncate } from '../utils/format'

export default function ManageCoursePage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const activeTab = searchParams.get('tab') || 'chapters'

  const [chapForm] = Form.useForm()
  const [annForm] = Form.useForm()
  const [course, setCourse] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [chapterModal, setChapterModal] = useState({ open: false, editing: null })
  const [annModal, setAnnModal] = useState({ open: false, editing: null })
  const [students, setStudents] = useState([])
  const [studentsLoading, setStudentsLoading] = useState(false)
  const [discussions, setDiscussions] = useState([])
  const [discussionsLoading, setDiscussionsLoading] = useState(false)

  const loadCourse = useCallback(
    (silent = false) => {
      if (!silent) setLoading(true)
      setError('')
      api
        .get(`/courses/${id}`)
        .then((res) => setCourse(res.data))
        .catch((err) => setError(err.message || 'Unable to load course.'))
        .finally(() => {
          if (!silent) setLoading(false)
        })
    },
    [id],
  )

  useEffect(() => {
    loadCourse()
  }, [loadCourse])

  const loadStudents = useCallback(() => {
    setStudentsLoading(true)
    api
      .get(`/courses/${id}/students`)
      .then((res) => setStudents(res.data || []))
      .catch((err) => toast.error(err.message || 'Unable to load students.'))
      .finally(() => setStudentsLoading(false))
  }, [id])

  const loadDiscussions = useCallback(() => {
    setDiscussionsLoading(true)
    api
      .get(`/courses/${id}/discussions`)
      .then((res) => setDiscussions(res.data || []))
      .catch((err) => toast.error(err.message || 'Unable to load discussions.'))
      .finally(() => setDiscussionsLoading(false))
  }, [id])

  useEffect(() => {
    if (!course) return
    if (activeTab === 'students') loadStudents()
    if (activeTab === 'discussions') loadDiscussions()
  }, [activeTab, course, loadStudents, loadDiscussions])

  const setTab = (tab) => setSearchParams(tab === 'chapters' ? {} : { tab }, { replace: true })

  /* ---------------- Chapters ---------------- */
  const openChapterModal = (chapter = null) => {
    setChapterModal({ open: true, editing: chapter })
    setTimeout(() => {
      chapForm.setFieldsValue(
        chapter
          ? { title: chapter.title, content: chapter.content, resource_url: chapter.resource_url, order_index: chapter.order_index }
          : { title: '', content: '', resource_url: '', order_index: course?.chapters?.length || 0 },
      )
    }, 0)
  }

  const saveChapter = async () => {
    try {
      const values = await chapForm.validateFields()
      setSaving(true)
      const payload = {
        title: values.title.trim(),
        content: values.content?.trim() || '',
        resource_url: values.resource_url?.trim() || '',
        order_index: Number(values.order_index) || 0,
      }
      if (chapterModal.editing) {
        await api.put(`/chapters/${chapterModal.editing.id}`, payload)
        toast.success('Chapter updated.')
      } else {
        await api.post(`/courses/${id}/chapters`, payload)
        toast.success('Chapter added.')
      }
      setChapterModal({ open: false, editing: null })
      loadCourse(true)
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save chapter.')
    } finally {
      setSaving(false)
    }
  }

  const deleteChapter = (chapter) => {
    getModal()?.confirm({
      title: `Delete chapter “${chapter.title}”?`,
      content: 'Students will no longer see this chapter in the course.',
      okText: 'Delete chapter',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/chapters/${chapter.id}`)
          toast.success('Chapter deleted.')
          loadCourse(true)
        } catch (err) {
          toast.error(err.message || 'Unable to delete chapter.')
        }
      },
    })
  }

  /* ---------------- Announcements ---------------- */
  const openAnnModal = (announcement = null) => {
    setAnnModal({ open: true, editing: announcement })
    setTimeout(() => {
      annForm.setFieldsValue(
        announcement ? { title: announcement.title, content: announcement.content } : { title: '', content: '' },
      )
    }, 0)
  }

  const saveAnnouncement = async () => {
    try {
      const values = await annForm.validateFields()
      setSaving(true)
      if (annModal.editing) {
        await api.put(`/announcements/${annModal.editing.id}`, values)
        toast.success('Announcement updated.')
      } else {
        await api.post(`/courses/${id}/announcements`, values)
        toast.success('Announcement posted.')
      }
      setAnnModal({ open: false, editing: null })
      loadCourse(true)
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save announcement.')
    } finally {
      setSaving(false)
    }
  }

  const deleteAnnouncement = (announcement) => {
    getModal()?.confirm({
      title: `Delete announcement “${announcement.title}”?`,
      content: 'Students will no longer see this announcement.',
      okText: 'Delete',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/announcements/${announcement.id}`)
          toast.success('Announcement deleted.')
          loadCourse(true)
        } catch (err) {
          toast.error(err.message || 'Unable to delete announcement.')
        }
      },
    })
  }

  /* ---------------- Students & discussions ---------------- */
  const removeStudent = (student) => {
    getModal()?.confirm({
      title: `Remove ${student.full_name} from this course?`,
      content: 'The student will lose access to course exams, live sessions and discussions. Past attempts are kept.',
      okText: 'Remove student',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/courses/${id}/students/${student.id}`)
          toast.success(`${student.full_name} removed from the course.`)
          loadStudents()
          loadCourse(true)
        } catch (err) {
          toast.error(err.message || 'Unable to remove student.')
        }
      },
    })
  }

  const deleteDiscussion = (discussion) => {
    getModal()?.confirm({
      title: `Delete discussion “${discussion.title}”?`,
      content: 'All replies will also be removed.',
      okText: 'Delete',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/discussions/${discussion.id}`)
          toast.success('Discussion deleted.')
          loadDiscussions()
          loadCourse(true)
        } catch (err) {
          toast.error(err.message || 'Unable to delete discussion.')
        }
      },
    })
  }

  if (loading && !course) return <LoadingBlock label="Loading course workspace..." minHeight={420} />
  if (error && !course) return <ErrorState message={error} onRetry={() => loadCourse()} minHeight={420} />
  if (!course) return null

  const studentColumns = [
    {
      title: 'Student',
      key: 'student',
      render: (_, row) => (
        <div className="table-user-cell">
          <AvatarBadge user={row} size={36} />
          <div>
            <strong>{row.full_name}</strong>
            <span>{row.student_no || row.email}</span>
          </div>
        </div>
      ),
    },
    { title: 'Enrolled', dataIndex: 'enrolled_at', key: 'enrolled_at', width: 140, render: (value) => <span className="muted">{formatDate(value)}</span> },
    {
      title: 'Exam progress',
      key: 'progress',
      width: 200,
      render: (_, row) => (
        <div className="table-progress">
          <Progress
            percent={row.exams_total ? Math.round((row.exams_taken / row.exams_total) * 100) : 0}
            size="small"
            strokeColor="#5B4BFF"
            format={() => `${row.exams_taken}/${row.exams_total}`}
          />
        </div>
      ),
    },
    {
      title: 'Average',
      dataIndex: 'average_percentage',
      key: 'average_percentage',
      width: 100,
      render: (value) => (value === null || value === undefined ? <span className="muted">—</span> : <strong>{formatPercent(value)}</strong>),
    },
    {
      title: '',
      key: 'actions',
      width: 60,
      render: (_, row) => (
        <Tooltip title="Remove from course">
          <Button type="text" danger icon={<UserDeleteOutlined />} onClick={() => removeStudent(row)} />
        </Tooltip>
      ),
    },
  ]

  return (
    <div className="page-stack">
      <div className="detail-back-row">
        <Link to="/app/manage/courses" className="back-link"><ArrowLeftOutlined /> All Courses</Link>
        <span className="muted">/</span>
        <span className="muted">Manage {course.code}</span>
      </div>

      <section className="surface-card manage-course-head">
        <div className="manage-course-cover">
          <CourseCover course={course} height={124} compact />
        </div>
        <div className="manage-course-info">
          <div className="course-hero-tags">
            <span className="tag-soft">{course.category}</span>
            <CourseStatusPill status={course.status} />
          </div>
          <h1>{course.title}</h1>
          <p>
            <strong>{course.code}</strong> · {course.stats?.students_count || 0} students · {course.stats?.chapters_count || 0} chapters · {course.stats?.exams_count || 0} exams · Updated {fromNow(course.updated_at)}
          </p>
        </div>
        <div className="manage-course-actions">
          <Button icon={<EyeOutlined />} onClick={() => navigate(`/app/courses/${course.id}`)}>View course page</Button>
          <Button type="primary" icon={<FileDoneOutlined />} onClick={() => navigate('/app/manage/exams')}>Manage exams</Button>
        </div>
      </section>

      <div className="detail-tabs" role="tablist">
        {[
          { key: 'chapters', label: `Chapters (${course.chapters.length})`, icon: <ReadOutlined /> },
          { key: 'announcements', label: `Announcements (${course.announcements.length})`, icon: <MessageOutlined /> },
          { key: 'students', label: 'Enrolled Students', icon: <TeamOutlined /> },
          { key: 'discussions', label: 'Discussions', icon: <MessageOutlined /> },
        ].map((tab) => (
          <button
            key={tab.key}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.key}
            className={`detail-tab ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setTab(tab.key)}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'chapters' ? (
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Course chapters</h2>
              <p>Organise learning materials in the order students should study them.</p>
            </div>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => openChapterModal()}>Add chapter</Button>
          </div>
          {course.chapters.length === 0 ? (
            <EmptyState icon={<ReadOutlined />} title="No chapters yet" description="Add your first chapter with notes and an optional resource link." action={<Button type="primary" icon={<PlusOutlined />} onClick={() => openChapterModal()}>Add chapter</Button>} />
          ) : (
            <div className="manage-list">
              {course.chapters.map((chapter, index) => (
                <div className="manage-item" key={chapter.id}>
                  <div className="manage-item-index">{String(index + 1).padStart(2, '0')}</div>
                  <div className="manage-item-body">
                    <div className="manage-item-head">
                      <h3>{chapter.title}</h3>
                      <span className="pill pill-slate">Order {chapter.order_index}</span>
                    </div>
                    <p>{truncate(chapter.content || 'No notes yet.', 190)}</p>
                    <div className="chapter-material-row">
                      {chapter.material_url ? (
                        <a href={chapter.material_url} download className="chapter-material chapter-material-sm">
                          <FilePptOutlined /> {chapter.material_title || 'Lecture slides (PPTX)'}
                        </a>
                      ) : null}
                      {chapter.resource_url ? (
                        <a href={chapter.resource_url} target="_blank" rel="noreferrer" className="chapter-resource chapter-resource-sm">
                          <LinkOutlined /> {truncate(chapter.resource_url, 56)}
                        </a>
                      ) : null}
                    </div>
                  </div>
                  <div className="manage-item-actions">
                    <Tooltip title="Edit chapter">
                      <Button icon={<EditOutlined />} onClick={() => openChapterModal(chapter)}>Edit</Button>
                    </Tooltip>
                    <Tooltip title="Delete chapter">
                      <Button danger icon={<DeleteOutlined />} onClick={() => deleteChapter(chapter)} />
                    </Tooltip>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      ) : null}

      {activeTab === 'announcements' ? (
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Announcements</h2>
              <p>Share important updates with everyone enrolled in this course.</p>
            </div>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => openAnnModal()}>New announcement</Button>
          </div>
          {course.announcements.length === 0 ? (
            <EmptyState icon={<MessageOutlined />} title="No announcements yet" description="Post an update to welcome students or share exam reminders." action={<Button type="primary" icon={<PlusOutlined />} onClick={() => openAnnModal()}>New announcement</Button>} />
          ) : (
            <div className="manage-list">
              {course.announcements.map((announcement) => (
                <div className="manage-item" key={announcement.id}>
                  <AvatarBadge user={announcement.author} size={42} />
                  <div className="manage-item-body">
                    <div className="manage-item-head">
                      <h3>{announcement.title}</h3>
                      <span className="muted">{formatDate(announcement.created_at)}</span>
                    </div>
                    <p>{truncate(announcement.content, 240)}</p>
                  </div>
                  <div className="manage-item-actions">
                    <Button icon={<EditOutlined />} onClick={() => openAnnModal(announcement)}>Edit</Button>
                    <Button danger icon={<DeleteOutlined />} onClick={() => deleteAnnouncement(announcement)} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      ) : null}

      {activeTab === 'students' ? (
        <section className="surface-card table-card">
          <div className="section-row section-row-pad">
            <div>
              <h2>Enrolled students</h2>
              <p>Monitor progress and manage enrollment for this course.</p>
            </div>
            <span className="pill pill-indigo">{students.length} student{students.length === 1 ? '' : 's'}</span>
          </div>
          <Table
            rowKey="id"
            loading={studentsLoading}
            columns={studentColumns}
            dataSource={students}
            pagination={{ pageSize: 8, showSizeChanger: false, hideOnSinglePage: true }}
            scroll={{ x: 700 }}
            locale={{ emptyText: <EmptyState icon={<TeamOutlined />} title="No students enrolled yet" description="Share your published course with students to get started." minHeight={220} /> }}
          />
        </section>
      ) : null}

      {activeTab === 'discussions' ? (
        <section className="surface-card dash-section">
          <div className="section-row">
            <div>
              <h2>Discussion moderation</h2>
              <p>Review and remove discussions that break classroom guidelines.</p>
            </div>
            <Button icon={<EyeOutlined />} onClick={() => navigate(`/app/courses/${course.id}?tab=discussions`)}>Open discussion board</Button>
          </div>
          {discussionsLoading ? (
            <LoadingBlock label="Loading discussions..." minHeight={200} />
          ) : discussions.length === 0 ? (
            <EmptyState icon={<MessageOutlined />} title="No discussions yet" description="Students have not started any discussions in this course." />
          ) : (
            <div className="manage-list">
              {discussions.map((discussion) => (
                <div className="manage-item" key={discussion.id}>
                  <AvatarBadge user={discussion.author} size={42} />
                  <div className="manage-item-body">
                    <div className="manage-item-head">
                      <h3>{discussion.title}</h3>
                      <span className="pill pill-slate">{discussion.replies?.length || 0} replies</span>
                    </div>
                    <p>{truncate(discussion.content, 220)}</p>
                    <small className="muted">
                      {discussion.author?.full_name} <RolePill role={discussion.author?.role || 'student'} /> · {fromNow(discussion.created_at)}
                    </small>
                  </div>
                  <div className="manage-item-actions">
                    <Button danger icon={<DeleteOutlined />} onClick={() => deleteDiscussion(discussion)}>Delete</Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      ) : null}

      <Modal
        title={chapterModal.editing ? 'Edit chapter' : 'Add chapter'}
        open={chapterModal.open}
        onCancel={() => setChapterModal({ open: false, editing: null })}
        onOk={saveChapter}
        okText={chapterModal.editing ? 'Save chapter' : 'Add chapter'}
        confirmLoading={saving}
        width={640}
        forceRender
      >
        <Form form={chapForm} layout="vertical" requiredMark={false} className="modal-form">
          <Form.Item label="Chapter title" name="title" rules={[{ required: true, message: 'Chapter title is required.' }, { min: 2, max: 160 }]}>
            <Input placeholder="e.g. Week 7 · Dynamic Programming" />
          </Form.Item>
          <Form.Item label="Learning notes" name="content">
            <Input.TextArea rows={6} maxLength={12000} showCount placeholder="Key concepts, explanations, examples and study tips…" />
          </Form.Item>
          <div className="form-row-2">
            <Form.Item label="Resource URL (optional)" name="resource_url" rules={[{ type: 'url', message: 'Enter a valid URL starting with http:// or https://' }]}>
              <Input prefix={<LinkOutlined />} placeholder="https://…" />
            </Form.Item>
            <Form.Item label="Order" name="order_index">
              <InputNumber min={0} max={999} style={{ width: '100%' }} />
            </Form.Item>
          </div>
        </Form>
      </Modal>

      <Modal
        title={annModal.editing ? 'Edit announcement' : 'New announcement'}
        open={annModal.open}
        onCancel={() => setAnnModal({ open: false, editing: null })}
        onOk={saveAnnouncement}
        okText={annModal.editing ? 'Save changes' : 'Post announcement'}
        confirmLoading={saving}
        width={620}
        forceRender
      >
        <Form form={annForm} layout="vertical" requiredMark={false} className="modal-form">
          <Form.Item label="Title" name="title" rules={[{ required: true, message: 'Title is required.' }, { min: 3, max: 180 }]}>
            <Input placeholder="e.g. Midterm exam room change" maxLength={180} showCount />
          </Form.Item>
          <Form.Item label="Message" name="content" rules={[{ required: true, message: 'Message is required.' }]}>
            <Input.TextArea rows={5} maxLength={5000} showCount placeholder="Write a clear update for your students…" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

import { useCallback, useEffect, useState } from 'react'
import { Button, Drawer, Form, Input, Select, Table, Tooltip } from 'antd'
import {
  CheckOutlined,
  DeleteOutlined,
  EditOutlined,
  MinusCircleOutlined,
  PlusCircleOutlined,
  PlusOutlined,
  ReloadOutlined,
  SearchOutlined,
  SolutionOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import { DifficultyPill, QuestionTypePill } from '../components/StatusTags'
import { EmptyState, ErrorState } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import {
  DIFFICULTY_LABELS,
  QUESTION_TYPE_LABELS,
  formatDateTime,
  truncate,
} from '../utils/format'

const TYPES = Object.entries(QUESTION_TYPE_LABELS).map(([value, label]) => ({ value, label }))
const DIFFICULTIES = Object.entries(DIFFICULTY_LABELS).map(([value, label]) => ({ value, label }))
const DEFAULT_OPTIONS = () => [
  { text: '', is_correct: false },
  { text: '', is_correct: false },
  { text: '', is_correct: false },
  { text: '', is_correct: false },
]

export default function QuestionBankPage() {
  const { user } = useAuth()
  const [form] = Form.useForm()
  const qType = Form.useWatch('type', form) || 'single_choice'
  const correctAnswerWatch = Form.useWatch('correct_answer', form)

  const [questions, setQuestions] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [courses, setCourses] = useState([])
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [courseFilter, setCourseFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [difficultyFilter, setDifficultyFilter] = useState('')

  const [drawerOpen, setDrawerOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [options, setOptions] = useState(DEFAULT_OPTIONS)
  const [saving, setSaving] = useState(false)

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/questions', {
        params: {
          search,
          course_id: courseFilter || undefined,
          type: typeFilter || undefined,
          difficulty: difficultyFilter || undefined,
          page,
          per_page: 8,
        },
      })
      .then((res) => {
        setQuestions(res.data.items || [])
        setTotal(res.data.total || 0)
      })
      .catch((err) => setError(err.message || 'Unable to load the question bank.'))
      .finally(() => setLoading(false))
  }, [search, courseFilter, typeFilter, difficultyFilter, page])

  useEffect(() => {
    load()
  }, [load])

  useEffect(() => {
    api
      .get('/courses', { params: { per_page: 100 } })
      .then((res) => setCourses(res.data.items || []))
      .catch(() => {})
  }, [])

  const resetDrawer = () => {
    form.resetFields()
    setOptions(DEFAULT_OPTIONS())
    setEditing(null)
  }

  const openCreate = () => {
    resetDrawer()
    form.setFieldsValue({
      type: 'single_choice',
      difficulty: 'medium',
      course_id: courseFilter ? Number(courseFilter) : (courses.find((course) => course.status === 'published')?.id || courses[0]?.id),
      stem: '',
      correct_answer: 'true',
      explanation: '',
    })
    setDrawerOpen(true)
  }

  const openEdit = (question) => {
    setEditing(question)
    form.setFieldsValue({
      course_id: question.course_id,
      type: question.type,
      difficulty: question.difficulty,
      stem: question.stem,
      correct_answer:
        question.type === 'single_choice' || question.type === 'multiple_choice'
          ? ''
          : question.correct_answer || (question.type === 'true_false' ? 'true' : ''),
      explanation: question.explanation || '',
    })
    setOptions(
      question.options?.length
        ? question.options.map((option) => ({ text: option.text, is_correct: Boolean(option.is_correct) }))
        : DEFAULT_OPTIONS(),
    )
    setError('')
    setDrawerOpen(true)
  }

  const handleTypeChange = (value) => {
    if (value === 'true_false') form.setFieldValue('correct_answer', 'true')
    else if (value === 'short_answer') form.setFieldValue('correct_answer', '')
    setOptions(DEFAULT_OPTIONS())
  }

  const updateOptionText = (index, text) => {
    setOptions((prev) => prev.map((item, i) => (i === index ? { ...item, text } : item)))
  }

  const toggleCorrect = (index) => {
    setOptions((prev) => {
      if (qType === 'single_choice') {
        return prev.map((item, i) => ({ ...item, is_correct: i === index }))
      }
      return prev.map((item, i) => (i === index ? { ...item, is_correct: !item.is_correct } : item))
    })
  }

  const addOption = () => {
    if (options.length >= 6) {
      toast.info('A question can have at most 6 options.')
      return
    }
    setOptions((prev) => [...prev, { text: '', is_correct: false }])
  }

  const removeOption = (index) => {
    if (options.length <= 2) {
      toast.info('Choice questions need at least 2 options.')
      return
    }
    setOptions((prev) => prev.filter((_, i) => i !== index))
  }

  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      const payload = {
        course_id: values.course_id,
        type: values.type,
        difficulty: values.difficulty,
        stem: values.stem.trim(),
        explanation: values.explanation?.trim() || '',
      }
      if (values.type === 'single_choice' || values.type === 'multiple_choice') {
        const cleaned = options.map((item, index) => ({
          key: String.fromCharCode(65 + index),
          text: item.text.trim(),
          is_correct: item.is_correct,
        }))
        if (cleaned.some((item) => !item.text)) {
          toast.warning('Please fill in the text for every option.')
          return
        }
        const correctCount = cleaned.filter((item) => item.is_correct).length
        if (values.type === 'single_choice' && correctCount !== 1) {
          toast.warning('Select exactly one correct option for a single choice question.')
          return
        }
        if (values.type === 'multiple_choice' && correctCount < 1) {
          toast.warning('Select at least one correct option for a multiple choice question.')
          return
        }
        payload.options = cleaned
        payload.correct_answer = ''
      } else if (values.type === 'true_false') {
        payload.correct_answer = values.correct_answer || 'true'
        payload.options = []
      } else {
        payload.correct_answer = values.correct_answer?.trim() || ''
        payload.options = []
      }

      setSaving(true)
      if (editing) {
        const res = await api.put(`/questions/${editing.id}`, payload)
        toast.success('Question updated successfully.')
        setQuestions((prev) => prev.map((item) => (item.id === editing.id ? res.data : item)))
      } else {
        await api.post('/questions', payload)
        toast.success('Question added to your bank.')
      }
      setDrawerOpen(false)
      resetDrawer()
      load()
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save the question.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = (question) => {
    getModal()?.confirm({
      title: 'Delete this question?',
      content: 'This removes the question from your bank. Questions used in an exam cannot be deleted.',
      okText: 'Delete question',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/questions/${question.id}`)
          toast.success('Question deleted.')
          if (questions.length === 1 && page > 1) setPage(page - 1)
          else load()
        } catch (err) {
          toast.error(err.message || 'Unable to delete the question.')
        }
      },
    })
  }

  const resetFilters = () => {
    setSearchInput('')
    setSearch('')
    setCourseFilter('')
    setTypeFilter('')
    setDifficultyFilter('')
    setPage(1)
  }

  const hasFilters = Boolean(search || courseFilter || typeFilter || difficultyFilter)

  const columns = [
    {
      title: 'Question',
      key: 'stem',
      render: (_, row) => (
        <div className="question-cell">
          <span className={`question-type-icon qtype-${row.type}`}><SolutionOutlined /></span>
          <div>
            <strong>{truncate(row.stem, 112)}</strong>
            <span>
              {row.course?.code} · {row.course?.title}
              {row.usage_count ? ` · used in ${row.usage_count} exam${row.usage_count === 1 ? '' : 's'}` : ' · not used yet'}
            </span>
          </div>
        </div>
      ),
    },
    { title: 'Type', dataIndex: 'type', key: 'type', width: 138, render: (value) => <QuestionTypePill type={value} /> },
    { title: 'Difficulty', dataIndex: 'difficulty', key: 'difficulty', width: 104, render: (value) => <DifficultyPill difficulty={value} /> },
    {
      title: 'Answer key',
      key: 'answer',
      width: 130,
      render: (_, row) =>
        row.type === 'short_answer' ? (
          <span className="muted">Manual grading</span>
        ) : (
          <span className="answer-key-chip">{row.correct_answer || '—'}</span>
        ),
    },
    {
      title: 'Updated',
      dataIndex: 'updated_at',
      key: 'updated_at',
      width: 148,
      render: (value) => <span className="muted">{new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</span>,
    },
    {
      title: 'Actions',
      key: 'actions',
      width: 108,
      fixed: 'right',
      render: (_, row) => (
        <div className="table-actions">
          <Tooltip title="Edit question">
            <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(row)} />
          </Tooltip>
          <Tooltip title="Delete question">
            <Button size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(row)} />
          </Tooltip>
        </div>
      ),
    },
  ]

  const optionLetters = options.map((_, index) => String.fromCharCode(65 + index))
  const isChoice = qType === 'single_choice' || qType === 'multiple_choice'

  return (
    <div className="page-stack">
      <PageHeader
        title="Question Bank"
        subtitle="Create and organise reusable questions for your exams. Filter by course, type and difficulty."
        extra={
          <Button type="primary" size="large" icon={<PlusOutlined />} onClick={openCreate}>
            New question
          </Button>
        }
      />

      <div className="filter-bar">
        <Input.Search
          value={searchInput}
          onChange={(event) => {
            setSearchInput(event.target.value)
            if (!event.target.value) {
              setSearch('')
              setPage(1)
            }
          }}
          onSearch={(value) => {
            setSearch(value.trim())
            setPage(1)
          }}
          placeholder="Search question text or explanation…"
          allowClear
          enterButton={<><SearchOutlined /> Search</>}
          size="large"
          className="filter-search"
        />
        <Select
          value={courseFilter || undefined}
          onChange={(value) => {
            setCourseFilter(value || '')
            setPage(1)
          }}
          placeholder="All courses"
          allowClear
          size="large"
          className="filter-select"
          options={courses.map((course) => ({ value: String(course.id), label: `${course.code} · ${truncate(course.title, 26)}` }))}
        />
        <Select
          value={typeFilter || undefined}
          onChange={(value) => {
            setTypeFilter(value || '')
            setPage(1)
          }}
          placeholder="All types"
          allowClear
          size="large"
          className="filter-select filter-select-sm"
          options={TYPES}
        />
        <Select
          value={difficultyFilter || undefined}
          onChange={(value) => {
            setDifficultyFilter(value || '')
            setPage(1)
          }}
          placeholder="All levels"
          allowClear
          size="large"
          className="filter-select filter-select-xs"
          options={DIFFICULTIES}
        />
        {hasFilters ? (
          <Button size="large" icon={<ReloadOutlined />} onClick={resetFilters}>Reset</Button>
        ) : null}
      </div>

      <div className="surface-card table-card">
        {error ? (
          <ErrorState message={error} onRetry={load} />
        ) : (
          <Table
            rowKey="id"
            loading={loading}
            columns={columns}
            dataSource={questions}
            scroll={{ x: 960 }}
            pagination={{
              current: page,
              pageSize: 8,
              total,
              showSizeChanger: false,
              onChange: setPage,
              showTotal: (count) => `${count} question${count === 1 ? '' : 's'} in your bank`,
            }}
            locale={{
              emptyText: (
                <EmptyState
                  icon={<SolutionOutlined />}
                  title={hasFilters ? 'No questions match your filters' : 'Your question bank is empty'}
                  description={hasFilters ? 'Try a different keyword or clear the filters.' : 'Create your first question and start assembling exams in minutes.'}
                  action={hasFilters ? <Button onClick={resetFilters}>Clear filters</Button> : <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>New question</Button>}
                  minHeight={280}
                />
              ),
            }}
          />
        )}
      </div>

      <Drawer
        title={editing ? 'Edit question' : 'Create a new question'}
        open={drawerOpen}
        onClose={() => {
          setDrawerOpen(false)
          resetDrawer()
        }}
        width={680}
        destroyOnClose={false}
        footer={
          <div className="drawer-footer">
            <Button onClick={() => { setDrawerOpen(false); resetDrawer() }}>Cancel</Button>
            <Button type="primary" loading={saving} onClick={handleSave} icon={<CheckOutlined />}>
              {editing ? 'Save changes' : 'Add question'}
            </Button>
          </div>
        }
      >
        <Form form={form} layout="vertical" requiredMark={false} className="modal-form">
          <div className="form-row-3">
            <Form.Item label="Course" name="course_id" rules={[{ required: true, message: 'Select a course.' }]}>
              <Select
                placeholder="Select course"
                options={courses.map((course) => ({ value: course.id, label: `${course.code} · ${course.title}` }))}
              />
            </Form.Item>
            <Form.Item label="Question type" name="type" rules={[{ required: true }]}>
              <Select options={TYPES} onChange={handleTypeChange} disabled={Boolean(editing && editing.usage_count > 0)} />
            </Form.Item>
            <Form.Item label="Difficulty" name="difficulty" rules={[{ required: true }]}>
              <Select options={DIFFICULTIES} />
            </Form.Item>
          </div>

          <Form.Item
            label="Question stem"
            name="stem"
            rules={[{ required: true, message: 'Enter the question text.' }, { min: 3, max: 5000, message: 'Use 3–5000 characters.' }]}
          >
            <Input.TextArea rows={3} maxLength={5000} showCount placeholder="Write the question clearly, e.g. What is the worst-case time complexity of binary search?" />
          </Form.Item>

          {isChoice ? (
            <div className="option-editor">
              <div className="field-label-row">
                <span className="field-label">Answer options</span>
                <small>{qType === 'single_choice' ? 'Click the circle to mark the one correct option.' : 'Tick every correct option. All-or-nothing grading.'}</small>
              </div>
              <div className="option-editor-list">
                {options.map((option, index) => (
                  <div className={`option-editor-row ${option.is_correct ? 'is-correct' : ''}`} key={index}>
                    <button
                      type="button"
                      className={`correct-toggle ${option.is_correct ? 'selected' : ''} ${qType === 'multiple_choice' ? 'square' : ''}`}
                      onClick={() => toggleCorrect(index)}
                      aria-label={`Mark option ${optionLetters[index]} as correct`}
                      aria-pressed={option.is_correct}
                    >
                      {option.is_correct ? <CheckOutlined /> : optionLetters[index]}
                    </button>
                    <Input
                      value={option.text}
                      onChange={(event) => updateOptionText(index, event.target.value)}
                      placeholder={`Option ${optionLetters[index]}`}
                      maxLength={500}
                    />
                    <Tooltip title="Remove option">
                      <Button type="text" danger icon={<MinusCircleOutlined />} onClick={() => removeOption(index)} disabled={options.length <= 2} />
                    </Tooltip>
                  </div>
                ))}
              </div>
              <Button type="dashed" icon={<PlusCircleOutlined />} onClick={addOption} disabled={options.length >= 6} block>
                Add option ({options.length}/6)
              </Button>
            </div>
          ) : null}

          {qType === 'true_false' ? (
            <div className="option-editor">
              <span className="field-label">Correct answer</span>
              <Form.Item name="correct_answer" hidden><Input /></Form.Item>
              <div className="answer-options answer-options-inline" style={{ marginTop: 8 }}>
                {[{ key: 'true', label: 'True' }, { key: 'false', label: 'False' }].map((item) => (
                  <button
                    key={item.key}
                    type="button"
                    className={`answer-option answer-option-bool ${correctAnswerWatch === item.key ? 'selected' : ''}`}
                    onClick={() => form.setFieldValue('correct_answer', item.key)}
                  >
                    <span className="option-indicator">{correctAnswerWatch === item.key ? <CheckOutlined /> : null}</span>
                    <span className="option-text">{item.label}</span>
                  </button>
                ))}
              </div>
            </div>
          ) : null}

          {qType === 'short_answer' ? (
            <Form.Item
              label="Reference answer (optional)"
              name="correct_answer"
              extra="Shown to teachers when grading. Students never see it before results are released."
            >
              <Input.TextArea rows={4} maxLength={5000} showCount placeholder="A model answer or key points to look for…" />
            </Form.Item>
          ) : null}

          <Form.Item label="Explanation (optional)" name="explanation">
            <Input.TextArea rows={2} maxLength={3000} showCount placeholder="Explain why the correct answer is right — shown in result reviews." />
          </Form.Item>
        </Form>
      </Drawer>
    </div>
  )
}

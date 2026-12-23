import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Alert, Button, Input, InputNumber, Pagination, Select, Spin, Tooltip } from 'antd'
import {
  ArrowDownOutlined,
  ArrowLeftOutlined,
  ArrowUpOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  DeleteOutlined,
  EditOutlined,
  EyeInvisibleOutlined,
  EyeOutlined,
  FileDoneOutlined,
  PlusOutlined,
  ReloadOutlined,
  RocketOutlined,
  SaveOutlined,
  SearchOutlined,
  StopOutlined,
  UnorderedListOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import {
  DifficultyPill,
  ExamStatusPill,
  PhasePill,
  QuestionTypePill,
} from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import {
  QUESTION_TYPE_LABELS,
  formatDateTime,
  formatMinutes,
  formatScore,
  truncate,
} from '../utils/format'

function ExamQuestionCard({ item, index, total, locked, saving, onUpdatePoints, onRemove, onMove }) {
  const [points, setPoints] = useState(item.points)
  useEffect(() => {
    setPoints(item.points)
  }, [item.points])

  const question = item.question
  const changed = Number(points) !== item.points
  const correctOptionKeys = (question.options || []).filter((option) => option.is_correct).map((option) => option.key)

  return (
    <article className="builder-q-card">
      <div className="builder-q-head">
        <span className="builder-q-num">{index + 1}</span>
        <div className="builder-q-tags">
          <QuestionTypePill type={question.type} />
          <DifficultyPill difficulty={question.difficulty} />
          <span className="pill pill-slate">{item.points} pts</span>
        </div>
        <div className="builder-q-controls">
          <Tooltip title="Move up">
            <Button size="small" icon={<ArrowUpOutlined />} disabled={locked || index === 0} onClick={() => onMove(index, -1)} />
          </Tooltip>
          <Tooltip title="Move down">
            <Button size="small" icon={<ArrowDownOutlined />} disabled={locked || index === total - 1} onClick={() => onMove(index, 1)} />
          </Tooltip>
          <Tooltip title="Remove from exam">
            <Button size="small" danger icon={<DeleteOutlined />} disabled={locked} onClick={() => onRemove(item)} />
          </Tooltip>
        </div>
      </div>
      <p className="builder-q-stem">{question.stem}</p>

      {(question.type === 'single_choice' || question.type === 'multiple_choice') && (
        <div className="builder-q-options">
          {question.options.map((option) => (
            <div key={option.key} className={`builder-option ${option.is_correct ? 'correct' : ''}`}>
              <span className="builder-option-key">{option.key}</span>
              <span>{option.text}</span>
              {option.is_correct ? <CheckCircleOutlined className="builder-option-check" /> : null}
            </div>
          ))}
        </div>
      )}
      {question.type === 'true_false' && (
        <div className="builder-q-answer">
          Correct answer: <strong>{question.correct_answer === 'true' ? 'True' : 'False'}</strong>
        </div>
      )}
      {question.type === 'short_answer' && (
        <div className="builder-q-answer">
          Reference answer: <strong>{truncate(question.correct_answer || 'Not provided', 180)}</strong>
        </div>
      )}
      {question.explanation ? <p className="builder-q-explain">Explanation: {truncate(question.explanation, 190)}</p> : null}

      <div className="builder-q-footer">
        <span className="muted">
          {QUESTION_TYPE_LABELS[question.type]} · Auto-graded {question.type === 'short_answer' ? 'manually' : 'automatically'}
        </span>
        <div className="builder-points-editor">
          <span>Points</span>
          <InputNumber
            size="small"
            min={1}
            max={100}
            value={points}
            disabled={locked}
            onChange={(value) => setPoints(value || 1)}
            style={{ width: 70 }}
          />
          {changed ? (
            <Button size="small" type="primary" icon={<SaveOutlined />} loading={saving} onClick={() => onUpdatePoints(item, points)}>
              Save
            </Button>
          ) : null}
        </div>
      </div>
    </article>
  )
}

export default function ExamBuilderPage() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [exam, setExam] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [savingPointsId, setSavingPointsId] = useState(null)

  const [bankItems, setBankItems] = useState([])
  const [bankTotal, setBankTotal] = useState(0)
  const [bankPages, setBankPages] = useState(0)
  const [bankPage, setBankPage] = useState(1)
  const [bankLoading, setBankLoading] = useState(false)
  const [bankSearchInput, setBankSearchInput] = useState('')
  const [bankSearch, setBankSearch] = useState('')
  const [bankType, setBankType] = useState('')
  const [addPoints, setAddPoints] = useState({})
  const [addingId, setAddingId] = useState(null)

  const loadExam = useCallback(
    (silent = false) => {
      if (!silent) setLoading(true)
      setError('')
      return api
        .get(`/exams/${id}`)
        .then((res) => {
          setExam(res.data)
          return res.data
        })
        .catch((err) => {
          setError(err.message || 'Unable to load this exam.')
          return null
        })
        .finally(() => {
          if (!silent) setLoading(false)
        })
    },
    [id],
  )

  useEffect(() => {
    loadExam()
  }, [loadExam])

  const loadBank = useCallback(() => {
    if (!exam?.course_id) return
    setBankLoading(true)
    api
      .get('/questions', {
        params: {
          course_id: exam.course_id,
          search: bankSearch,
          type: bankType || undefined,
          page: bankPage,
          per_page: 5,
        },
      })
      .then((res) => {
        const items = res.data.items || []
        setBankItems(items)
        setBankTotal(res.data.total || 0)
        setBankPages(res.data.pages || 0)
        setAddPoints((prev) => {
          const next = { ...prev }
          items.forEach((q) => {
            if (next[q.id] === undefined) next[q.id] = 5
          })
          return next
        })
      })
      .catch((err) => toast.error(err.message || 'Unable to load the question bank.'))
      .finally(() => setBankLoading(false))
  }, [exam?.course_id, bankSearch, bankType, bankPage])

  useEffect(() => {
    if (exam?.course_id) loadBank()
  }, [exam?.course_id, bankSearch, bankType, bankPage, loadBank])

  const refreshAll = async () => {
    const updated = await loadExam(true)
    if (updated?.course_id) loadBank()
  }

  const handlePublish = () => {
    const isReopen = exam.status === 'closed'
    getModal()?.confirm({
      title: isReopen ? 'Reopen this exam?' : 'Publish this exam?',
      content: isReopen
        ? 'Students will be able to take the exam again if the exam window is still open.'
        : 'Students enrolled in this course will be able to see and start the exam during the scheduled window.',
      okText: isReopen ? 'Reopen exam' : 'Publish exam',
      onOk: async () => {
        setBusy(true)
        try {
          await api.post(`/exams/${id}/publish`)
          toast.success(isReopen ? 'Exam reopened.' : 'Exam published successfully.')
          await loadExam(true)
        } catch (err) {
          toast.error(err.message || 'Unable to publish the exam.')
        } finally {
          setBusy(false)
        }
      },
    })
  }

  const handleToggleRelease = () => {
    const releasing = !exam.results_released
    getModal()?.confirm({
      title: releasing ? 'Release results to students?' : 'Withhold results from students?',
      content: releasing
        ? 'Students will immediately be able to open their scores, answer review (when allowed) and your feedback.'
        : 'Students will only see a locked submission status. Scores, answers and feedback will be hidden until you release results again.',
      okText: releasing ? 'Release results' : 'Withhold results',
      okButtonProps: releasing ? {} : { danger: true },
      onOk: async () => {
        setBusy(true)
        try {
          const res = await api.post(`/exams/${id}/release-results`, { released: releasing })
          setExam(res.data)
          toast.success(releasing ? 'Results released to students.' : 'Results withheld from students.')
        } catch (err) {
          toast.error(err.message || 'Unable to update result release.')
        } finally {
          setBusy(false)
        }
      },
    })
  }

  const handleClose = () => {
    getModal()?.confirm({
      title: 'Close this exam?',
      content: 'No new attempts can be started after closing. Existing submissions remain available for grading.',
      okText: 'Close exam',
      okButtonProps: { danger: true },
      onOk: async () => {
        setBusy(true)
        try {
          await api.post(`/exams/${id}/close`)
          toast.success('Exam closed.')
          await loadExam(true)
        } catch (err) {
          toast.error(err.message || 'Unable to close the exam.')
        } finally {
          setBusy(false)
        }
      },
    })
  }

  const handleAddQuestion = async (question) => {
    const points = Number(addPoints[question.id] || 5)
    if (points < 1 || points > 100) {
      toast.warning('Points must be between 1 and 100.')
      return
    }
    setAddingId(question.id)
    try {
      await api.post(`/exams/${id}/questions`, { question_id: question.id, points })
      toast.success('Question added to the exam.')
      await refreshAll()
    } catch (err) {
      toast.error(err.message || 'Unable to add the question.')
    } finally {
      setAddingId(null)
    }
  }

  const handleUpdatePoints = async (item, points) => {
    setSavingPointsId(item.id)
    try {
      await api.put(`/exams/${id}/questions/${item.id}`, { points })
      toast.success('Points updated.')
      await loadExam(true)
    } catch (err) {
      toast.error(err.message || 'Unable to update points.')
    } finally {
      setSavingPointsId(null)
    }
  }

  const handleRemove = (item) => {
    getModal()?.confirm({
      title: 'Remove this question from the exam?',
      content: 'The question stays in your question bank and can be added again later.',
      okText: 'Remove question',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/exams/${id}/questions/${item.question_id}`)
          toast.success('Question removed from the exam.')
          await refreshAll()
        } catch (err) {
          toast.error(err.message || 'Unable to remove the question.')
        }
      },
    })
  }

  const handleMove = async (index, direction) => {
    const target = index + direction
    if (target < 0 || target >= exam.questions.length) return
    const current = exam.questions[index]
    const other = exam.questions[target]
    try {
      await api.put(`/exams/${id}/questions/${current.id}`, { order_index: other.order_index })
      await api.put(`/exams/${id}/questions/${other.id}`, { order_index: current.order_index })
      await loadExam(true)
    } catch (err) {
      toast.error(err.message || 'Unable to reorder questions.')
    }
  }

  if (loading && !exam) return <LoadingBlock label="Loading exam builder..." minHeight={420} />
  if (error && !exam) return <ErrorState message={error} onRetry={() => loadExam()} minHeight={420} />
  if (!exam) return null

  const locked = Boolean(exam.is_locked)
  const addedIds = new Set(exam.questions.map((item) => item.question_id))
  const totalPoints = exam.total_points

  return (
    <div className="page-stack">
      <div className="detail-back-row">
        <Link to="/app/manage/exams" className="back-link"><ArrowLeftOutlined /> Exams</Link>
        <span className="muted">/</span>
        <span className="muted">Builder · {exam.course?.code}</span>
      </div>

      <PageHeader
        title={exam.title}
        subtitle={`${exam.course?.code} · ${exam.course?.title} · ${exam.description || 'No description provided.'}`}
        extra={
          <div className="builder-head-actions">
            <Button icon={<UnorderedListOutlined />} onClick={() => navigate('/app/manage/exams')}>
              All exams
            </Button>
            <Button icon={<CheckCircleOutlined />} onClick={() => navigate(`/app/manage/exams/${id}/attempts`)}>
              Attempts &amp; grading{exam.analytics?.pending_grading_count ? ` (${exam.analytics.pending_grading_count})` : ''}
            </Button>
            <Button
              icon={exam.results_released ? <EyeInvisibleOutlined /> : <EyeOutlined />}
              onClick={handleToggleRelease}
              loading={busy}
            >
              {exam.results_released ? 'Withhold results' : 'Release results'}
            </Button>
            {exam.status === 'draft' || exam.status === 'closed' ? (
              <Button type="primary" icon={<RocketOutlined />} loading={busy} onClick={handlePublish}>
                {exam.status === 'closed' ? 'Reopen exam' : 'Publish exam'}
              </Button>
            ) : (
              <Button danger icon={<StopOutlined />} loading={busy} onClick={handleClose}>Close exam</Button>
            )}
          </div>
        }
      />

      <section className="surface-card builder-meta">
        <div className="builder-meta-item">
          <span>Status</span>
          <div className="table-tags"><ExamStatusPill status={exam.status} /><PhasePill phase={exam.phase} /></div>
        </div>
        <div className="builder-meta-item">
          <span><ClockCircleOutlined /> Exam window</span>
          <strong>{formatDateTime(exam.start_at)} — {formatDateTime(exam.end_at)}</strong>
        </div>
        <div className="builder-meta-item">
          <span>Duration & pass mark</span>
          <strong>{formatMinutes(exam.duration_minutes)} · Pass at {exam.pass_score}%</strong>
        </div>
        <div className="builder-meta-item">
          <span>Questions & points</span>
          <strong>{exam.questions.length} question{exam.questions.length === 1 ? '' : 's'} · {totalPoints} points</strong>
        </div>
        <div className="builder-meta-item">
          <span>Submissions</span>
          <strong>{exam.analytics?.submitted_count || 0} submitted · {exam.analytics?.pending_grading_count || 0} to grade</strong>
        </div>
        <div className="builder-meta-item">
          <span>Settings &amp; results</span>
          <strong>{exam.show_answers ? 'Show answers' : 'Hide answers'} · {exam.shuffle_questions ? 'Shuffled' : 'Fixed order'} · Results {exam.results_released ? 'released' : 'withheld'}</strong>
        </div>
      </section>

      {locked ? (
        <Alert
          type="info"
          showIcon
          icon={<ClockCircleOutlined />}
          message="Questions are locked"
          description="Students have already started this exam, so questions, points and ordering can no longer be changed. You can still review attempts and close the exam."
          style={{ borderRadius: 14 }}
        />
      ) : null}

      <div className="builder-grid">
        <div className="builder-main">
          <div className="section-row">
            <div>
              <h2>Exam questions <span className="count-chip">{exam.questions.length}</span></h2>
              <p>Questions are shown to students in this order{exam.shuffle_questions ? ' (shuffled per student)' : ''}. Each question is worth the points you set.</p>
            </div>
          </div>

          {exam.questions.length === 0 ? (
            <div className="surface-card">
              <EmptyState
                icon={<UnorderedListOutlined />}
                title="This exam has no questions yet"
                description="Pick questions from your question bank on the right. You need at least one question before publishing."
                minHeight={280}
              />
            </div>
          ) : (
            <div className="builder-q-list">
              {exam.questions.map((item, index) => (
                <ExamQuestionCard
                  key={item.id}
                  item={item}
                  index={index}
                  total={exam.questions.length}
                  locked={locked}
                  saving={savingPointsId === item.id}
                  onUpdatePoints={handleUpdatePoints}
                  onRemove={handleRemove}
                  onMove={handleMove}
                />
              ))}
            </div>
          )}
        </div>

        <aside className="builder-side">
          <section className="surface-card bank-panel">
            <div className="bank-panel-head">
              <div>
                <h2>Add from question bank</h2>
                <p>{exam.course?.code} · {truncate(exam.course?.title, 30)}</p>
              </div>
              <span className="pill pill-indigo">{bankTotal} in bank</span>
            </div>
            <div className="bank-filters">
              <Input.Search
                value={bankSearchInput}
                onChange={(event) => {
                  setBankSearchInput(event.target.value)
                  if (!event.target.value) {
                    setBankSearch('')
                    setBankPage(1)
                  }
                }}
                onSearch={(value) => {
                  setBankSearch(value.trim())
                  setBankPage(1)
                }}
                placeholder="Search questions…"
                allowClear
                enterButton={<SearchOutlined />}
              />
              <Select
                value={bankType || undefined}
                onChange={(value) => {
                  setBankType(value || '')
                  setBankPage(1)
                }}
                placeholder="All types"
                allowClear
                style={{ width: '100%', marginTop: 10 }}
                options={Object.entries(QUESTION_TYPE_LABELS).map(([value, label]) => ({ value, label }))}
              />
            </div>

            {locked ? (
              <div className="bank-locked-note">
                <ClockCircleOutlined /> The question bank is locked while the exam has active attempts.
              </div>
            ) : bankLoading ? (
              <div className="bank-loading"><Spin /></div>
            ) : bankItems.length === 0 ? (
              <EmptyState
                icon={<SearchOutlined />}
                title="No questions found"
                description={bankSearch || bankType ? 'Try a different search or type.' : 'Create questions in your question bank for this course first.'}
                action={!bankSearch && !bankType ? <Button type="primary" onClick={() => navigate('/app/questions')}>Open question bank</Button> : null}
                minHeight={220}
              />
            ) : (
              <div className="bank-list">
                {bankItems.map((question) => {
                  const alreadyAdded = addedIds.has(question.id)
                  return (
                    <div className={`bank-q-item ${alreadyAdded ? 'added' : ''}`} key={question.id}>
                      <div className="bank-q-top">
                        <div className="table-tags">
                          <QuestionTypePill type={question.type} />
                          <DifficultyPill difficulty={question.difficulty} />
                        </div>
                        {alreadyAdded ? <span className="pill pill-green"><CheckCircleOutlined /> Added</span> : null}
                      </div>
                      <p className="bank-q-stem">{truncate(question.stem, 130)}</p>
                      {!alreadyAdded ? (
                        <div className="bank-q-actions">
                          <div className="builder-points-editor">
                            <span>Points</span>
                            <InputNumber
                              size="small"
                              min={1}
                              max={100}
                              value={addPoints[question.id] ?? 5}
                              onChange={(value) => setAddPoints((prev) => ({ ...prev, [question.id]: value || 1 }))}
                              style={{ width: 66 }}
                            />
                          </div>
                          <Button
                            type="primary"
                            size="small"
                            icon={<PlusOutlined />}
                            loading={addingId === question.id}
                            onClick={() => handleAddQuestion(question)}
                            disabled={locked}
                          >
                            Add to exam
                          </Button>
                        </div>
                      ) : null}
                    </div>
                  )
                })}
                {bankPages > 1 ? (
                  <div className="bank-pagination">
                    <Pagination
                      simple
                      size="small"
                      current={bankPage}
                      pageSize={5}
                      total={bankTotal}
                      onChange={setBankPage}
                    />
                  </div>
                ) : null}
              </div>
            )}
          </section>
        </aside>
      </div>
    </div>
  )
}

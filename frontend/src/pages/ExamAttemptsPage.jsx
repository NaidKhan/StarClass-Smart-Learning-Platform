import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Alert, Button, Drawer, Input, InputNumber, Select, Spin, Table, Tooltip } from 'antd'
import {
  ArrowLeftOutlined,
  BarChartOutlined,
  CheckCircleFilled,
  CheckCircleOutlined,
  ClockCircleOutlined,
  CloseCircleFilled,
  EyeInvisibleOutlined,
  EyeOutlined,
  FileDoneOutlined,
  ReloadOutlined,
  SaveOutlined,
  SearchOutlined,
  StopOutlined,
  TrophyOutlined,
  UnorderedListOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import AvatarBadge from '../components/AvatarBadge'
import StatCard from '../components/StatCard'
import { AttemptStatusPill, Pill, QuestionTypePill } from '../components/StatusTags'
import { EmptyState, ErrorState, LoadingBlock } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import {
  formatDateTime,
  formatPercent,
  formatScore,
  fromNow,
  truncate,
} from '../utils/format'

function answerKeys(value) {
  if (!value) return []
  if (Array.isArray(value)) return value
  return String(value).split(',').map((item) => item.trim()).filter(Boolean)
}

function StudentAnswerView({ answer }) {
  if (answer.student_answer === null || answer.student_answer === undefined || answer.student_answer === '') {
    return <div className="answer-empty">No answer submitted</div>
  }
  if (answer.type === 'single_choice' || answer.type === 'multiple_choice') {
    const keys = answerKeys(answer.student_answer)
    const selected = answer.options.filter((option) => keys.includes(option.key))
    return (
      <div className="answer-chips">
        {selected.map((option) => (
          <span className="answer-chip" key={option.key}>
            <strong>{option.key}</strong> {option.text}
          </span>
        ))}
      </div>
    )
  }
  if (answer.type === 'true_false') {
    return <div className="answer-chips"><span className="answer-chip"><strong>{answer.student_answer === 'true' ? 'True' : 'False'}</strong></span></div>
  }
  return <div className="answer-text">{answer.student_answer}</div>
}

export default function ExamAttemptsPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')

  const [drawerOpen, setDrawerOpen] = useState(false)
  const [detail, setDetail] = useState(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [gradeDraft, setGradeDraft] = useState({})
  const [savingGrades, setSavingGrades] = useState(false)
  const [releasing, setReleasing] = useState(false)
  const [actingAttemptId, setActingAttemptId] = useState(null)

  const load = useCallback(
    (silent = false) => {
      if (!silent) setLoading(true)
      setError('')
      return api
        .get(`/exams/${id}/attempts`)
        .then((res) => {
          setData(res.data)
          return res.data
        })
        .catch((err) => setError(err.message || 'Unable to load exam attempts.'))
        .finally(() => {
          if (!silent) setLoading(false)
        })
    },
    [id],
  )

  useEffect(() => {
    load()
  }, [load])

  // Live monitoring: refresh attempts every 6 s while the exam is published.
  useEffect(() => {
    if (data?.exam?.status !== 'published') return undefined
    const timer = window.setInterval(() => load(true), 6000)
    return () => window.clearInterval(timer)
  }, [data?.exam?.status, load])

  const handleExtend = async (attempt) => {
    setActingAttemptId(`extend-${attempt.id}`)
    try {
      const res = await api.post(`/attempts/${attempt.id}/extend`, { minutes: 5 })
      toast.success(`Added 5 minutes to ${attempt.student?.full_name}'s attempt — new deadline ${formatDateTime(res.data.expires_at)}.`)
      await load(true)
    } catch (err) {
      toast.error(err.message || 'Unable to extend this attempt.')
    } finally {
      setActingAttemptId(null)
    }
  }

  const handleForceSubmit = (attempt) => {
    getModal()?.confirm({
      title: `Force submit ${attempt.student?.full_name}'s attempt?`,
      content: 'The exam closes immediately for this student. Their currently autosaved answers will be graded and they will not be able to continue.',
      okText: 'Force submit',
      okButtonProps: { danger: true },
      onOk: async () => {
        setActingAttemptId(`force-${attempt.id}`)
        try {
          const res = await api.post(`/attempts/${attempt.id}/force-submit`)
          toast.success(`Attempt submitted for ${attempt.student?.full_name}. ${res.data.answered_count || 0}/${res.data.questions_count || 0} answers were saved.`)
          await load(true)
        } catch (err) {
          toast.error(err.message || 'Unable to force submit this attempt.')
        } finally {
          setActingAttemptId(null)
        }
      },
    })
  }

  const handleToggleRelease = () => {
    if (!data?.exam) return
    const releasingNow = !data.exam.results_released
    getModal()?.confirm({
      title: releasingNow ? 'Release results to students?' : 'Withhold results from students?',
      content: releasingNow
        ? 'Students will immediately see their scores, answer review (when the exam allows it) and your feedback.'
        : 'Students will only see a locked submission status until you release results again.',
      okText: releasingNow ? 'Release results' : 'Withhold results',
      okButtonProps: releasingNow ? {} : { danger: true },
      onOk: async () => {
        setReleasing(true)
        try {
          const res = await api.post(`/exams/${id}/release-results`, { released: releasingNow })
          setData((prev) => ({ ...prev, exam: { ...prev.exam, results_released: res.data.results_released } }))
          toast.success(releasingNow ? 'Results released to students.' : 'Results withheld from students.')
          await load(true)
        } catch (err) {
          toast.error(err.message || 'Unable to update result release.')
        } finally {
          setReleasing(false)
        }
      },
    })
  }

  const openAttempt = useCallback((attempt) => {
    setDrawerOpen(true)
    setDetail(null)
    setDetailLoading(true)
    api
      .get(`/attempts/${attempt.id}`)
      .then((res) => {
        setDetail(res.data)
        const draft = {}
        ;(res.data.answers || []).forEach((answer) => {
          if (answer.type === 'short_answer') {
            draft[answer.answer_id] = {
              points_awarded: answer.points_awarded ?? 0,
              teacher_feedback: answer.teacher_feedback || '',
            }
          }
        })
        setGradeDraft(draft)
      })
      .catch((err) => {
        toast.error(err.message || 'Unable to load attempt details.')
        setDrawerOpen(false)
      })
      .finally(() => setDetailLoading(false))
  }, [])

  const handleSaveGrades = async () => {
    if (!detail) return
    const shortAnswers = detail.answers.filter((answer) => answer.type === 'short_answer')
    if (!shortAnswers.length) {
      toast.info('This attempt has no short-answer questions to grade.')
      return
    }
    const grades = []
    for (const answer of shortAnswers) {
      const draft = gradeDraft[answer.answer_id] || {}
      const points = Number(draft.points_awarded)
      if (Number.isNaN(points) || points < 0 || points > answer.points) {
        toast.warning(`Points for question “${truncate(answer.stem, 40)}” must be between 0 and ${answer.points}.`)
        return
      }
      grades.push({
        answer_id: answer.answer_id,
        points_awarded: points,
        teacher_feedback: (draft.teacher_feedback || '').trim(),
      })
    }
    setSavingGrades(true)
    try {
      const res = await api.put(`/attempts/${detail.id}/grade`, { grades })
      setDetail(res.data)
      const draft = {}
      ;(res.data.answers || []).forEach((answer) => {
        if (answer.type === 'short_answer') {
          draft[answer.answer_id] = {
            points_awarded: answer.points_awarded ?? 0,
            teacher_feedback: answer.teacher_feedback || '',
          }
        }
      })
      setGradeDraft(draft)
      toast.success('Grades saved and attempt finalized.')
      load(true)
    } catch (err) {
      toast.error(err.message || 'Unable to save grades.')
    } finally {
      setSavingGrades(false)
    }
  }

  const attempts = data?.attempts || []
  const filteredAttempts = useMemo(() => {
    const term = search.trim().toLowerCase()
    return attempts.filter((attempt) => {
      if (statusFilter && attempt.status !== statusFilter) return false
      if (!term) return true
      return (
        attempt.student?.full_name?.toLowerCase().includes(term) ||
        attempt.student?.email?.toLowerCase().includes(term) ||
        attempt.student?.student_no?.toLowerCase().includes(term)
      )
    })
  }, [attempts, search, statusFilter])

  if (loading && !data) return <LoadingBlock label="Loading exam attempts..." minHeight={420} />
  if (error && !data) return <ErrorState message={error} onRetry={() => load()} minHeight={420} />
  if (!data) return null

  const exam = data.exam
  const analytics = data.analytics

  const columns = [
    {
      title: 'Student',
      key: 'student',
      render: (_, row) => (
        <div className="table-user-cell">
          <AvatarBadge user={row.student} size={38} />
          <div>
            <strong>{row.student?.full_name}</strong>
            <span>{row.student?.student_no || row.student?.email}</span>
          </div>
        </div>
      ),
    },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 140, render: (value) => <AttemptStatusPill status={value} /> },
    {
      title: 'Submitted',
      key: 'submitted_at',
      width: 178,
      render: (_, row) => (row.submitted_at
        ? <div className="table-two-line"><strong>{formatDateTime(row.submitted_at)}</strong><span>{fromNow(row.submitted_at)}</span></div>
        : row.expires_at
          ? <div className="table-two-line"><strong>Deadline {formatDateTime(row.expires_at)}</strong><span>{fromNow(row.expires_at)}</span></div>
          : <span className="muted">Not submitted</span>),
    },
    {
      title: 'Integrity',
      key: 'integrity',
      width: 118,
      render: (_, row) => (row.tab_switch_count ? <span className="pill pill-amber">{row.tab_switch_count} tab switch{row.tab_switch_count === 1 ? '' : 'es'}</span> : <span className="muted">Clean</span>),
    },
    {
      title: 'Score',
      key: 'score',
      width: 172,
      render: (_, row) => {
        if (row.status === 'in_progress') {
          const answered = row.answered_count || 0
          const total = row.questions_count || 0
          const pct = total ? Math.round((answered / total) * 100) : 0
          return (
            <div className="table-two-line">
              <strong>{answered} / {total} answered · autosaving</strong>
              <span>{pct}% progress{row.last_activity_at ? ` · last activity ${formatDateTime(row.last_activity_at)}` : ' · not started'}</span>
            </div>
          )
        }
        return (
          <div className="table-two-line">
            <strong>{formatScore(row.score)} / {row.total_points} pts · {formatPercent(row.percentage)}</strong>
            <span className={row.passed ? 'text-success' : 'text-danger'}>
              {row.passed ? 'Passed' : 'Below pass mark'} · theory {formatScore(row.objective_score)} + written {formatScore(row.subjective_score)}
            </span>
          </div>
        )
      },
    },
    {
      title: 'Action',
      key: 'action',
      width: 238,
      render: (_, row) => {
        if (row.status === 'in_progress') {
          return (
            <div className="attempt-live-actions">
              <Button
                size="small"
                icon={<ClockCircleOutlined />}
                loading={actingAttemptId === `extend-${row.id}`}
                onClick={() => handleExtend(row)}
              >
                +5 min
              </Button>
              <Button
                size="small"
                danger
                icon={<StopOutlined />}
                loading={actingAttemptId === `force-${row.id}`}
                onClick={() => handleForceSubmit(row)}
              >
                Force submit
              </Button>
            </div>
          )
        }
        return (
          <Button
            type={row.status === 'submitted' ? 'primary' : 'default'}
            icon={row.status === 'submitted' ? <ClockCircleOutlined /> : <EyeOutlined />}
            onClick={() => openAttempt(row)}
          >
            {row.status === 'submitted' ? 'Grade now' : 'Review'}
          </Button>
        )
      },
    },
  ]

  const detailShortAnswers = detail ? detail.answers.filter((answer) => answer.type === 'short_answer') : []
  const detailMaxScore = detail?.total_points || 0

  return (
    <div className="page-stack">
      <div className="detail-back-row">
        <Link to="/app/manage/exams" className="back-link"><ArrowLeftOutlined /> Exams</Link>
        <span className="muted">/</span>
        <span className="muted">{exam.course?.code} · Attempts</span>
      </div>

      <PageHeader
        title={exam.title}
        subtitle={`${exam.course?.code} · ${exam.course?.title} · Review submissions and grade short-answer responses.`}
        extra={
          <div className="builder-head-actions">
            <Button
              icon={exam.results_released ? <EyeInvisibleOutlined /> : <EyeOutlined />}
              loading={releasing}
              onClick={handleToggleRelease}
            >
              {exam.results_released ? 'Withhold results' : 'Release results'}
            </Button>
            <Button icon={<UnorderedListOutlined />} onClick={() => navigate(`/app/manage/exams/${id}`)}>Open builder</Button>
            <Button icon={<ReloadOutlined />} onClick={() => load(true)}>Refresh</Button>
          </div>
        }
      />

      <section className={`attempts-control-strip ${exam.results_released ? 'released' : 'withheld'}`}>
        <div>
          {exam.results_released ? <EyeOutlined /> : <EyeInvisibleOutlined />}
          <div>
            <strong>{exam.results_released ? 'Results are released to students' : 'Results are withheld from students'}</strong>
            <span>
              {exam.results_released
                ? 'Students can open their scores, feedback and answer review (when allowed for this exam).'
                : 'Students only see a locked “awaiting teacher release” status. Release when you are ready.'}
            </span>
          </div>
        </div>
        <span className="attempts-live-hint"><span className="live-pulse-dot" /> Auto-refreshes every 6s</span>
      </section>

      <section className="stats-grid stats-grid-5">
        <StatCard icon={<FileDoneOutlined />} tone="indigo" label="Submissions" value={analytics.submitted_count} hint={`${analytics.in_progress_count} in progress`} />
        <StatCard icon={<CheckCircleOutlined />} tone="teal" label="Graded" value={analytics.graded_count} hint={`${analytics.total_attempts} total attempts`} />
        <StatCard icon={<ClockCircleOutlined />} tone="amber" label="Pending review" value={analytics.pending_grading_count} hint="Short answers to grade" />
        <StatCard icon={<TrophyOutlined />} tone="blue" label="Average score" value={analytics.average_percentage === null ? '—' : formatPercent(analytics.average_percentage)} hint={analytics.average_score === null ? 'No graded attempts yet' : `${formatScore(analytics.average_score)} / ${exam.total_points} pts average`} />
        <StatCard icon={<BarChartOutlined />} tone="green" label="Pass rate" value={analytics.pass_rate === null ? '—' : formatPercent(analytics.pass_rate)} hint={`Pass mark ${exam.pass_score}% · highest ${analytics.highest_percentage === null ? '—' : formatPercent(analytics.highest_percentage)}`} />
      </section>

      {analytics.pending_grading_count > 0 ? (
        <Alert
          type="warning"
          showIcon
          icon={<ClockCircleOutlined />}
          message={`${analytics.pending_grading_count} submission${analytics.pending_grading_count === 1 ? '' : 's'} waiting for manual grading`}
          description="Open a pending submission below, award points for each short-answer response and save to finalize the student's score."
          style={{ borderRadius: 14 }}
        />
      ) : null}

      <div className="surface-card table-card">
        <div className="attempts-toolbar">
          <Input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            prefix={<SearchOutlined />}
            placeholder="Search by student name, email or student number…"
            allowClear
            style={{ maxWidth: 380 }}
          />
          <Select
            value={statusFilter || undefined}
            onChange={(value) => setStatusFilter(value || '')}
            placeholder="All statuses"
            allowClear
            style={{ width: 190 }}
            options={[
              { value: 'submitted', label: 'Pending review' },
              { value: 'graded', label: 'Graded' },
              { value: 'in_progress', label: 'In progress' },
            ]}
          />
          <span className="muted" style={{ marginLeft: 'auto' }}>
            Showing {filteredAttempts.length} of {attempts.length} attempts
          </span>
        </div>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={filteredAttempts}
          scroll={{ x: 1020 }}
          pagination={{ pageSize: 8, showSizeChanger: false, hideOnSinglePage: true }}
          locale={{
            emptyText: (
              <EmptyState
                icon={<FileDoneOutlined />}
                title={attempts.length === 0 ? 'No attempts yet' : 'No attempts match your filters'}
                description={attempts.length === 0 ? 'Once students start this exam, their submissions will appear here for grading.' : 'Try a different student name or status.'}
                minHeight={240}
              />
            ),
          }}
        />
      </div>

      <Drawer
        title={detail ? `Review attempt · ${detail.student?.full_name}` : 'Review attempt'}
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={780}
        footer={
          detail && detailShortAnswers.length > 0 ? (
            <div className="drawer-footer">
              <span className="muted">
                {detail.status === 'graded' ? 'This attempt is graded. You can adjust points and save again.' : 'Award points for every short-answer response to finalize the grade.'}
              </span>
              <Button onClick={() => setDrawerOpen(false)}>Close</Button>
              <Button type="primary" icon={<SaveOutlined />} loading={savingGrades} onClick={handleSaveGrades}>
                {detail.status === 'graded' ? 'Update grades' : 'Save grades & finalize'}
              </Button>
            </div>
          ) : (
            <div className="drawer-footer"><Button onClick={() => setDrawerOpen(false)}>Close</Button></div>
          )
        }
      >
        {detailLoading || !detail ? (
          <LoadingBlock label="Loading attempt..." minHeight={360} />
        ) : (
          <div className="grade-detail">
            <div className="grade-summary">
              <div className="grade-summary-student">
                <AvatarBadge user={detail.student} size={46} />
                <div>
                  <strong>{detail.student?.full_name}</strong>
                  <span>{detail.student?.email} · {detail.student?.student_no || 'No student number'}</span>
                </div>
                <AttemptStatusPill status={detail.status} />
              </div>
              <div className="grade-summary-grid">
                <div><span>Score</span><strong>{formatScore(detail.score)} / {detailMaxScore}</strong></div>
                <div><span>Percentage</span><strong>{formatPercent(detail.percentage)}</strong></div>
                <div><span>Objective</span><strong>{formatScore(detail.objective_score)}</strong></div>
                <div><span>Short answers</span><strong>{formatScore(detail.subjective_score)}</strong></div>
                <div><span>Submitted</span><strong>{formatDateTime(detail.submitted_at)}</strong></div>
                <div><span>Tab switches</span><strong>{detail.tab_switch_count}</strong></div>
              </div>
              {detail.status === 'submitted' ? (
                <Alert type="warning" showIcon message={`Pending review — objective questions earned ${formatScore(detail.objective_score)} points. Short answers are not yet counted in the final score.`} style={{ borderRadius: 12 }} />
              ) : null}
            </div>

            <h3 className="grade-section-title">Question-by-question review</h3>
            {detail.answers.map((answer, index) => {
              const isShort = answer.type === 'short_answer'
              const draft = gradeDraft[answer.answer_id] || { points_awarded: 0, teacher_feedback: '' }
              const objectiveCorrect = answer.is_correct === true
              const objectiveWrong = answer.is_correct === false
              return (
                <article className={`grade-answer-card ${isShort ? 'short-answer' : ''}`} key={answer.question_id}>
                  <div className="grade-answer-head">
                    <span className="builder-q-num">{index + 1}</span>
                    <div className="table-tags">
                      <QuestionTypePill type={answer.type} />
                      <span className="pill pill-slate">{answer.points} pts</span>
                    </div>
                    {!isShort ? (
                      objectiveCorrect ? (
                        <span className="pill pill-green"><CheckCircleFilled /> Correct · {formatScore(answer.points_awarded)}/{answer.points}</span>
                      ) : (
                        <span className="pill pill-red"><CloseCircleFilled /> Incorrect · 0/{answer.points}</span>
                      )
                    ) : (
                      <span className={`pill ${answer.graded ? 'pill-green' : 'pill-amber'}`}>
                        {answer.graded ? `${formatScore(answer.points_awarded)}/${answer.points} awarded` : 'Awaiting grade'}
                      </span>
                    )}
                  </div>
                  <p className="grade-question-stem">{answer.stem}</p>

                  {answer.options?.length ? (
                    <div className="grade-options">
                      {answer.options.map((option) => {
                        const studentKeys = answerKeys(answer.student_answer)
                        const isSelected = studentKeys.includes(option.key)
                        const isCorrectKey = answerKeys(answer.correct_answer).includes(option.key)
                        return (
                          <div
                            key={option.key}
                            className={`grade-option ${isSelected ? 'student-picked' : ''} ${isCorrectKey ? 'correct-key' : ''}`}
                          >
                            <span className="builder-option-key">{option.key}</span>
                            <span className="grade-option-text">{option.text}</span>
                            <span className="grade-option-tags">
                              {isSelected ? <span className="mini-tag mini-tag-blue">Student</span> : null}
                              {isCorrectKey ? <span className="mini-tag mini-tag-green">Correct</span> : null}
                            </span>
                          </div>
                        )
                      })}
                    </div>
                  ) : null}

                  {answer.type === 'true_false' ? (
                    <div className="grade-tf-row">
                      <span className="muted">Student answered:</span>
                      <strong>{answer.student_answer === 'true' ? 'True' : answer.student_answer === 'false' ? 'False' : 'No answer'}</strong>
                      {answer.correct_answer ? (
                        <>
                          <span className="muted">· Correct answer:</span>
                          <strong>{answer.correct_answer === 'true' ? 'True' : 'False'}</strong>
                        </>
                      ) : null}
                    </div>
                  ) : null}

                  {isShort ? (
                    <>
                      <div className="grade-submission">
                        <span className="grade-label">Student response</span>
                        <StudentAnswerView answer={answer} />
                      </div>
                      {answer.correct_answer ? (
                        <div className="grade-reference">
                          <span className="grade-label">Model answer</span>
                          <p>{answer.correct_answer}</p>
                        </div>
                      ) : null}
                      <div className="grade-inputs">
                        <div className="grade-points-input">
                          <label className="grade-label" htmlFor={`points-${answer.answer_id}`}>Points awarded</label>
                          <InputNumber
                            id={`points-${answer.answer_id}`}
                            min={0}
                            max={answer.points}
                            step={0.5}
                            value={draft.points_awarded}
                            onChange={(value) => setGradeDraft((prev) => ({ ...prev, [answer.answer_id]: { ...draft, points_awarded: value ?? 0 } }))}
                            style={{ width: '100%' }}
                            addonAfter={`/ ${answer.points}`}
                          />
                        </div>
                        <div className="grade-feedback-input">
                          <label className="grade-label" htmlFor={`feedback-${answer.answer_id}`}>Feedback for the student (optional)</label>
                          <Input.TextArea
                            id={`feedback-${answer.answer_id}`}
                            rows={2}
                            maxLength={2000}
                            showCount
                            value={draft.teacher_feedback}
                            onChange={(event) => setGradeDraft((prev) => ({ ...prev, [answer.answer_id]: { ...draft, teacher_feedback: event.target.value } }))}
                            placeholder="Explain the score and how the answer could be improved…"
                          />
                        </div>
                      </div>
                    </>
                  ) : null}

                  {answer.explanation ? (
                    <p className="grade-explanation"><strong>Explanation:</strong> {answer.explanation}</p>
                  ) : null}
                </article>
              )
            })}
          </div>
        )}
      </Drawer>
    </div>
  )
}

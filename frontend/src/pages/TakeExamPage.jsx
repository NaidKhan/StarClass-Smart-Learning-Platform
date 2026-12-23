import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Button, Modal, Progress, Spin } from 'antd'
import {
  ArrowLeftOutlined,
  ArrowRightOutlined,
  CheckCircleFilled,
  CheckCircleOutlined,
  ClockCircleOutlined,
  ExclamationCircleFilled,
  FileDoneOutlined,
  FlagFilled,
  FlagOutlined,
  ReloadOutlined,
  SafetyCertificateOutlined,
  SendOutlined,
  SyncOutlined,
  WarningOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import Brand from '../components/Brand'
import AvatarBadge from '../components/AvatarBadge'
import QuestionAnswerInput from '../components/QuestionAnswerInput'
import { DifficultyPill, QuestionTypePill } from '../components/StatusTags'
import { toast } from '../utils/feedback'
import { dayjs } from '../utils/format'

const draftKey = (attemptId) => `starclass_exam_draft_${attemptId}`

function hydrateAnswers(rawMap, questions) {
  const hydrated = {}
  questions.forEach((question) => {
    const raw = rawMap?.[question.id]
    if (raw === undefined || raw === null || raw === '') return
    if (question.type === 'multiple_choice') {
      hydrated[question.id] = String(raw).split(',').map((item) => item.trim()).filter(Boolean)
    } else {
      hydrated[question.id] = String(raw)
    }
  })
  return hydrated
}

function formatClock(totalSeconds) {
  const value = Math.max(0, Math.floor(totalSeconds || 0))
  const hours = Math.floor(value / 3600)
  const minutes = Math.floor((value % 3600) / 60)
  const seconds = value % 60
  if (hours > 0) return `${hours}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
}

export default function TakeExamPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()

  const [payload, setPayload] = useState(null)
  const [initializing, setInitializing] = useState(true)
  const [error, setError] = useState('')
  const [answers, setAnswers] = useState({})
  const [flags, setFlags] = useState([])
  const [current, setCurrent] = useState(0)
  const [tabSwitches, setTabSwitches] = useState(0)
  const [timeLeft, setTimeLeft] = useState(0)
  const [totalSeconds, setTotalSeconds] = useState(0)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [restoredNotice, setRestoredNotice] = useState(false)
  const [saveState, setSaveState] = useState('saved')
  const [savedAt, setSavedAt] = useState(null)

  const deadlineRef = useRef(0)
  const submittedRef = useRef(false)
  const submittingRef = useRef(false)
  const autoAttemptedRef = useRef(false)
  const answersRef = useRef({})
  const tabSwitchesRef = useRef(0)
  const payloadRef = useRef(null)

  useEffect(() => {
    answersRef.current = answers
  }, [answers])
  useEffect(() => {
    tabSwitchesRef.current = tabSwitches
  }, [tabSwitches])
  useEffect(() => {
    payloadRef.current = payload
  }, [payload])

  const startExam = useCallback(() => {
    setInitializing(true)
    setError('')
    setPayload(null)
    submittedRef.current = false
    submittingRef.current = false
    autoAttemptedRef.current = false
    api
      .post(`/exams/${id}/start`)
      .then((res) => {
        const data = res.data
        let draft = null
        try {
          draft = JSON.parse(localStorage.getItem(draftKey(data.attempt.id)) || 'null')
        } catch {
          draft = null
        }
        const serverAnswers = hydrateAnswers(data.saved_answers, data.questions)
        if (draft) {
          const restoredAnswers = { ...serverAnswers, ...(draft.answers || {}) }
          const restoredFlags = draft.flags || []
          const restoredIndex = Math.min(Math.max(0, draft.current || 0), Math.max(0, data.questions.length - 1))
          setAnswers(restoredAnswers)
          answersRef.current = restoredAnswers
          setFlags(restoredFlags)
          setCurrent(restoredIndex)
          const restoredSwitches = Math.max(draft.tabSwitches || 0, data.attempt.tab_switch_count || 0)
          setTabSwitches(restoredSwitches)
          tabSwitchesRef.current = restoredSwitches
          setRestoredNotice(true)
        } else {
          setAnswers(serverAnswers)
          answersRef.current = serverAnswers
          setFlags([])
          setCurrent(0)
          const initialSwitches = data.attempt.tab_switch_count || 0
          setTabSwitches(initialSwitches)
          tabSwitchesRef.current = initialSwitches
        }
        setSaveState('saved')
        setSavedAt(null)
        const serverNow = dayjs(data.server_now).valueOf()
        const expires = dayjs(data.attempt.expires_at).valueOf()
        const remainingMs = Math.max(0, expires - serverNow)
        deadlineRef.current = Date.now() + remainingMs
        const remainingSeconds = Math.max(0, Math.ceil(remainingMs / 1000))
        setTotalSeconds(remainingSeconds)
        setTimeLeft(remainingSeconds)
        setPayload(data)
        payloadRef.current = data
      })
      .catch((err) => setError(err.message || 'Unable to start this exam.'))
      .finally(() => setInitializing(false))
  }, [id])

  useEffect(() => {
    startExam()
  }, [startExam])

  const doSubmit = useCallback(
    async (auto = false) => {
      const data = payloadRef.current
      if (!data || submittedRef.current || submittingRef.current) return
      submittingRef.current = true
      setSubmitting(true)
      const currentAnswers = answersRef.current || {}
      const answerList = data.questions.map((question) => ({
        question_id: question.id,
        answer: currentAnswers[question.id] ?? null,
      }))
      try {
        const res = await api.post(`/exams/${data.exam.id}/submit`, {
          answers: answerList,
          tab_switch_count: tabSwitchesRef.current || 0,
        })
        submittedRef.current = true
        try {
          localStorage.removeItem(draftKey(data.attempt.id))
        } catch {
          // Storage may be unavailable in private mode; the server already holds the submission.
        }
        toast.success(auto ? 'Time is up — your exam was submitted automatically.' : 'Exam submitted successfully.')
        navigate(`/app/results/${res.data.id}`, { replace: true })
      } catch (err) {
        submittingRef.current = false
        setSubmitting(false)
        toast.error(err.message || 'Unable to submit your exam. Check your connection and try again.')
      }
    },
    [navigate],
  )

  // Countdown timer driven by a server-adjusted deadline (immune to local clock changes).
  useEffect(() => {
    if (!payload) return undefined
    const tick = () => {
      if (submittedRef.current) return
      const remaining = Math.max(0, Math.ceil((deadlineRef.current - Date.now()) / 1000))
      setTimeLeft(remaining)
      if (remaining <= 0 && !autoAttemptedRef.current) {
        autoAttemptedRef.current = true
        doSubmit(true)
      }
    }
    tick()
    const timer = window.setInterval(tick, 500)
    return () => window.clearInterval(timer)
  }, [payload, doSubmit])

  // Track tab switches as an integrity signal (shown to the teacher in the grading view).
  useEffect(() => {
    if (!payload) return undefined
    const onVisibility = () => {
      if (document.hidden && !submittedRef.current) {
        setTabSwitches((prev) => {
          const next = prev + 1
          tabSwitchesRef.current = next
          return next
        })
        toast.warning('Tab switch detected. This is recorded in your exam integrity report.', 3)
      }
    }
    document.addEventListener('visibilitychange', onVisibility)
    return () => document.removeEventListener('visibilitychange', onVisibility)
  }, [payload])

  // Warn before accidentally closing or refreshing the page during an active attempt.
  useEffect(() => {
    if (!payload) return undefined
    const onBeforeUnload = (event) => {
      if (submittedRef.current) return
      event.preventDefault()
      event.returnValue = ''
    }
    window.addEventListener('beforeunload', onBeforeUnload)
    return () => window.removeEventListener('beforeunload', onBeforeUnload)
  }, [payload])

  // Persist in-progress answers so an accidental refresh does not lose work.
  useEffect(() => {
    if (!payload || submittedRef.current) return
    try {
      localStorage.setItem(
        draftKey(payload.attempt.id),
        JSON.stringify({ answers, flags, current, tabSwitches }),
      )
    } catch {
      // Ignore storage quota / private mode errors.
    }
  }, [answers, flags, current, tabSwitches, payload])

  // Server-side autosave: lets the teacher monitor progress and force-submit if needed.
  useEffect(() => {
    if (!payload || submittedRef.current) return undefined
    const timer = window.setTimeout(() => {
      if (submittedRef.current || submittingRef.current) return
      setSaveState('saving')
      const body = {
        answers: payload.questions.map((item) => ({
          question_id: item.id,
          answer: answers[item.id] ?? null,
        })),
        tab_switch_count: tabSwitchesRef.current,
      }
      api
        .put(`/exams/${payload.exam.id}/autosave`, body)
        .then((res) => {
          if (submittedRef.current) return
          setSaveState('saved')
          setSavedAt(res.data.saved_at)
        })
        .catch(() => {
          if (!submittedRef.current) setSaveState('error')
        })
    }, 1100)
    return () => window.clearTimeout(timer)
  }, [answers, tabSwitches, payload])

  // Poll teacher controls: deadline extensions and force-submission.
  useEffect(() => {
    if (!payload) return undefined
    let cancelled = false
    const poll = async () => {
      if (submittedRef.current) return
      try {
        const res = await api.get(`/exams/${payload.exam.id}/attempt-state`)
        if (cancelled || submittedRef.current) return
        const state = res.data.attempt
        if (state.status !== 'in_progress') {
          submittedRef.current = true
          try {
            localStorage.removeItem(draftKey(payload.attempt.id))
          } catch {
            // ignore storage errors
          }
          toast.info('Your teacher submitted this exam for you. Opening your submission status…', 4)
          navigate(`/app/results/${payload.attempt.id}`, { replace: true })
          return
        }
        const newDeadline = dayjs(state.expires_at).valueOf()
        if (newDeadline > deadlineRef.current + 1500) {
          deadlineRef.current = newDeadline
          const serverNow = dayjs(res.data.server_now).valueOf()
          const remaining = Math.max(0, Math.ceil((newDeadline - serverNow) / 1000))
          setTimeLeft(remaining)
          setTotalSeconds((prev) => Math.max(prev, remaining))
          toast.info(`Your teacher extended the exam time. ${formatClock(remaining)} remaining.`, 4)
        }
        if ((state.tab_switch_count || 0) > tabSwitchesRef.current) {
          tabSwitchesRef.current = state.tab_switch_count
          setTabSwitches(state.tab_switch_count)
        }
      } catch {
        // Ignore transient polling errors; the exam can continue offline with local autosave.
      }
    }
    const timer = window.setInterval(poll, 6000)
    return () => {
      cancelled = true
      window.clearInterval(timer)
    }
  }, [payload, navigate])

  useEffect(() => {
    if (restoredNotice) {
      toast.info('We restored your saved answers for this attempt.')
      setRestoredNotice(false)
    }
  }, [restoredNotice])

  const questions = payload?.questions || []
  const total = questions.length
  const safeCurrent = Math.min(current, Math.max(0, total - 1))
  const question = questions[safeCurrent]

  const isAnswered = useCallback((item) => {
    const value = answers[item.id]
    if (value === undefined || value === null) return false
    if (Array.isArray(value)) return value.length > 0
    return String(value).trim().length > 0
  }, [answers])

  const answeredCount = useMemo(() => questions.filter((item) => isAnswered(item)).length, [questions, isAnswered])
  const unansweredCount = total - answeredCount
  const flaggedCount = flags.length

  const toggleFlag = () => {
    if (!question) return
    setFlags((prev) => (prev.includes(question.id) ? prev.filter((item) => item !== question.id) : [...prev, question.id]))
  }

  const setAnswer = (value) => {
    if (!question) return
    setAnswers((prev) => ({ ...prev, [question.id]: value }))
  }

  if (initializing) {
    return (
      <div className="exam-boot">
        <Brand />
        <Spin size="large" />
        <h2>Preparing your exam…</h2>
        <p>Loading questions and starting your timer securely.</p>
      </div>
    )
  }

  if (error || !payload || !question) {
    return (
      <div className="exam-error-screen">
        <div className="exam-error-top"><Brand /></div>
        <div className="surface-card exam-error-card">
          <div className="exam-error-icon"><ExclamationCircleFilled /></div>
          <h1>We could not open this exam</h1>
          <p>{error || 'This exam is not available right now.'}</p>
          <div className="exam-error-actions">
            <Button size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate('/app/exams')}>
              Back to Exam Center
            </Button>
            <Button size="large" type="primary" icon={<ReloadOutlined />} onClick={startExam}>
              Try again
            </Button>
          </div>
        </div>
      </div>
    )
  }

  const timerDanger = timeLeft <= 300
  const timerWarn = !timerDanger && timeLeft <= 600
  const timerPercent = totalSeconds > 0 ? Math.min(100, Math.round((timeLeft / totalSeconds) * 100)) : 0
  const flagged = flags.includes(question.id)

  return (
    <div className="exam-shell">
      <header className="exam-topbar">
        <div className="exam-topbar-left">
          <Brand to="/app/exams" size={36} />
          <span className="exam-topbar-divider" />
          <div className="exam-topbar-title">
            <strong>{payload.exam.title}</strong>
            <span>{payload.exam.course.code} · {payload.exam.course.title}</span>
          </div>
        </div>
        <div className="exam-topbar-right">
          <div className={`exam-timer-pill ${timerDanger ? 'danger' : timerWarn ? 'warn' : ''}`}>
            <ClockCircleOutlined />
            <div>
              <span>Time remaining</span>
              <strong>{formatClock(timeLeft)}</strong>
            </div>
          </div>
          <Button type="primary" size="large" icon={<SendOutlined />} loading={submitting} onClick={() => setConfirmOpen(true)}>
            Submit exam
          </Button>
        </div>
      </header>

      <div className="exam-layout">
        <main className="exam-main">
          <div className="exam-mobile-progress">
            <span>Question {safeCurrent + 1} of {total}</span>
            <div>
              <Progress percent={Math.round((answeredCount / total) * 100)} showInfo={false} strokeColor="#5B4BFF" trailColor="#E9ECF5" size={['100%', 6]} />
              <span>{answeredCount}/{total} answered</span>
            </div>
          </div>

          <section className="surface-card exam-question-card">
            <div className="exam-question-top">
              <div className="exam-question-count">
                Question <strong>{safeCurrent + 1}</strong> <span>of {total}</span>
              </div>
              <div className="exam-question-tags">
                <QuestionTypePill type={question.type} />
                <DifficultyPill difficulty={question.difficulty} />
                <span className="pill pill-indigo">{question.points} point{question.points === 1 ? '' : 's'}</span>
              </div>
            </div>

            <div className="exam-question-toolbar">
              <button
                type="button"
                className={`flag-btn ${flagged ? 'active' : ''}`}
                onClick={toggleFlag}
              >
                {flagged ? <FlagFilled /> : <FlagOutlined />} {flagged ? 'Flagged for review' : 'Flag for review'}
              </button>
            </div>

            <h1 className="exam-question-stem">{question.stem}</h1>
            <QuestionAnswerInput
              question={question}
              value={answers[question.id]}
              onChange={setAnswer}
              disabled={submitting}
            />
          </section>

          <div className="exam-question-footer">
            <Button
              size="large"
              icon={<ArrowLeftOutlined />}
              disabled={safeCurrent === 0}
              onClick={() => setCurrent(Math.max(0, safeCurrent - 1))}
            >
              Previous
            </Button>
            <div className="exam-footer-status">
              {isAnswered(question) ? (
                <span className="exam-saved-hint"><CheckCircleFilled /> Answer saved on this device</span>
              ) : (
                <span className="exam-unsaved-hint">Not answered yet</span>
              )}
              <span className={`exam-autosave-state ${saveState}`}>
                {saveState === 'saving' ? <SyncOutlined spin /> : saveState === 'error' ? <WarningOutlined /> : <CheckCircleOutlined />}
                {saveState === 'saving'
                  ? 'Saving to server…'
                  : saveState === 'error'
                    ? 'Server save failed — local copy kept'
                    : `Teacher monitor synced${savedAt ? ` · ${dayjs(savedAt).format('h:mm:ss A')}` : ''}`}
              </span>
            </div>
            {safeCurrent < total - 1 ? (
              <Button
                type="primary"
                size="large"
                onClick={() => setCurrent(Math.min(total - 1, safeCurrent + 1))}
              >
                Next question <ArrowRightOutlined />
              </Button>
            ) : (
              <Button type="primary" size="large" icon={<SendOutlined />} onClick={() => setConfirmOpen(true)}>
                Review &amp; submit
              </Button>
            )}
          </div>
        </main>

        <aside className="exam-side">
          <section className="surface-card exam-side-card">
            <div className="exam-ring-wrap">
              <Progress
                type="circle"
                percent={timerPercent}
                size={124}
                strokeWidth={8}
                strokeColor={timerDanger ? '#EF4444' : timerWarn ? '#F59E0B' : '#5B4BFF'}
                trailColor="#EEF0F8"
                format={() => <span className={`exam-ring-time ${timerDanger ? 'danger' : ''}`}>{formatClock(timeLeft)}</span>}
              />
              <div className="exam-ring-label">
                <span><ClockCircleOutlined /> Time remaining</span>
                <small>Auto-submits when the timer reaches 00:00</small>
              </div>
            </div>

            <div className="exam-side-progress">
              <div>
                <span>Your progress</span>
                <strong>{answeredCount} of {total} answered</strong>
              </div>
              <Progress percent={total ? Math.round((answeredCount / total) * 100) : 0} showInfo={false} strokeColor="#5B4BFF" trailColor="#EEF0F8" size={['100%', 8]} />
            </div>

            <div className="exam-nav">
              <div className="exam-nav-head">
                <span>Question navigator</span>
                <small>{flaggedCount} flagged</small>
              </div>
              <div className="exam-nav-grid">
                {questions.map((item, index) => (
                  <button
                    key={item.id}
                    type="button"
                    className={`exam-nav-btn ${index === safeCurrent ? 'current' : ''} ${isAnswered(item) ? 'answered' : ''} ${flags.includes(item.id) ? 'flagged' : ''}`}
                    onClick={() => setCurrent(index)}
                    aria-label={`Go to question ${index + 1}`}
                  >
                    {index + 1}
                  </button>
                ))}
              </div>
              <div className="exam-legend">
                <span><i className="legend-dot answered" /> Answered</span>
                <span><i className="legend-dot current" /> Current</span>
                <span><i className="legend-dot flagged" /> Flagged</span>
                <span><i className="legend-dot" /> Unanswered</span>
              </div>
            </div>

            <div className="exam-integrity">
              <SafetyCertificateOutlined />
              <div>
                <strong>Focus mode &amp; teacher controls</strong>
                <span>Tab switches are tracked ({tabSwitches} so far). Answers auto-save to the server; your teacher can extend time or submit for you.</span>
              </div>
            </div>

            <Button type="primary" size="large" block icon={<SendOutlined />} loading={submitting} onClick={() => setConfirmOpen(true)}>
              Submit exam
            </Button>
          </section>

          <section className="surface-card exam-side-card exam-student-card">
            <AvatarBadge user={user} size={38} />
            <div>
              <strong>{user.full_name}</strong>
              <span>{user.student_no || user.email}</span>
            </div>
            <span className="pill pill-indigo">{payload.exam.total_points} total points</span>
          </section>

          <section className="surface-card exam-side-card exam-info-card">
            <h3><FileDoneOutlined /> Before you submit</h3>
            <ul>
              <li>The timer keeps running while you read and answer.</li>
              <li>Unanswered questions score zero.</li>
              <li>Objective questions are auto-graded instantly.</li>
              <li>Short answers are reviewed by your instructor.</li>
              <li>Your teacher can release results only when ready.</li>
            </ul>
          </section>
        </aside>
      </div>

      <Modal
        open={confirmOpen}
        onCancel={() => !submitting && setConfirmOpen(false)}
        title="Submit your exam?"
        width={560}
        footer={[
          <Button key="cancel" size="large" disabled={submitting} onClick={() => setConfirmOpen(false)}>
            Keep working
          </Button>,
          <Button
            key="submit"
            type="primary"
            size="large"
            icon={<SendOutlined />}
            loading={submitting}
            onClick={() => {
              setConfirmOpen(false)
              doSubmit(false)
            }}
          >
            Submit now
          </Button>,
        ]}
      >
        <div className="submit-summary">
          <div className="submit-summary-grid">
            <div><span>Answered</span><strong className="text-success">{answeredCount}</strong></div>
            <div><span>Unanswered</span><strong className={unansweredCount ? 'text-danger' : ''}>{unansweredCount}</strong></div>
            <div><span>Flagged</span><strong>{flaggedCount}</strong></div>
            <div><span>Tab switches</span><strong>{tabSwitches}</strong></div>
          </div>
          {unansweredCount > 0 ? (
            <div className="submit-warning">
              <WarningOutlined />
              <span>You still have <strong>{unansweredCount} unanswered question{unansweredCount === 1 ? '' : 's'}</strong>. Unanswered questions will receive zero points.</span>
            </div>
          ) : (
            <div className="submit-ok">
              <CheckCircleFilled />
              <span>All questions answered — you are ready to submit.</span>
            </div>
          )}
          <p className="submit-note">
            Once submitted, your answers are final and cannot be changed. Your teacher will review short-answer responses.
          </p>
        </div>
      </Modal>
    </div>
  )
}

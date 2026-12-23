import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Alert, Button, Progress } from 'antd'
import {
  ArrowLeftOutlined,
  CheckCircleFilled,
  ClockCircleOutlined,
  CloseCircleFilled,
  FileDoneOutlined,
  InfoCircleOutlined,
  LockOutlined,
  MessageOutlined,
  ReadOutlined,
  SafetyCertificateOutlined,
  TrophyOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import { AttemptStatusPill, Pill, QuestionTypePill } from '../components/StatusTags'
import { ErrorState, LoadingBlock } from '../components/Feedback'
import { formatDateTime, formatScore, gradeLetter, truncate } from '../utils/format'

function toKeys(value) {
  if (!value) return []
  if (Array.isArray(value)) return value
  return String(value).split(',').map((item) => item.trim()).filter(Boolean)
}

function ReviewStatusPill({ answer, reveal }) {
  if (answer.type === 'short_answer') {
    if (!answer.graded) return <Pill tone="amber" dot>Pending review</Pill>
    if (answer.is_correct) return <Pill tone="green"><CheckCircleFilled /> Full marks</Pill>
    if (answer.points_awarded > 0) return <Pill tone="amber"><CheckCircleFilled /> Partial credit</Pill>
    return <Pill tone="red"><CloseCircleFilled /> Needs improvement</Pill>
  }
  if (!reveal) return <Pill tone="slate">Auto-graded</Pill>
  if (answer.is_correct) return <Pill tone="green"><CheckCircleFilled /> Correct</Pill>
  return <Pill tone="red"><CloseCircleFilled /> Incorrect</Pill>
}

export default function AttemptResultPage() {
  const { attemptId } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const [detail, setDetail] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get(`/attempts/${attemptId}`)
      .then((res) => setDetail(res.data))
      .catch((err) => setError(err.message || 'Unable to load this result.'))
      .finally(() => setLoading(false))
  }, [attemptId])

  useEffect(() => {
    load()
  }, [load])

  if (loading && !detail) return <LoadingBlock label="Loading your result..." minHeight={420} />
  if (error && !detail) return <ErrorState message={error} onRetry={load} minHeight={420} />
  if (!detail) return null

  const isStaff = user.role === 'teacher' || user.role === 'admin'
  const isGraded = detail.status === 'graded'
  const passed = isGraded && detail.passed
  const reveal = Boolean(detail.reveal_answers)
  const ringPercent = Math.max(0, Math.min(100, detail.percentage || 0))
  const ringColor = isGraded ? (passed ? '#16A34A' : '#EF4444') : '#F59E0B'
  const backLink = isStaff ? `/app/manage/exams/${detail.exam_id}/attempts` : '/app/results'
  const isWithheld = !isStaff && detail.results_released === false

  if (isWithheld) {
    return (
      <div className="page-stack result-page">
        <div className="detail-back-row">
          <Link to={backLink} className="back-link"><ArrowLeftOutlined /> My Results</Link>
          <span className="muted">/</span>
          <span className="muted">{detail.course?.code} · {truncate(detail.exam_title, 40)}</span>
        </div>

        <section className="surface-card result-locked-hero">
          <div className="result-lock-badge"><LockOutlined /></div>
          <div className="result-locked-copy">
            <div className="exam-center-tags">
              <AttemptStatusPill status={detail.status} />
              <Pill tone="amber" dot>Results withheld by teacher</Pill>
              <span className="tag-soft">{detail.course?.code}</span>
              <span className="muted">{detail.course?.title}</span>
            </div>
            <h1>{detail.exam_title}</h1>
            <div className="result-hero-meta">
              <span>Submitted {formatDateTime(detail.submitted_at)}</span>
              {detail.graded_at ? <span>· Grading completed {formatDateTime(detail.graded_at)}</span> : null}
              <span>· Pass mark {detail.pass_score}%</span>
            </div>
            <p className="result-hero-note">
              Your submission has been recorded safely, but your teacher has not released the results for this exam yet.
              As soon as your instructor releases them, your score, answer review and feedback will appear here.
            </p>
          </div>
          <div className="result-hero-actions">
            <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/app/results')}>Back to results</Button>
            <Button type="primary" icon={<FileDoneOutlined />} onClick={() => navigate('/app/exams')}>Exam center</Button>
          </div>
        </section>

        <div className="result-lock-info-grid">
          <div className="surface-card result-lock-info">
            <CheckCircleFilled />
            <strong>Submission received</strong>
            <span>{detail.answered_count || 0} answers saved · {formatDateTime(detail.submitted_at)}</span>
          </div>
          <div className="surface-card result-lock-info">
            <ClockCircleOutlined />
            <strong>Teacher-controlled release</strong>
            <span>Your instructor decides when the class can view scores and correct answers.</span>
          </div>
          <div className="surface-card result-lock-info">
            <SafetyCertificateOutlined />
            <strong>Integrity record</strong>
            <span>{detail.tab_switch_count || 0} tab switch{detail.tab_switch_count === 1 ? '' : 'es'} recorded with this attempt.</span>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="page-stack result-page">
      <div className="detail-back-row">
        <Link to={backLink} className="back-link"><ArrowLeftOutlined /> {isStaff ? 'Attempts & grading' : 'My Results'}</Link>
        <span className="muted">/</span>
        <span className="muted">{detail.course?.code} · {truncate(detail.exam_title, 40)}</span>
      </div>

      <section className="surface-card result-hero">
        <div className="result-hero-main">
          <div className="result-ring">
            <Progress
              type="circle"
              percent={ringPercent}
              size={154}
              strokeWidth={9}
              strokeColor={ringColor}
              trailColor="#EEF0F8"
              format={() => (
                <span className="result-ring-value">
                  {formatScore(detail.percentage)}
                  <small>%</small>
                </span>
              )}
            />
            <span className="result-ring-caption">
              {isGraded ? `${formatScore(detail.score)} / ${detail.total_points} points` : `Objective: ${formatScore(detail.score)} / ${detail.total_points} pts`}
            </span>
          </div>
          <div className="result-hero-copy">
            <div className="exam-center-tags">
              <AttemptStatusPill status={detail.status} />
              {isGraded ? (
                <Pill tone={passed ? 'green' : 'red'} dot>{passed ? 'Passed' : 'Not passed'}</Pill>
              ) : (
                <Pill tone="amber" dot>Awaiting manual grading</Pill>
              )}
              <span className="tag-soft">{detail.course?.code}</span>
              <span className="muted">{detail.course?.title}</span>
            </div>
            <h1>{detail.exam_title}</h1>
            <div className="result-hero-meta">
              <span>Submitted {formatDateTime(detail.submitted_at)}</span>
              {detail.graded_at ? <span>· Graded {formatDateTime(detail.graded_at)}</span> : null}
              {isStaff ? <span>· Student: <strong>{detail.student?.full_name}</strong></span> : null}
              <span>· Pass mark {detail.pass_score}%</span>
            </div>
            {isGraded && !passed ? (
              <p className="result-hero-note">
                You scored {formatScore(detail.percentage)}% and the pass mark is {detail.pass_score}%. Review the feedback below and talk to your instructor for extra support.
              </p>
            ) : isGraded ? (
              <p className="result-hero-note">
                Great work — you passed this exam with a grade of {gradeLetter(detail.percentage)} ({formatScore(detail.percentage)}%).
              </p>
            ) : (
              <p className="result-hero-note">
                Objective questions have been auto-graded. Your instructor will review the short-answer responses and finalize your score.
              </p>
            )}
          </div>
        </div>
        <div className="result-hero-actions">
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate(backLink)}>
            {isStaff ? 'Back to attempts' : 'Back to results'}
          </Button>
          {!isStaff ? (
            <Button type="primary" icon={<FileDoneOutlined />} onClick={() => navigate('/app/exams')}>
              Exam center
            </Button>
          ) : null}
        </div>
      </section>

      {!isGraded ? (
        <Alert
          type="warning"
          showIcon
          icon={<ClockCircleOutlined />}
          message="Short answers are still being reviewed"
          description="Your objective score is final, but short-answer points (and teacher feedback) have not been added yet. Check back after your instructor finalizes the grading."
          style={{ borderRadius: 14 }}
        />
      ) : null}
      {!reveal ? (
        <Alert
          type="info"
          showIcon
          icon={<InfoCircleOutlined />}
          message="Correct answers are hidden for this exam"
          description="Your instructor chose to hide the answer key. You can still review your own answers, points and teacher feedback below."
          style={{ borderRadius: 14 }}
        />
      ) : null}

      <section className="result-stat-grid">
        <div className="result-stat">
          <span>Total score</span>
          <strong>{formatScore(detail.score)} <small>/ {detail.total_points}</small></strong>
          <em>{isGraded ? `${formatScore(detail.percentage)}%` : 'Pending final grade'}</em>
        </div>
        <div className="result-stat">
          <span>Objective questions</span>
          <strong>{formatScore(detail.objective_score)} <small>pts</small></strong>
          <em>Auto-graded instantly</em>
        </div>
        <div className="result-stat">
          <span>Short answers</span>
          <strong>{formatScore(detail.subjective_score)} <small>pts</small></strong>
          <em>{isGraded ? 'Reviewed by instructor' : 'Awaiting instructor review'}</em>
        </div>
        <div className="result-stat">
          <span>Letter grade</span>
          <strong>{isGraded ? gradeLetter(detail.percentage) : '—'}</strong>
          <em>{isGraded ? (passed ? 'Passed' : 'Below pass mark') : `Pass at ${detail.pass_score}%`}</em>
        </div>
        <div className="result-stat">
          <span>Focus mode</span>
          <strong>{detail.tab_switch_count} <small>tab switch{detail.tab_switch_count === 1 ? '' : 'es'}</small></strong>
          <em>{detail.tab_switch_count ? 'Recorded for integrity' : 'No tab switches recorded'}</em>
        </div>
      </section>

      <div className="section-row review-heading">
        <div>
          <h2>Question-by-question review <span className="count-chip">{detail.answers.length}</span></h2>
          <p>Compare your answers, the correct answers and your instructor&apos;s feedback.</p>
        </div>
      </div>

      <div className="review-list">
        {detail.answers.map((answer, index) => {
          const studentKeys = toKeys(answer.student_answer)
          const correctKeys = toKeys(answer.correct_answer)
          const isShort = answer.type === 'short_answer'
          const isChoice = answer.type === 'single_choice' || answer.type === 'multiple_choice'
          const hasAnswer = answer.student_answer !== null && answer.student_answer !== undefined && answer.student_answer !== ''
          return (
            <article
              key={answer.question_id}
              className={`surface-card review-card ${
                isShort ? (answer.graded ? 'review-short-graded' : 'review-pending') : (reveal && answer.is_correct === false ? 'review-wrong' : '')
              }`}
            >
              <div className="review-card-head">
                <div className="review-card-title">
                  <span className="builder-q-num">{index + 1}</span>
                  <QuestionTypePill type={answer.type} />
                  <span className="pill pill-slate">{formatScore(answer.points_awarded)} / {answer.points} pts</span>
                </div>
                <ReviewStatusPill answer={answer} reveal={reveal} />
              </div>

              <p className="review-stem">{answer.stem}</p>

              {isChoice ? (
                <div className="review-options">
                  {answer.options.map((option) => {
                    const picked = studentKeys.includes(option.key)
                    const isCorrectKey = reveal && correctKeys.includes(option.key)
                    let cls = ''
                    if (picked && isCorrectKey) cls = 'correct-picked'
                    else if (isCorrectKey) cls = 'correct-only'
                    else if (picked) cls = reveal ? 'wrong-picked' : 'picked-only'
                    return (
                      <div key={option.key} className={`review-option ${cls}`}>
                        <span className="builder-option-key">{option.key}</span>
                        <span className="review-option-text">{option.text}</span>
                        <span className="review-option-tags">
                          {picked ? <span className="mini-tag mini-tag-blue">Your answer</span> : null}
                          {isCorrectKey ? <span className="mini-tag mini-tag-green">Correct answer</span> : null}
                        </span>
                      </div>
                    )
                  })}
                </div>
              ) : null}

              {answer.type === 'true_false' ? (
                <div className="review-bool-row">
                  <div className={`review-bool ${reveal && answer.is_correct === false ? 'wrong' : reveal && answer.is_correct ? 'correct' : ''}`}>
                    <span>Your answer</span>
                    <strong>{!hasAnswer ? 'No answer' : answer.student_answer === 'true' ? 'True' : 'False'}</strong>
                  </div>
                  {reveal ? (
                    <div className={`review-bool ${answer.is_correct ? 'correct' : ''}`}>
                      <span>Correct answer</span>
                      <strong>{answer.correct_answer === 'true' ? 'True' : 'False'}</strong>
                    </div>
                  ) : null}
                </div>
              ) : null}

              {isShort ? (
                <div className="review-short-grid">
                  <div className="review-short-block">
                    <span className="grade-label"><MessageOutlined /> Your response</span>
                    <div className={`review-short-text ${!hasAnswer ? 'empty' : ''}`}>
                      {hasAnswer ? answer.student_answer : 'You did not submit an answer for this question.'}
                    </div>
                  </div>
                  {reveal && answer.correct_answer ? (
                    <div className="review-short-block">
                      <span className="grade-label"><ReadOutlined /> Model answer</span>
                      <div className="review-short-text model">{answer.correct_answer}</div>
                    </div>
                  ) : null}
                  {answer.graded && answer.teacher_feedback ? (
                    <div className="review-feedback">
                      <span className="grade-label"><TrophyOutlined /> Instructor feedback</span>
                      <p>{answer.teacher_feedback}</p>
                    </div>
                  ) : null}
                  {!answer.graded ? (
                    <div className="review-pending-note">
                      <ClockCircleOutlined /> This response is waiting for your instructor to award points and leave feedback.
                    </div>
                  ) : null}
                </div>
              ) : null}

              {reveal && answer.explanation ? (
                <div className="review-explanation">
                  <strong>Explanation:</strong> {answer.explanation}
                </div>
              ) : null}

              {!reveal && !isShort ? (
                <div className="review-hidden-note">
                  <SafetyCertificateOutlined /> {answer.is_correct === null ? `You earned ${formatScore(answer.points_awarded)} of ${answer.points} points on this question. The answer key is hidden by your instructor.` : ''}
                </div>
              ) : null}
            </article>
          )
        })}
      </div>

      <div className="result-footer-actions">
        <Button size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate(backLink)}>
          {isStaff ? 'Back to attempts' : 'Back to my results'}
        </Button>
        {!isStaff ? (
          <Button size="large" type="primary" icon={<FileDoneOutlined />} onClick={() => navigate('/app/exams')}>
            Go to Exam Center
          </Button>
        ) : null}
      </div>
    </div>
  )
}

import {
  ATTEMPT_STATUS_LABELS,
  COURSE_STATUS_LABELS,
  DIFFICULTY_LABELS,
  EXAM_PHASE_LABELS,
  EXAM_STATUS_LABELS,
  LIVE_STATUS_LABELS,
  QUESTION_TYPE_LABELS,
  ROLE_LABELS,
} from '../utils/format'

export function Pill({ tone = 'slate', children, dot = false, pulse = false, className = '' }) {
  return (
    <span className={`pill pill-${tone} ${className}`}>
      {dot ? <span className={`pill-dot ${pulse ? 'pill-dot-pulse' : ''}`} /> : null}
      {children}
    </span>
  )
}

export function RolePill({ role }) {
  const tone = { student: 'indigo', teacher: 'teal', admin: 'amber' }[role] || 'slate'
  return <Pill tone={tone}>{ROLE_LABELS[role] || role}</Pill>
}

export function CourseStatusPill({ status }) {
  const tone = { draft: 'slate', published: 'green', archived: 'amber' }[status] || 'slate'
  return <Pill tone={tone} dot>{COURSE_STATUS_LABELS[status] || status}</Pill>
}

export function ExamStatusPill({ status }) {
  const tone = { draft: 'slate', published: 'indigo', closed: 'rose' }[status] || 'slate'
  return <Pill tone={tone} dot>{EXAM_STATUS_LABELS[status] || status}</Pill>
}

export function PhasePill({ phase }) {
  const tone = { active: 'green', upcoming: 'amber', ended: 'slate' }[phase] || 'slate'
  return (
    <Pill tone={tone} dot pulse={phase === 'active'}>
      {EXAM_PHASE_LABELS[phase] || phase}
    </Pill>
  )
}

export function LiveStatusPill({ status }) {
  const tone = { live: 'red', scheduled: 'amber', ended: 'slate' }[status] || 'slate'
  return (
    <Pill tone={tone} dot pulse={status === 'live'}>
      {status === 'live' ? 'LIVE' : LIVE_STATUS_LABELS[status] || status}
    </Pill>
  )
}

export function AttemptStatusPill({ status }) {
  const tone = { in_progress: 'amber', submitted: 'blue', graded: 'green' }[status] || 'slate'
  return <Pill tone={tone} dot>{ATTEMPT_STATUS_LABELS[status] || status}</Pill>
}

export function DifficultyPill({ difficulty }) {
  const tone = { easy: 'green', medium: 'amber', hard: 'rose' }[difficulty] || 'slate'
  return <Pill tone={tone}>{DIFFICULTY_LABELS[difficulty] || difficulty}</Pill>
}

export function QuestionTypePill({ type }) {
  const tone = {
    single_choice: 'indigo',
    multiple_choice: 'violet',
    true_false: 'teal',
    short_answer: 'amber',
  }[type] || 'slate'
  return <Pill tone={tone}>{QUESTION_TYPE_LABELS[type] || type}</Pill>
}

export function UserStatusPill({ status }) {
  return (
    <Pill tone={status === 'active' ? 'green' : 'red'} dot>
      {status === 'active' ? 'Active' : 'Blocked'}
    </Pill>
  )
}

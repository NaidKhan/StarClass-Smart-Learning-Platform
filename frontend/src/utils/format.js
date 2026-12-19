import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import isSameOrBefore from 'dayjs/plugin/isSameOrBefore'

dayjs.extend(relativeTime)
dayjs.extend(isSameOrBefore)

export const DATE_TIME_FORMAT = 'MMM D, YYYY · h:mm A'

export const COVER_GRADIENTS = {
  indigo: 'linear-gradient(135deg, #4F46E5 0%, #7C3AED 55%, #A78BFA 100%)',
  violet: 'linear-gradient(135deg, #7C3AED 0%, #C026D3 55%, #F0ABFC 100%)',
  teal: 'linear-gradient(135deg, #0F766E 0%, #0D9488 50%, #5EEAD4 100%)',
  amber: 'linear-gradient(135deg, #B45309 0%, #D97706 50%, #FCD34D 100%)',
  rose: 'linear-gradient(135deg, #BE123C 0%, #E11D48 55%, #FDA4AF 100%)',
  blue: 'linear-gradient(135deg, #1D4ED8 0%, #2563EB 55%, #93C5FD 100%)',
  emerald: 'linear-gradient(135deg, #047857 0%, #059669 55%, #6EE7B7 100%)',
  slate: 'linear-gradient(135deg, #334155 0%, #475569 55%, #94A3B8 100%)',
}

export const AVATAR_COLORS = ['indigo', 'violet', 'teal', 'amber', 'rose', 'blue', 'emerald', 'slate']

export const ROLE_LABELS = { student: 'Student', teacher: 'Teacher', admin: 'Administrator' }

export const QUESTION_TYPE_LABELS = {
  single_choice: 'Single Choice',
  multiple_choice: 'Multiple Choice',
  true_false: 'True / False',
  short_answer: 'Short Answer',
}

export const DIFFICULTY_LABELS = { easy: 'Easy', medium: 'Medium', hard: 'Hard' }

export const COURSE_STATUS_LABELS = { draft: 'Draft', published: 'Published', archived: 'Archived' }

export const EXAM_STATUS_LABELS = { draft: 'Draft', published: 'Published', closed: 'Closed' }

export const LIVE_STATUS_LABELS = { scheduled: 'Scheduled', live: 'Live now', ended: 'Ended' }

export const EXAM_PHASE_LABELS = { active: 'Open now', upcoming: 'Upcoming', ended: 'Ended' }

export const ATTEMPT_STATUS_LABELS = {
  in_progress: 'In progress',
  submitted: 'Pending review',
  graded: 'Graded',
}

export const CATEGORY_ICONS = {
  'Computer Science': 'code',
  'Data Science': 'chart',
  Mathematics: 'function',
  Language: 'language',
  Business: 'business',
  Engineering: 'tool',
  General: 'book',
}

export function formatDateTime(value) {
  if (!value) return '—'
  return dayjs(value).format(DATE_TIME_FORMAT)
}

export function formatDate(value) {
  if (!value) return '—'
  return dayjs(value).format('MMM D, YYYY')
}

export function formatShortDateTime(value) {
  if (!value) return '—'
  return dayjs(value).format('MMM D · h:mm A')
}

export function formatTime(value) {
  if (!value) return '—'
  return dayjs(value).format('h:mm A')
}

export function fromNow(value) {
  if (!value) return ''
  return dayjs(value).fromNow()
}

export function formatMinutes(minutes) {
  const value = Number(minutes || 0)
  if (value < 60) return `${value} min`
  const hours = Math.floor(value / 60)
  const rest = value % 60
  return rest ? `${hours}h ${rest}m` : `${hours}h`
}

export function formatNumber(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '0'
  return new Intl.NumberFormat('en-US').format(Number(value))
}

export function formatScore(value) {
  const number = Number(value || 0)
  return Number.isInteger(number) ? String(number) : number.toFixed(1)
}

export function formatPercent(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  const number = Number(value)
  return `${Number.isInteger(number) ? number : number.toFixed(1)}%`
}

export function getInitials(name = '') {
  const parts = String(name).trim().split(/\s+/).filter(Boolean)
  if (!parts.length) return '?'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase()
}

export function gradeLetter(percentage) {
  const p = Number(percentage || 0)
  if (p >= 90) return 'A'
  if (p >= 80) return 'B'
  if (p >= 70) return 'C'
  if (p >= 60) return 'D'
  return 'F'
}

export function truncate(text = '', max = 120) {
  const value = String(text)
  return value.length > max ? `${value.slice(0, max).trimEnd()}…` : value
}

export function humanize(value = '') {
  return String(value)
    .replace(/[._]/g, ' ')
    .replace(/\b\w/g, (char) => char.toUpperCase())
}

export { dayjs }

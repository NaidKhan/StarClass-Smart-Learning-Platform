import {
  BookOutlined,
  CodeOutlined,
  FunctionOutlined,
  LineChartOutlined,
  ShopOutlined,
  ToolOutlined,
  TranslationOutlined,
  CloudOutlined,
  ReadOutlined,
} from '@ant-design/icons'
import { COVER_GRADIENTS, COURSE_STATUS_LABELS } from '../utils/format'

const ICONS = {
  'Computer Science': <CodeOutlined />,
  'Data Science': <LineChartOutlined />,
  Mathematics: <FunctionOutlined />,
  Language: <TranslationOutlined />,
  Business: <ShopOutlined />,
  Engineering: <ToolOutlined />,
  General: <BookOutlined />,
}

export default function CourseCover({ course, height = 164, compact = false, showStatus = false }) {
  const color = course?.cover_color || 'indigo'
  const category = course?.category || 'General'
  return (
    <div
      className={`course-cover ${compact ? 'course-cover-compact' : ''}`}
      style={{
        height,
        background: COVER_GRADIENTS[color] || COVER_GRADIENTS.indigo,
      }}
    >
      <span className="cover-orb cover-orb-one" />
      <span className="cover-orb cover-orb-two" />
      <span className="cover-dots" />
      <div className="cover-top">
        <span className="cover-category">{category}</span>
        {showStatus && course?.status ? (
          <span className="cover-status">{COURSE_STATUS_LABELS[course.status] || course.status}</span>
        ) : null}
      </div>
      <div className="cover-icon">{ICONS[category] || <ReadOutlined />}</div>
      <div className="cover-bottom">
        <span className="cover-code">{course?.code || 'COURSE'}</span>
      </div>
    </div>
  )
}

export function CourseCoverMini({ course }) {
  const color = course?.cover_color || 'indigo'
  return (
    <span
      className="course-cover-mini"
      style={{ background: COVER_GRADIENTS[color] || COVER_GRADIENTS.indigo }}
    >
      {ICONS[course?.category] || <ReadOutlined />}
    </span>
  )
}

export { ICONS as CATEGORY_ICON_MAP, CloudOutlined }

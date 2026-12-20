import { Button, Skeleton, Spin } from 'antd'
import { InboxOutlined, ReloadOutlined } from '@ant-design/icons'

export function LoadingBlock({ label = 'Loading...', minHeight = 300 }) {
  return (
    <div className="loading-block" style={{ minHeight }}>
      <Spin size="large" />
      <span>{label}</span>
    </div>
  )
}

export function CardSkeletonGrid({ count = 6 }) {
  return (
    <div className="course-grid">
      {Array.from({ length: count }).map((_, index) => (
        <div className="surface-card course-card-skeleton" key={index}>
          <Skeleton.Image active style={{ width: '100%', height: 160 }} />
          <div style={{ padding: 18 }}>
            <Skeleton active paragraph={{ rows: 3 }} title={{ width: '70%' }} />
          </div>
        </div>
      ))}
    </div>
  )
}

export function ErrorState({ message = 'We could not load this data.', onRetry, minHeight = 260 }) {
  return (
    <div className="empty-state" style={{ minHeight }}>
      <div className="empty-state-icon empty-state-icon-error">
        <ReloadOutlined />
      </div>
      <h3>Something went wrong</h3>
      <p>{message}</p>
      {onRetry ? (
        <Button type="primary" onClick={onRetry} icon={<ReloadOutlined />}>
          Try again
        </Button>
      ) : null}
    </div>
  )
}

export function EmptyState({ icon, title = 'Nothing here yet', description, action, minHeight = 240 }) {
  return (
    <div className="empty-state" style={{ minHeight }}>
      <div className="empty-state-icon">{icon || <InboxOutlined />}</div>
      <h3>{title}</h3>
      {description ? <p>{description}</p> : null}
      {action ? <div className="empty-state-action">{action}</div> : null}
    </div>
  )
}

export default EmptyState

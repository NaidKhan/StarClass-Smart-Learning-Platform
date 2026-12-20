import { Skeleton } from 'antd'

export default function StatCard({ icon, label, value, hint, tone = 'indigo', loading = false }) {
  return (
    <div className={`stat-card stat-card-${tone}`}>
      <div className={`stat-icon stat-tone-${tone}`}>{icon}</div>
      <div className="stat-body">
        <div className="stat-label">{label}</div>
        {loading ? (
          <Skeleton.Input active size="small" style={{ width: 76, height: 28, marginTop: 4 }} />
        ) : (
          <div className="stat-value">{value}</div>
        )}
        {hint ? <div className="stat-hint">{hint}</div> : null}
      </div>
    </div>
  )
}

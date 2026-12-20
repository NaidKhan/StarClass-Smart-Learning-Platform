import { Navigate, useLocation } from 'react-router-dom'
import { Spin } from 'antd'
import { useAuth } from '../context/AuthContext'
import Brand from './Brand'

export default function ProtectedRoute({ roles, children }) {
  const { user, initializing, isAuthenticated } = useAuth()
  const location = useLocation()

  if (initializing) {
    return (
      <div className="app-boot">
        <Brand />
        <Spin size="large" />
        <span>Restoring your workspace…</span>
      </div>
    )
  }
  if (!isAuthenticated) {
    const next = encodeURIComponent(`${location.pathname}${location.search}`)
    return <Navigate to={`/login?next=${next}`} replace />
  }
  if (roles && !roles.includes(user.role)) {
    return <Navigate to="/app/forbidden" replace />
  }
  return children
}

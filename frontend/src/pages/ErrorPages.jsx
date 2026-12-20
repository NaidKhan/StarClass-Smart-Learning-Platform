import { Link, useNavigate } from 'react-router-dom'
import { Button } from 'antd'
import { ArrowLeftOutlined, CompassOutlined, LockOutlined } from '@ant-design/icons'
import { useAuth } from '../context/AuthContext'
import Brand from '../components/Brand'

export function ForbiddenPage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  return (
    <div className="error-page">
      <div className="error-illustration error-illustration-403">
        <LockOutlined />
        <span>403</span>
      </div>
      <span className="page-eyebrow">Access restricted</span>
      <h1>You don’t have permission to open this page</h1>
      <p>
        This area is reserved for a different role. Your account is signed in as{' '}
        <strong>{user ? user.full_name : 'a guest'}</strong>
        {user ? ` (${user.role})` : ''}. Use the navigation to continue with the tools available to you.
      </p>
      <div className="error-actions">
        <Button type="primary" size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate('/app/dashboard')}>
          Back to my dashboard
        </Button>
        <Link to="/" className="btn btn-outline">Go to homepage</Link>
      </div>
    </div>
  )
}

export function NotFoundPage({ inside = false }) {
  const navigate = useNavigate()
  const { user } = useAuth()
  const content = (
    <div className="error-page">
      <div className="error-illustration error-illustration-404">
        <CompassOutlined />
        <span>404</span>
      </div>
      <span className="page-eyebrow">Page not found</span>
      <h1>We couldn’t find the page you were looking for</h1>
      <p>The link may have changed, or the page may have been removed. Let’s get you back to familiar ground.</p>
      <div className="error-actions">
        {user ? (
          <Button type="primary" size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate('/app/dashboard')}>
            Back to dashboard
          </Button>
        ) : (
          <Button type="primary" size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate('/')}>
            Back to homepage
          </Button>
        )}
        <Button size="large" onClick={() => navigate(-1)}>Go back</Button>
      </div>
    </div>
  )
  if (inside) return content
  return (
    <div className="error-standalone">
      <div className="error-standalone-top"><Brand /></div>
      {content}
    </div>
  )
}

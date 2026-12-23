import { useEffect, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Alert, Button, Form, Input } from 'antd'
import {
  ArrowRightOutlined,
  LockOutlined,
  MailOutlined,
  SafetyCertificateOutlined,
  TeamOutlined,
  ReadOutlined,
  CheckOutlined,
} from '@ant-design/icons'
import { useAuth } from '../context/AuthContext'
import AuthShell from '../components/AuthShell'
import { toast } from '../utils/feedback'

const DEMO_ACCOUNTS = {
  student: { role: 'Student', email: 'student@starclass.edu', password: 'Student@123', icon: <ReadOutlined />, tone: 'indigo' },
  teacher: { role: 'Teacher', email: 'teacher@starclass.edu', password: 'Teacher@123', icon: <TeamOutlined />, tone: 'teal' },
  alex: { role: 'New Teacher · Alex', email: 'alex.morgan@starclass.edu', password: 'Teacher@123', icon: <TeamOutlined />, tone: 'blue' },
  admin: { role: 'Administrator', email: 'admin@starclass.edu', password: 'Admin@12345', icon: <SafetyCertificateOutlined />, tone: 'amber' },
}

export default function LoginPage() {
  const [form] = Form.useForm()
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { login, user } = useAuth()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [selectedDemo, setSelectedDemo] = useState('')

  const demoParam = searchParams.get('demo')
  const expired = searchParams.get('expired')
  const next = searchParams.get('next') || '/app/dashboard'

  useEffect(() => {
    if (user) navigate(next, { replace: true })
  }, [user, next, navigate])

  useEffect(() => {
    if (demoParam && DEMO_ACCOUNTS[demoParam]) {
      const demo = DEMO_ACCOUNTS[demoParam]
      form.setFieldsValue({ email: demo.email, password: demo.password })
      setSelectedDemo(demoParam)
      setError('')
    }
  }, [demoParam, form])

  const applyDemo = (key) => {
    const demo = DEMO_ACCOUNTS[key]
    form.setFieldsValue({ email: demo.email, password: demo.password })
    setSelectedDemo(key)
    setError('')
  }

  const onFinish = async (values) => {
    setLoading(true)
    setError('')
    try {
      const loggedIn = await login({ email: values.email.trim(), password: values.password })
      toast.success(`Welcome back, ${loggedIn.full_name.split(' ')[0]}!`)
      navigate(next, { replace: true })
    } catch (err) {
      setError(err.message || 'Unable to sign in. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell variant="login">
      <div className="auth-card-head">
        <span className="auth-eyebrow">Sign in to StarClass</span>
        <h2>Welcome back 👋</h2>
        <p>Enter your account details to open your workspace.</p>
      </div>

      {expired ? (
        <Alert
          type="warning"
          showIcon
          message="Your session has expired. Please sign in again to continue."
          style={{ marginBottom: 18, borderRadius: 12 }}
        />
      ) : null}

      {error ? (
        <Alert
          type="error"
          showIcon
          message={error}
          style={{ marginBottom: 18, borderRadius: 12 }}
          closable
          onClose={() => setError('')}
        />
      ) : null}

      {selectedDemo ? (
        <Alert
          type="info"
          showIcon
          message={`${DEMO_ACCOUNTS[selectedDemo].role} demo account pre-filled — click “Sign in” to continue.`}
          style={{ marginBottom: 18, borderRadius: 12 }}
        />
      ) : null}

      <Form form={form} layout="vertical" onFinish={onFinish} requiredMark={false} size="large" autoComplete="on">
        <Form.Item
          label="Email address"
          name="email"
          rules={[
            { required: true, message: 'Please enter your email address.' },
            { type: 'email', message: 'Please enter a valid email address.' },
          ]}
        >
          <Input prefix={<MailOutlined />} placeholder="you@starclass.edu" autoComplete="email" />
        </Form.Item>
        <Form.Item
          label="Password"
          name="password"
          rules={[{ required: true, message: 'Please enter your password.' }]}
        >
          <Input.Password prefix={<LockOutlined />} placeholder="Enter your password" autoComplete="current-password" />
        </Form.Item>

        <Button
          type="primary"
          htmlType="submit"
          loading={loading}
          block
          className="btn-auth-submit"
          icon={!loading ? <ArrowRightOutlined /> : null}
          iconPosition="end"
        >
          {loading ? 'Signing in…' : 'Sign in'}
        </Button>
      </Form>

      <div className="auth-switch">
        New to StarClass? <Link to="/register">Create an account</Link>
      </div>

      <div className="demo-box">
        <div className="demo-box-head">
          <span>Try a demo account</span>
          <small>Click to fill the form</small>
        </div>
        <div className="demo-grid">
          {Object.entries(DEMO_ACCOUNTS).map(([key, demo]) => (
            <button
              key={key}
              type="button"
              className={`demo-account demo-${demo.tone} ${selectedDemo === key ? 'selected' : ''}`}
              onClick={() => applyDemo(key)}
            >
              <span className="demo-icon">{demo.icon}</span>
              <span className="demo-copy">
                <strong>{demo.role}</strong>
                <small>{demo.email}</small>
              </span>
              <span className="demo-use">{selectedDemo === key ? <CheckOutlined /> : 'Use'}</span>
            </button>
          ))}
        </div>
        <p className="demo-passwords">
          Passwords: <code>Student@123</code> · <code>Teacher@123</code> · <code>Admin@12345</code>
        </p>
      </div>
    </AuthShell>
  )
}

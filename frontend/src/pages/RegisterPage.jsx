import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Alert, Button, Form, Input } from 'antd'
import {
  ArrowRightOutlined,
  IdcardOutlined,
  LockOutlined,
  MailOutlined,
  ReadOutlined,
  SafetyCertificateOutlined,
  TeamOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { useAuth } from '../context/AuthContext'
import AuthShell from '../components/AuthShell'
import { toast } from '../utils/feedback'

export default function RegisterPage() {
  const [form] = Form.useForm()
  const navigate = useNavigate()
  const { register, user } = useAuth()
  const [role, setRole] = useState('student')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (user) navigate('/app/dashboard', { replace: true })
  }, [user, navigate])

  const onFinish = async (values) => {
    setLoading(true)
    setError('')
    try {
      const payload = {
        full_name: values.full_name.trim(),
        email: values.email.trim(),
        password: values.password,
        role,
      }
      if (role === 'student' && values.student_no?.trim()) payload.student_no = values.student_no.trim()
      const newUser = await register(payload)
      toast.success(`Welcome to StarClass, ${newUser.full_name.split(' ')[0]}!`)
      navigate('/app/dashboard', { replace: true })
    } catch (err) {
      setError(err.message || 'Unable to create your account. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell variant="register">
      <div className="auth-card-head">
        <span className="auth-eyebrow">Create your account</span>
        <h2>Join StarClass ✨</h2>
        <p>Choose your role and fill in your details to get started.</p>
      </div>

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

      <div className="role-picker" role="radiogroup" aria-label="Account type">
        <button
          type="button"
          className={`role-pick ${role === 'student' ? 'selected' : ''}`}
          onClick={() => setRole('student')}
          aria-pressed={role === 'student'}
        >
          <span className="role-pick-icon"><ReadOutlined /></span>
          <span>
            <strong>Student</strong>
            <small>Enroll in courses, take exams and join live classes</small>
          </span>
          <span className="role-pick-radio" />
        </button>
        <button
          type="button"
          className={`role-pick ${role === 'teacher' ? 'selected' : ''}`}
          onClick={() => setRole('teacher')}
          aria-pressed={role === 'teacher'}
        >
          <span className="role-pick-icon"><TeamOutlined /></span>
          <span>
            <strong>Teacher</strong>
            <small>Create courses, build exams and host live sessions</small>
          </span>
          <span className="role-pick-radio" />
        </button>
      </div>

      <Form form={form} layout="vertical" onFinish={onFinish} requiredMark={false} size="large">
        <Form.Item
          label="Full name"
          name="full_name"
          rules={[
            { required: true, message: 'Please enter your full name.' },
            { min: 2, max: 80, message: 'Name must be between 2 and 80 characters.' },
          ]}
        >
          <Input prefix={<UserOutlined />} placeholder="e.g. Elena Petrova" autoComplete="name" />
        </Form.Item>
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
        {role === 'student' ? (
          <Form.Item
            label="Student number (optional)"
            name="student_no"
            rules={[{ max: 40, message: 'Student number must be at most 40 characters.' }]}
          >
            <Input prefix={<IdcardOutlined />} placeholder="e.g. SC2026001" />
          </Form.Item>
        ) : null}
        <div className="form-row-2">
          <Form.Item
            label="Password"
            name="password"
            rules={[
              { required: true, message: 'Please create a password.' },
              { min: 8, message: 'Use at least 8 characters.' },
            ]}
            hasFeedback
          >
            <Input.Password prefix={<LockOutlined />} placeholder="Min. 8 characters" autoComplete="new-password" />
          </Form.Item>
          <Form.Item
            label="Confirm password"
            name="confirm"
            dependencies={['password']}
            hasFeedback
            rules={[
              { required: true, message: 'Please confirm your password.' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) return Promise.resolve()
                  return Promise.reject(new Error('Passwords do not match.'))
                },
              }),
            ]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="Repeat password" autoComplete="new-password" />
          </Form.Item>
        </div>

        <Button
          type="primary"
          htmlType="submit"
          loading={loading}
          block
          className="btn-auth-submit"
          icon={!loading ? <ArrowRightOutlined /> : null}
          iconPosition="end"
        >
          {loading ? 'Creating account…' : `Create ${role} account`}
        </Button>
      </Form>

      <div className="auth-switch">
        Already have an account? <Link to="/login">Sign in</Link>
      </div>

      <div className="register-note">
        <SafetyCertificateOutlined />
        <span>
          Administrator accounts are created only by an existing administrator. Your password is protected with
          bcrypt hashing.
        </span>
      </div>
    </AuthShell>
  )
}

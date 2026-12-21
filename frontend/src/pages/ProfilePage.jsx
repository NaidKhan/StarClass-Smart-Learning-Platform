import { useState } from 'react'
import { Alert, Button, Form, Input } from 'antd'
import {
  CheckOutlined,
  IdcardOutlined,
  LockOutlined,
  MailOutlined,
  SafetyCertificateOutlined,
  UserOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import AvatarBadge from '../components/AvatarBadge'
import { RolePill, UserStatusPill } from '../components/StatusTags'
import { toast } from '../utils/feedback'
import { AVATAR_COLORS, formatDate } from '../utils/format'

export default function ProfilePage() {
  const { user, updateUser } = useAuth()
  const [profileForm] = Form.useForm()
  const [passwordForm] = Form.useForm()
  const [savingProfile, setSavingProfile] = useState(false)
  const [savingPassword, setSavingPassword] = useState(false)
  const [profileError, setProfileError] = useState('')
  const [passwordError, setPasswordError] = useState('')

  const saveProfile = async (values) => {
    setSavingProfile(true)
    setProfileError('')
    try {
      const payload = {
        full_name: values.full_name.trim(),
        bio: values.bio?.trim() || '',
        avatar_color: values.avatar_color || user.avatar_color,
      }
      if (user.role === 'student') payload.student_no = values.student_no?.trim() || ''
      const res = await api.put('/auth/profile', payload)
      updateUser(res.data)
      toast.success('Profile updated successfully.')
    } catch (err) {
      setProfileError(err.message || 'Unable to update your profile.')
    } finally {
      setSavingProfile(false)
    }
  }

  const savePassword = async (values) => {
    setSavingPassword(true)
    setPasswordError('')
    try {
      await api.put('/auth/password', {
        current_password: values.current_password,
        new_password: values.new_password,
      })
      passwordForm.resetFields()
      toast.success('Password changed successfully. Use your new password next time you sign in.')
    } catch (err) {
      setPasswordError(err.message || 'Unable to change your password.')
    } finally {
      setSavingPassword(false)
    }
  }

  return (
    <div className="page-stack">
      <PageHeader
        title="My Profile"
        subtitle="Manage your personal information, avatar color and account password."
      />

      <div className="profile-grid">
        <aside className="page-stack">
          <section className="surface-card profile-card">
            <div className="profile-cover" />
            <div className="profile-card-body">
              <AvatarBadge user={user} size={88} className="profile-avatar" />
              <h2>{user.full_name}</h2>
              <div className="profile-tags">
                <RolePill role={user.role} />
                <UserStatusPill status={user.status} />
              </div>
              <p className="profile-bio">{user.bio || 'No bio added yet. Tell your classmates a little about yourself!'}</p>
              <div className="profile-facts">
                <div><MailOutlined /><span>{user.email}</span></div>
                {user.student_no ? <div><IdcardOutlined /><span>Student number: <strong>{user.student_no}</strong></span></div> : null}
                <div><UserOutlined /><span>Member since {formatDate(user.created_at)}</span></div>
              </div>
            </div>
          </section>

          <section className="surface-card detail-card profile-security">
            <div className="profile-security-icon"><SafetyCertificateOutlined /></div>
            <h3>Your account is protected</h3>
            <p>Passwords are hashed with bcrypt and a unique salt before being stored. Every protected API request is verified with a signed JWT.</p>
          </section>
        </aside>

        <div className="page-stack">
          <section className="surface-card detail-card">
            <div className="section-row">
              <div>
                <h2>Personal information</h2>
                <p>Update how your name and profile appear across StarClass.</p>
              </div>
            </div>
            {profileError ? <Alert type="error" showIcon message={profileError} style={{ marginBottom: 16, borderRadius: 12 }} closable onClose={() => setProfileError('')} /> : null}
            <Form
              form={profileForm}
              layout="vertical"
              requiredMark={false}
              size="large"
              initialValues={{
                full_name: user.full_name,
                student_no: user.student_no || '',
                bio: user.bio || '',
                avatar_color: user.avatar_color,
              }}
              onFinish={saveProfile}
              className="profile-form"
            >
              <div className="form-row-2">
                <Form.Item label="Full name" name="full_name" rules={[{ required: true, message: 'Full name is required.' }, { min: 2, max: 80 }]}>
                  <Input prefix={<UserOutlined />} placeholder="Your full name" />
                </Form.Item>
                <Form.Item label="Email address">
                  <Input prefix={<MailOutlined />} value={user.email} disabled />
                </Form.Item>
              </div>
              {user.role === 'student' ? (
                <Form.Item label="Student number" name="student_no" rules={[{ max: 40, message: 'At most 40 characters.' }]}>
                  <Input prefix={<IdcardOutlined />} placeholder="e.g. SC2026001" />
                </Form.Item>
              ) : null}
              <Form.Item label="Short bio" name="bio" rules={[{ max: 300, message: 'Bio must not exceed 300 characters.' }]}>
                <Input.TextArea rows={3} maxLength={300} showCount placeholder="Share a little about yourself, your interests or what you teach." />
              </Form.Item>
              <Form.Item name="avatar_color" hidden><Input /></Form.Item>
              <div className="field-label">Avatar color</div>
              <Form.Item shouldUpdate noStyle>
                {({ getFieldValue }) => {
                  const current = getFieldValue('avatar_color') || user.avatar_color
                  return (
                    <div className="avatar-color-picker">
                      {AVATAR_COLORS.map((color) => (
                        <button
                          key={color}
                          type="button"
                          className={`avatar-color-option avatar-${color} ${current === color ? 'selected' : ''}`}
                          onClick={() => profileForm.setFieldValue('avatar_color', color)}
                          aria-label={`Choose ${color} avatar color`}
                        >
                          {current === color ? <CheckOutlined /> : null}
                        </button>
                      ))}
                      <AvatarBadge user={{ ...user, avatar_color: current }} size={44} />
                      <span className="muted">Preview</span>
                    </div>
                  )
                }}
              </Form.Item>
              <div className="form-actions">
                <Button type="primary" htmlType="submit" loading={savingProfile} icon={<CheckOutlined />}>
                  Save changes
                </Button>
              </div>
            </Form>
          </section>

          <section className="surface-card detail-card">
            <div className="section-row">
              <div>
                <h2>Change password</h2>
                <p>Use at least 8 characters. You will stay signed in on this device.</p>
              </div>
            </div>
            {passwordError ? <Alert type="error" showIcon message={passwordError} style={{ marginBottom: 16, borderRadius: 12 }} closable onClose={() => setPasswordError('')} /> : null}
            <Form form={passwordForm} layout="vertical" requiredMark={false} size="large" onFinish={savePassword} className="profile-form">
              <Form.Item label="Current password" name="current_password" rules={[{ required: true, message: 'Enter your current password.' }]}>
                <Input.Password prefix={<LockOutlined />} placeholder="Current password" autoComplete="current-password" />
              </Form.Item>
              <div className="form-row-2">
                <Form.Item label="New password" name="new_password" rules={[{ required: true, message: 'Enter a new password.' }, { min: 8, message: 'Use at least 8 characters.' }]}>
                  <Input.Password prefix={<LockOutlined />} placeholder="At least 8 characters" autoComplete="new-password" />
                </Form.Item>
                <Form.Item
                  label="Confirm new password"
                  name="confirm_password"
                  dependencies={['new_password']}
                  rules={[
                    { required: true, message: 'Confirm your new password.' },
                    ({ getFieldValue }) => ({
                      validator(_, value) {
                        if (!value || getFieldValue('new_password') === value) return Promise.resolve()
                        return Promise.reject(new Error('Passwords do not match.'))
                      },
                    }),
                  ]}
                >
                  <Input.Password prefix={<LockOutlined />} placeholder="Repeat new password" autoComplete="new-password" />
                </Form.Item>
              </div>
              <div className="form-actions">
                <Button type="primary" htmlType="submit" loading={savingPassword} icon={<LockOutlined />}>
                  Update password
                </Button>
              </div>
            </Form>
          </section>
        </div>
      </div>
    </div>
  )
}

import { useCallback, useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Button, Form, Input, Modal, Select, Table, Tooltip } from 'antd'
import {
  CheckCircleOutlined,
  DeleteOutlined,
  EditOutlined,
  IdcardOutlined,
  LockOutlined,
  MailOutlined,
  PlusOutlined,
  ReloadOutlined,
  SearchOutlined,
  StopOutlined,
  TeamOutlined,
  UserOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import AvatarBadge from '../components/AvatarBadge'
import { RolePill, UserStatusPill } from '../components/StatusTags'
import { EmptyState, ErrorState } from '../components/Feedback'
import { toast, getModal } from '../utils/feedback'
import { formatDate, truncate } from '../utils/format'

const ROLE_OPTIONS = [
  { value: 'student', label: 'Student' },
  { value: 'teacher', label: 'Teacher' },
  { value: 'admin', label: 'Administrator' },
]

export default function AdminUsersPage() {
  const { user: currentUser } = useAuth()
  const [searchParams, setSearchParams] = useSearchParams()
  const [form] = Form.useForm()
  const roleValue = Form.useWatch('role', form)

  const [users, setUsers] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [roleFilter, setRoleFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [actionId, setActionId] = useState(null)

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/admin/users', {
        params: {
          search,
          role: roleFilter || undefined,
          status: statusFilter || undefined,
          page,
          per_page: 8,
        },
      })
      .then((res) => {
        setUsers(res.data.items || [])
        setTotal(res.data.total || 0)
        if ((res.data.items || []).length === 0 && page > 1 && res.data.pages < page) {
          setPage(Math.max(1, res.data.pages || 1))
        }
      })
      .catch((err) => setError(err.message || 'Unable to load users.'))
      .finally(() => setLoading(false))
  }, [search, roleFilter, statusFilter, page])

  useEffect(() => {
    load()
  }, [load])

  const openCreate = useCallback(() => {
    setEditing(null)
    form.resetFields()
    form.setFieldsValue({ role: 'student', status: 'active' })
    setModalOpen(true)
  }, [form])

  useEffect(() => {
    if (searchParams.get('new') === '1') {
      openCreate()
      setSearchParams({}, { replace: true })
    }
  }, [searchParams, setSearchParams, openCreate])

  const openEdit = (record) => {
    setEditing(record)
    form.setFieldsValue({
      full_name: record.full_name,
      email: record.email,
      role: record.role,
      status: record.status,
      student_no: record.student_no || '',
      password: '',
    })
    setModalOpen(true)
  }

  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      const payload = {
        full_name: values.full_name.trim(),
        email: values.email.trim(),
        role: values.role,
        status: values.status,
      }
      if (values.role === 'student') payload.student_no = values.student_no?.trim() || ''
      if (values.password) payload.password = values.password
      setSaving(true)
      if (editing) {
        await api.put(`/admin/users/${editing.id}`, payload)
        toast.success('User updated successfully.')
      } else {
        await api.post('/admin/users', payload)
        toast.success('User account created successfully.')
      }
      setModalOpen(false)
      load()
    } catch (err) {
      if (err?.errorFields) return
      toast.error(err.message || 'Unable to save the user.')
    } finally {
      setSaving(false)
    }
  }

  const handleToggleStatus = (record) => {
    const blocking = record.status === 'active'
    const run = async () => {
      setActionId(record.id)
      try {
        await api.put(`/admin/users/${record.id}`, { status: blocking ? 'blocked' : 'active' })
        toast.success(blocking ? `${record.full_name} has been blocked.` : `${record.full_name} has been unblocked.`)
        load()
      } catch (err) {
        toast.error(err.message || 'Unable to update account status.')
      } finally {
        setActionId(null)
      }
    }
    if (!blocking) {
      run()
      return
    }
    getModal()?.confirm({
      title: `Block ${record.full_name}?`,
      content: 'Blocked users cannot sign in or call any protected API. Their courses, exams and data remain intact and can be restored by unblocking the account.',
      okText: 'Block account',
      okButtonProps: { danger: true },
      onOk: run,
    })
  }

  const handleDelete = (record) => {
    getModal()?.confirm({
      title: `Delete ${record.full_name}?`,
      content: 'This permanently deletes the account. Students with attempts lose those attempts; teachers with courses must have their courses removed first. This cannot be undone.',
      okText: 'Delete user',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await api.delete(`/admin/users/${record.id}`)
          toast.success('User deleted.')
          load()
        } catch (err) {
          toast.error(err.message || 'Unable to delete this user.')
        }
      },
    })
  }

  const resetFilters = () => {
    setSearchInput('')
    setSearch('')
    setRoleFilter('')
    setStatusFilter('')
    setPage(1)
  }

  const hasFilters = Boolean(search || roleFilter || statusFilter)

  const columns = [
    {
      title: 'User',
      key: 'user',
      render: (_, row) => (
        <div className="table-user-cell">
          <AvatarBadge user={row} size={38} />
          <div>
            <strong>{row.full_name} {row.id === currentUser.id ? <span className="mini-tag mini-tag-indigo">You</span> : null}</strong>
            <span>{row.email}</span>
          </div>
        </div>
      ),
    },
    { title: 'Role', dataIndex: 'role', key: 'role', width: 130, render: (value) => <RolePill role={value} /> },
    {
      title: 'Student number',
      dataIndex: 'student_no',
      key: 'student_no',
      width: 148,
      render: (value) => (value ? <span className="answer-key-chip">{value}</span> : <span className="muted">—</span>),
    },
    { title: 'Status', dataIndex: 'status', key: 'status', width: 118, render: (value) => <UserStatusPill status={value} /> },
    { title: 'Joined', dataIndex: 'created_at', key: 'created_at', width: 128, render: (value) => <span className="muted">{formatDate(value)}</span> },
    {
      title: 'Actions',
      key: 'actions',
      width: 176,
      render: (_, row) => {
        const isSelf = row.id === currentUser.id
        return (
          <div className="table-actions">
            <Tooltip title="Edit user">
              <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(row)}>Edit</Button>
            </Tooltip>
            <Tooltip title={isSelf ? 'You cannot block your own account' : row.status === 'active' ? 'Block account' : 'Unblock account'}>
              <Button
                size="small"
                danger={row.status === 'active'}
                icon={row.status === 'active' ? <StopOutlined /> : <CheckCircleOutlined />}
                disabled={isSelf}
                loading={actionId === row.id}
                onClick={() => handleToggleStatus(row)}
              />
            </Tooltip>
            <Tooltip title={isSelf ? 'You cannot delete your own account' : 'Delete user'}>
              <Button size="small" danger icon={<DeleteOutlined />} disabled={isSelf} onClick={() => handleDelete(row)} />
            </Tooltip>
          </div>
        )
      },
    },
  ]

  const modalTitle = editing ? `Edit user · ${truncate(editing.full_name, 28)}` : 'Create a new user'

  return (
    <div className="page-stack">
      <PageHeader
        title="User Management"
        subtitle="Create accounts, update roles, block or unblock users and keep the campus directory clean."
        extra={
          <Button type="primary" size="large" icon={<PlusOutlined />} onClick={openCreate}>
            Add user
          </Button>
        }
      />

      <div className="filter-bar">
        <Input.Search
          value={searchInput}
          onChange={(event) => {
            setSearchInput(event.target.value)
            if (!event.target.value) {
              setSearch('')
              setPage(1)
            }
          }}
          onSearch={(value) => {
            setSearch(value.trim())
            setPage(1)
          }}
          placeholder="Search by name, email or student number…"
          allowClear
          enterButton={<><SearchOutlined /> Search</>}
          size="large"
          className="filter-search"
        />
        <Select
          value={roleFilter || undefined}
          onChange={(value) => {
            setRoleFilter(value || '')
            setPage(1)
          }}
          placeholder="All roles"
          allowClear
          size="large"
          className="filter-select filter-select-sm"
          options={ROLE_OPTIONS}
        />
        <Select
          value={statusFilter || undefined}
          onChange={(value) => {
            setStatusFilter(value || '')
            setPage(1)
          }}
          placeholder="All statuses"
          allowClear
          size="large"
          className="filter-select filter-select-sm"
          options={[
            { value: 'active', label: 'Active' },
            { value: 'blocked', label: 'Blocked' },
          ]}
        />
        {hasFilters ? <Button size="large" icon={<ReloadOutlined />} onClick={resetFilters}>Reset</Button> : null}
      </div>

      <div className="surface-card table-card">
        {error ? (
          <ErrorState message={error} onRetry={load} />
        ) : (
          <Table
            rowKey="id"
            loading={loading}
            columns={columns}
            dataSource={users}
            scroll={{ x: 900 }}
            pagination={{
              current: page,
              pageSize: 8,
              total,
              showSizeChanger: false,
              onChange: setPage,
              showTotal: (count) => `${count} user${count === 1 ? '' : 's'}`,
            }}
            locale={{
              emptyText: (
                <EmptyState
                  icon={<TeamOutlined />}
                  title={hasFilters ? 'No users match your filters' : 'No users found'}
                  description={hasFilters ? 'Try a different search term, role or status.' : 'Create the first account to get started.'}
                  action={hasFilters ? <Button onClick={resetFilters}>Clear filters</Button> : <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>Add user</Button>}
                  minHeight={280}
                />
              ),
            }}
          />
        )}
      </div>

      <Modal
        title={modalTitle}
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={handleSave}
        okText={editing ? 'Save changes' : 'Create user'}
        confirmLoading={saving}
        width={640}
        destroyOnClose
      >
        <Form form={form} layout="vertical" requiredMark={false} className="modal-form">
          <div className="form-row-2">
            <Form.Item label="Full name" name="full_name" rules={[{ required: true, message: 'Full name is required.' }, { min: 2, max: 80 }]}>
              <Input prefix={<UserOutlined />} placeholder="e.g. Maya Chen" />
            </Form.Item>
            <Form.Item label="Email address" name="email" rules={[{ required: true, message: 'Email is required.' }, { type: 'email', message: 'Enter a valid email address.' }]}>
              <Input prefix={<MailOutlined />} placeholder="name@starclass.edu" />
            </Form.Item>
          </div>
          <div className="form-row-2">
            <Form.Item label="Role" name="role" rules={[{ required: true }]}>
              <Select options={ROLE_OPTIONS} />
            </Form.Item>
            <Form.Item label="Account status" name="status" rules={[{ required: true }]}>
              <Select
                options={[
                  { value: 'active', label: 'Active — can sign in' },
                  { value: 'blocked', label: 'Blocked — cannot sign in' },
                ]}
              />
            </Form.Item>
          </div>
          {roleValue === 'student' ? (
            <Form.Item label="Student number (optional)" name="student_no" rules={[{ max: 40, message: 'At most 40 characters.' }]}>
              <Input prefix={<IdcardOutlined />} placeholder="e.g. SC2026014" />
            </Form.Item>
          ) : null}
          <Form.Item
            label={editing ? 'New password (leave blank to keep current)' : 'Temporary password'}
            name="password"
            rules={
              editing
                ? [{ min: 8, message: 'Password must be at least 8 characters.' }]
                : [{ required: true, message: 'A temporary password is required.' }, { min: 8, message: 'Password must be at least 8 characters.' }]
            }
            extra={editing ? 'Only fill this in if you want to reset the user’s password.' : 'Share this password securely with the user; they can change it from their profile.'}
          >
            <Input.Password prefix={<LockOutlined />} placeholder={editing ? 'Leave blank to keep current password' : 'At least 8 characters'} autoComplete="new-password" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

import { useCallback, useEffect, useMemo, useState } from 'react'
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { Badge, Button, Drawer, Dropdown, Tooltip } from 'antd'
import {
  AppstoreOutlined,
  BarChartOutlined,
  BellOutlined,
  BookOutlined,
  FileDoneOutlined,
  LogoutOutlined,
  MenuOutlined,
  ReadOutlined,
  SolutionOutlined,
  TeamOutlined,
  UserOutlined,
  VideoCameraOutlined,
  PieChartOutlined,
  GlobalOutlined,
  DownOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import AvatarBadge from './AvatarBadge'
import Brand from './Brand'
import GlobalSearch from './GlobalSearch'
import { RolePill } from './StatusTags'
import { ROLE_LABELS } from '../utils/format'

const NAV_ITEMS = {
  student: [
    { to: '/app/dashboard', label: 'Dashboard', icon: <AppstoreOutlined />, end: true },
    { to: '/app/courses', label: 'Course Catalog', icon: <ReadOutlined /> },
    { to: '/app/my-courses', label: 'My Courses', icon: <BookOutlined /> },
    { to: '/app/exams', label: 'Exam Center', icon: <FileDoneOutlined /> },
    { to: '/app/results', label: 'My Results', icon: <BarChartOutlined /> },
    { to: '/app/live', label: 'Live Sessions', icon: <VideoCameraOutlined /> },
    { to: '/app/notifications', label: 'Notifications', icon: <BellOutlined /> },
  ],
  teacher: [
    { to: '/app/dashboard', label: 'Dashboard', icon: <AppstoreOutlined />, end: true },
    { to: '/app/manage/courses', label: 'My Courses', icon: <BookOutlined /> },
    { to: '/app/questions', label: 'Question Bank', icon: <SolutionOutlined /> },
    { to: '/app/manage/exams', label: 'Exams & Grading', icon: <FileDoneOutlined /> },
    { to: '/app/manage/live', label: 'Live Sessions', icon: <VideoCameraOutlined /> },
    { to: '/app/notifications', label: 'Notifications', icon: <BellOutlined /> },
  ],
  admin: [
    { to: '/app/dashboard', label: 'Dashboard', icon: <AppstoreOutlined />, end: true },
    { to: '/app/admin/users', label: 'User Management', icon: <TeamOutlined /> },
    { to: '/app/manage/courses', label: 'All Courses', icon: <BookOutlined /> },
    { to: '/app/manage/exams', label: 'Exams Oversight', icon: <FileDoneOutlined /> },
    { to: '/app/manage/live', label: 'Live Sessions', icon: <VideoCameraOutlined /> },
    { to: '/app/questions', label: 'Question Bank', icon: <SolutionOutlined /> },
    { to: '/app/admin/reports', label: 'Reports & Audit', icon: <PieChartOutlined /> },
    { to: '/app/notifications', label: 'Notifications', icon: <BellOutlined /> },
  ],
}

const WORKSPACE_LABELS = {
  student: 'Student workspace',
  teacher: 'Teacher workspace',
  admin: 'Admin console',
}

function isNavActive(item, pathname, role) {
  if (item.end) return pathname === item.to
  if (item.to === '/app/courses') {
    return pathname === '/app/courses' || /^\/app\/courses\/\d+$/.test(pathname)
  }
  if (item.to === '/app/exams') {
    return pathname === '/app/exams' || pathname === '/app/exams/' || pathname.startsWith('/app/exams/')
  }
  if (item.to === '/app/results') {
    return pathname === '/app/results' || /^\/app\/results\/\d+$/.test(pathname)
  }
  if (item.to === '/app/manage/live') {
    return pathname.startsWith('/app/manage/live') || (role !== 'student' && /^\/app\/live\/\d+\/room$/.test(pathname))
  }
  if (item.to === '/app/live') {
    return pathname === '/app/live' || /^\/app\/live\/\d+\/room$/.test(pathname)
  }
  if (item.to === '/app/manage/courses') return pathname.startsWith('/app/manage/courses')
  if (item.to === '/app/manage/exams') return pathname.startsWith('/app/manage/exams')
  if (item.to === '/app/questions') return pathname.startsWith('/app/questions')
  if (item.to === '/app/notifications') return pathname === '/app/notifications'
  if (item.to === '/app/admin/users') return pathname.startsWith('/app/admin/users')
  if (item.to === '/app/admin/reports') return pathname.startsWith('/app/admin/reports')
  if (item.to === '/app/my-courses') return pathname === '/app/my-courses'
  return pathname.startsWith(item.to)
}

function SidebarContent({ user, onNavigate }) {
  const location = useLocation()
  const items = NAV_ITEMS[user.role] || []
  return (
    <div className="sidebar-inner">
      <div className="sidebar-brand">
        <Brand to="/app/dashboard" />
      </div>
      <div className="sidebar-workspace">
        <span className="workspace-label">{WORKSPACE_LABELS[user.role]}</span>
        <RolePill role={user.role} />
      </div>
      <div className="sidebar-section-label">Navigation</div>
      <nav className="sidebar-nav">
        {items.map((item) => {
          const active = isNavActive(item, location.pathname, user.role)
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={onNavigate}
              className={`sidebar-link ${active ? 'active' : ''}`}
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              <span>{item.label}</span>
              {active ? <span className="sidebar-active-dot" /> : null}
            </NavLink>
          )
        })}
      </nav>
      <div className="sidebar-spacer" />
      <div className="sidebar-tip">
        <div className="sidebar-tip-icon">
          <GlobalOutlined />
        </div>
        <div>
          <strong>Learn without limits</strong>
          <span>Courses, exams and live classes in one place.</span>
        </div>
      </div>
      <div className="sidebar-footer">StarClass v1.0 · Software Project Training</div>
    </div>
  )
}

export default function AppLayout() {
  const { user, logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [notifCount, setNotifCount] = useState(0)

  const navItems = NAV_ITEMS[user.role] || []
  const activeItem = useMemo(
    () => navItems.find((item) => isNavActive(item, location.pathname, user.role)),
    [navItems, location.pathname, user.role],
  )

  const loadNotifications = useCallback(() => {
    api
      .get('/notifications')
      .then((res) => setNotifCount(res.data.unread_count || 0))
      .catch(() => {})
  }, [])

  useEffect(() => {
    loadNotifications()
  }, [loadNotifications, location.pathname])

  useEffect(() => {
    setMobileOpen(false)
  }, [location.pathname])

  const handleMenuClick = async ({ key }) => {
    if (key === 'profile') navigate('/app/profile')
    if (key === 'home') navigate('/')
    if (key === 'logout') {
      await logout()
      navigate('/login', { replace: true })
    }
  }

  const menuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: 'My profile',
    },
    {
      key: 'home',
      icon: <GlobalOutlined />,
      label: 'Public homepage',
    },
    { type: 'divider' },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: 'Sign out',
      danger: true,
    },
  ]

  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <SidebarContent user={user} />
      </aside>

      <Drawer
        open={mobileOpen}
        onClose={() => setMobileOpen(false)}
        placement="left"
        width={280}
        closable={false}
        styles={{ body: { padding: 0 } }}
      >
        <SidebarContent user={user} onNavigate={() => setMobileOpen(false)} />
      </Drawer>

      <div className="app-main">
        <header className="app-header">
          <div className="header-left">
            <Button
              className="mobile-menu-btn"
              type="text"
              icon={<MenuOutlined />}
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation"
            />
            <div>
              <div className="header-eyebrow">{WORKSPACE_LABELS[user.role]}</div>
              <div className="header-title">{activeItem?.label || 'StarClass'}</div>
            </div>
          </div>
          <div className="header-right">
            <GlobalSearch />
            <Tooltip title="Notifications">
              <Badge count={notifCount} size="small" offset={[-2, 4]} color="#EF4444">
                <button
                  type="button"
                  className="icon-button"
                  onClick={() => navigate('/app/notifications')}
                  aria-label="Notifications"
                >
                  <BellOutlined />
                </button>
              </Badge>
            </Tooltip>
            <span className="header-divider" />
            <Dropdown menu={{ items: menuItems, onClick: handleMenuClick }} trigger={['click']}>
              <button type="button" className="user-chip">
                <AvatarBadge user={user} size={38} />
                <span className="user-chip-copy">
                  <strong>{user.full_name}</strong>
                  <span>{ROLE_LABELS[user.role]}</span>
                </span>
                <DownOutlined className="user-chip-arrow" />
              </button>
            </Dropdown>
          </div>
        </header>
        <main className="app-content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

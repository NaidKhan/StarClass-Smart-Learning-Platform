import { useEffect } from 'react'
import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { App as AntdApp } from 'antd'
import { bindFeedback } from './utils/feedback'
import { useAuth } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import AppLayout from './components/AppLayout'

import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import { CourseCatalog, MyCourses } from './pages/CourseCatalog'
import CourseDetailPage from './pages/CourseDetailPage'
import ManageCoursesPage from './pages/ManageCoursesPage'
import ManageCoursePage from './pages/ManageCoursePage'
import QuestionBankPage from './pages/QuestionBankPage'
import ExamCenterPage from './pages/ExamCenterPage'
import TakeExamPage from './pages/TakeExamPage'
import ResultsPage from './pages/ResultsPage'
import AttemptResultPage from './pages/AttemptResultPage'
import ManageExamsPage from './pages/ManageExamsPage'
import ExamBuilderPage from './pages/ExamBuilderPage'
import ExamAttemptsPage from './pages/ExamAttemptsPage'
import LiveListPage from './pages/LiveListPage'
import ManageLivePage from './pages/ManageLivePage'
import LiveRoomPage from './pages/LiveRoomPage'
import NotificationsPage from './pages/NotificationsPage'
import ProfilePage from './pages/ProfilePage'
import AdminUsersPage from './pages/AdminUsersPage'
import AdminReportsPage from './pages/AdminReportsPage'
import { ForbiddenPage, NotFoundPage } from './pages/ErrorPages'

function FeedbackBridge() {
  const { message, notification, modal } = AntdApp.useApp()
  useEffect(() => {
    bindFeedback({ message, notification, modal })
  }, [message, notification, modal])
  return null
}

function ScrollToTop() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [pathname])
  return null
}

function LandingRoute() {
  const { user } = useAuth()
  return user ? <Navigate to="/app/dashboard" replace /> : <LandingPage />
}

export default function App() {
  return (
    <>
      <FeedbackBridge />
      <ScrollToTop />
      <Routes>
        <Route path="/" element={<LandingRoute />} />
        <Route path="/welcome" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Focused exam-taking experience (no sidebar, distraction-free) */}
        <Route
          path="/app/exams/:id/take"
          element={
            <ProtectedRoute roles={['student']}>
              <TakeExamPage />
            </ProtectedRoute>
          }
        />

        {/* Focused live classroom */}
        <Route
          path="/app/live/:id/room"
          element={
            <ProtectedRoute>
              <LiveRoomPage />
            </ProtectedRoute>
          }
        />

        <Route
          path="/app"
          element={
            <ProtectedRoute>
              <AppLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/app/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />

          {/* Courses */}
          <Route path="courses" element={<ProtectedRoute roles={['student']}><CourseCatalog /></ProtectedRoute>} />
          <Route path="my-courses" element={<ProtectedRoute roles={['student']}><MyCourses /></ProtectedRoute>} />
          <Route path="courses/:id" element={<CourseDetailPage />} />
          <Route path="manage/courses" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageCoursesPage /></ProtectedRoute>} />
          <Route path="manage/courses/:id" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageCoursePage /></ProtectedRoute>} />

          {/* Question bank */}
          <Route path="questions" element={<ProtectedRoute roles={['teacher', 'admin']}><QuestionBankPage /></ProtectedRoute>} />

          {/* Exams */}
          <Route path="exams" element={<ProtectedRoute roles={['student']}><ExamCenterPage /></ProtectedRoute>} />
          <Route path="results" element={<ProtectedRoute roles={['student']}><ResultsPage /></ProtectedRoute>} />
          <Route path="results/:attemptId" element={<AttemptResultPage />} />
          <Route path="manage/exams" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageExamsPage /></ProtectedRoute>} />
          <Route path="manage/exams/:id" element={<ProtectedRoute roles={['teacher', 'admin']}><ExamBuilderPage /></ProtectedRoute>} />
          <Route path="manage/exams/:id/attempts" element={<ProtectedRoute roles={['teacher', 'admin']}><ExamAttemptsPage /></ProtectedRoute>} />

          {/* Live sessions */}
          <Route path="live" element={<ProtectedRoute roles={['student']}><LiveListPage /></ProtectedRoute>} />
          <Route path="manage/live" element={<ProtectedRoute roles={['teacher', 'admin']}><ManageLivePage /></ProtectedRoute>} />

          {/* Shared */}
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="forbidden" element={<ForbiddenPage />} />

          {/* Admin */}
          <Route path="admin" element={<Navigate to="/app/dashboard" replace />} />
          <Route path="admin/users" element={<ProtectedRoute roles={['admin']}><AdminUsersPage /></ProtectedRoute>} />
          <Route path="admin/reports" element={<ProtectedRoute roles={['admin']}><AdminReportsPage /></ProtectedRoute>} />

          <Route path="*" element={<NotFoundPage inside />} />
        </Route>

        <Route path="/403" element={<ForbiddenPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </>
  )
}

import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Button, Input, Pagination, Progress, Select } from 'antd'
import {
  AppstoreOutlined,
  ArrowRightOutlined,
  BookOutlined,
  CheckCircleFilled,
  FileDoneOutlined,
  ReadOutlined,
  ReloadOutlined,
  SearchOutlined,
  TeamOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import PageHeader from '../components/PageHeader'
import CourseCover from '../components/CourseCover'
import AvatarBadge from '../components/AvatarBadge'
import { CardSkeletonGrid, EmptyState, ErrorState } from '../components/Feedback'
import { toast } from '../utils/feedback'
import { truncate } from '../utils/format'

const CATEGORIES = ['Computer Science', 'Data Science', 'Mathematics', 'Language', 'Business', 'Engineering', 'General']

export function CourseCatalog() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [courses, setCourses] = useState([])
  const [total, setTotal] = useState(0)
  const [pages, setPages] = useState(0)
  const [page, setPage] = useState(1)
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [enrollingId, setEnrollingId] = useState(null)

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/courses', { params: { search, category, page, per_page: 9 } })
      .then((res) => {
        setCourses(res.data.items || [])
        setTotal(res.data.total || 0)
        setPages(res.data.pages || 0)
      })
      .catch((err) => setError(err.message || 'Unable to load courses.'))
      .finally(() => setLoading(false))
  }, [search, category, page])

  useEffect(() => {
    load()
  }, [load])

  const handleSearch = (value) => {
    setPage(1)
    setSearch(value.trim())
  }

  const handleCategory = (value) => {
    setPage(1)
    setCategory(value || '')
  }

  const handleEnroll = async (course) => {
    setEnrollingId(course.id)
    try {
      await api.post(`/courses/${course.id}/enroll`)
      toast.success(`You are now enrolled in ${course.code} — ${course.title}.`)
      load()
    } catch (err) {
      toast.error(err.message || 'Unable to enroll in this course.')
    } finally {
      setEnrollingId(null)
    }
  }

  const clearFilters = () => {
    setSearchInput('')
    setSearch('')
    setCategory('')
    setPage(1)
  }

  const hasFilters = Boolean(search || category)

  return (
    <div className="page-stack">
      <PageHeader
        title="Course Catalog"
        subtitle="Discover published courses across computer science, data, mathematics, languages and business."
        extra={
          <div className="header-stat-chip">
            <ReadOutlined /> <strong>{total}</strong> published course{total === 1 ? '' : 's'}
          </div>
        }
      />

      <div className="filter-bar">
        <Input.Search
          value={searchInput}
          onChange={(event) => {
            setSearchInput(event.target.value)
            if (!event.target.value) handleSearch('')
          }}
          onSearch={handleSearch}
          placeholder="Search by title, code or keyword…"
          allowClear
          enterButton={<><SearchOutlined /> Search</>}
          size="large"
          className="filter-search"
        />
        <Select
          value={category || undefined}
          onChange={handleCategory}
          placeholder="All categories"
          allowClear
          size="large"
          className="filter-select"
          suffixIcon={<AppstoreOutlined />}
          options={CATEGORIES.map((item) => ({ label: item, value: item }))}
        />
        {hasFilters ? (
          <Button size="large" onClick={clearFilters} icon={<ReloadOutlined />}>
            Reset
          </Button>
        ) : null}
      </div>

      {loading ? (
        <CardSkeletonGrid count={6} />
      ) : error ? (
        <ErrorState message={error} onRetry={load} minHeight={320} />
      ) : courses.length === 0 ? (
        <div className="surface-card">
          <EmptyState
            icon={<SearchOutlined />}
            title="No courses found"
            description={hasFilters ? 'Try a different keyword or category, or reset the filters.' : 'No courses have been published yet. Please check back soon.'}
            action={hasFilters ? <Button type="primary" onClick={clearFilters}>Clear filters</Button> : null}
            minHeight={320}
          />
        </div>
      ) : (
        <>
          <div className="course-grid">
            {courses.map((course) => (
              <article className="course-card" key={course.id}>
                <Link to={`/app/courses/${course.id}`} className="course-card-cover">
                  <CourseCover course={course} height={164} />
                </Link>
                <div className="course-card-body">
                  <div className="course-card-tags">
                    <span className="tag-soft">{course.category}</span>
                    <span className="course-card-code">{course.code}</span>
                  </div>
                  <h3>
                    <Link to={`/app/courses/${course.id}`}>{course.title}</Link>
                  </h3>
                  <p className="course-card-desc">{truncate(course.description, 104)}</p>
                  <div className="course-card-teacher">
                    <AvatarBadge user={course.teacher} size={34} />
                    <div>
                      <strong>{course.teacher?.full_name}</strong>
                      <span>Instructor</span>
                    </div>
                  </div>
                  <div className="course-card-stats">
                    <span><TeamOutlined /> {course.stats?.students_count || 0} students</span>
                    <span><BookOutlined /> {course.stats?.chapters_count || 0} chapters</span>
                    <span><FileDoneOutlined /> {course.stats?.exams_count || 0} exams</span>
                  </div>
                  <div className="course-card-actions">
                    <Button onClick={() => navigate(`/app/courses/${course.id}`)}>View details</Button>
                    {course.is_enrolled ? (
                      <Button type="primary" ghost icon={<CheckCircleFilled />} onClick={() => navigate(`/app/courses/${course.id}`)}>
                        Enrolled · Open
                      </Button>
                    ) : (
                      <Button
                        type="primary"
                        icon={<ArrowRightOutlined />}
                        iconPosition="end"
                        loading={enrollingId === course.id}
                        disabled={user.role !== 'student'}
                        onClick={() => handleEnroll(course)}
                      >
                        Enroll now
                      </Button>
                    )}
                  </div>
                </div>
              </article>
            ))}
          </div>
          {pages > 1 ? (
            <div className="pagination-row">
              <Pagination
                current={page}
                pageSize={9}
                total={total}
                onChange={(nextPage) => {
                  setPage(nextPage)
                  window.scrollTo({ top: 0, behavior: 'smooth' })
                }}
                showSizeChanger={false}
              />
            </div>
          ) : null}
        </>
      )}
    </div>
  )
}

export function MyCourses() {
  const navigate = useNavigate()
  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    setLoading(true)
    setError('')
    api
      .get('/courses', { params: { enrolled: 1, per_page: 50 } })
      .then((res) => setCourses(res.data.items || []))
      .catch((err) => setError(err.message || 'Unable to load your courses.'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const totalProgress = courses.length
    ? Math.round(courses.reduce((sum, item) => sum + (item.progress?.progress || 0), 0) / courses.length)
    : 0
  const totalExamsDone = courses.reduce((sum, item) => sum + (item.progress?.exams_taken || 0), 0)

  return (
    <div className="page-stack">
      <PageHeader
        title="My Courses"
        subtitle="All the courses you are enrolled in, with your exam progress at a glance."
        extra={
          <Button type="primary" icon={<ReadOutlined />} onClick={() => navigate('/app/courses')}>
            Browse catalog
          </Button>
        }
      />

      {!loading && !error && courses.length > 0 ? (
        <div className="summary-strip">
          <div className="summary-strip-item"><span>Enrolled courses</span><strong>{courses.length}</strong></div>
          <div className="summary-strip-item"><span>Exams completed</span><strong>{totalExamsDone}</strong></div>
          <div className="summary-strip-item"><span>Overall exam progress</span><strong>{totalProgress}%</strong></div>
        </div>
      ) : null}

      {loading ? (
        <CardSkeletonGrid count={6} />
      ) : error ? (
        <ErrorState message={error} onRetry={load} />
      ) : courses.length === 0 ? (
        <div className="surface-card">
          <EmptyState
            icon={<BookOutlined />}
            title="You are not enrolled in any courses yet"
            description="Explore the course catalog to find courses that match your interests and enroll in one click."
            action={<Button type="primary" icon={<ReadOutlined />} onClick={() => navigate('/app/courses')}>Browse course catalog</Button>}
            minHeight={340}
          />
        </div>
      ) : (
        <div className="course-grid">
          {courses.map((course) => (
            <article className="course-card my-course-card" key={course.id}>
              <Link to={`/app/courses/${course.id}`} className="course-card-cover">
                <CourseCover course={course} height={142} />
              </Link>
              <div className="course-card-body">
                <div className="course-card-tags">
                  <span className="tag-soft">{course.category}</span>
                  <span className="course-card-code">{course.code}</span>
                </div>
                <h3>
                  <Link to={`/app/courses/${course.id}`}>{course.title}</Link>
                </h3>
                <div className="course-card-teacher">
                  <AvatarBadge user={course.teacher} size={32} />
                  <div>
                    <strong>{course.teacher?.full_name}</strong>
                    <span>Instructor</span>
                  </div>
                </div>
                <div className="my-course-progress">
                  <div className="my-course-progress-label">
                    <span>Exam progress</span>
                    <strong>{course.progress?.progress || 0}%</strong>
                  </div>
                  <Progress percent={course.progress?.progress || 0} showInfo={false} strokeColor="#5B4BFF" trailColor="#EEF0F8" size={['100%', 8]} />
                  <small>{course.progress?.exams_taken || 0} of {course.progress?.exams_total || 0} exams completed · {course.stats?.chapters_count || 0} chapters</small>
                </div>
                <div className="course-card-actions">
                  <Button type="primary" onClick={() => navigate(`/app/courses/${course.id}`)} icon={<ArrowRightOutlined />} iconPosition="end">
                    Continue learning
                  </Button>
                  <Button onClick={() => navigate('/app/live')}>Live sessions</Button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}

export default CourseCatalog

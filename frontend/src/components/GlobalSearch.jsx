import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Input, Spin } from 'antd'
import {
  FileDoneOutlined,
  ReadOutlined,
  SearchOutlined,
  SolutionOutlined,
  TeamOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'

const GROUP_ICONS = {
  courses: <ReadOutlined />,
  exams: <FileDoneOutlined />,
  live_sessions: <VideoCameraOutlined />,
  questions: <SolutionOutlined />,
  users: <TeamOutlined />,
}

export default function GlobalSearch() {
  const navigate = useNavigate()
  const wrapperRef = useRef(null)
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)

  useEffect(() => {
    const onPointerDown = (event) => {
      if (wrapperRef.current && !wrapperRef.current.contains(event.target)) setOpen(false)
    }
    document.addEventListener('pointerdown', onPointerDown)
    return () => document.removeEventListener('pointerdown', onPointerDown)
  }, [])

  useEffect(() => {
    const q = query.trim()
    if (q.length < 2) {
      setData(null)
      setLoading(false)
      return undefined
    }
    setLoading(true)
    const timer = window.setTimeout(() => {
      api
        .get('/search', { params: { q } })
        .then((res) => setData(res.data))
        .catch(() => setData(null))
        .finally(() => setLoading(false))
    }, 260)
    return () => window.clearTimeout(timer)
  }, [query])

  const go = (link) => {
    setOpen(false)
    setQuery('')
    setData(null)
    navigate(link)
  }

  const showPanel = open && query.trim().length >= 2
  const groups = data?.groups || []

  return (
    <div className="global-search" ref={wrapperRef}>
      <Input
        value={query}
        onChange={(event) => {
          setQuery(event.target.value)
          setOpen(true)
        }}
        onFocus={() => setOpen(true)}
        prefix={<SearchOutlined />}
        placeholder="Search courses, exams, live sessions…"
        allowClear
        size="large"
        aria-label="Global search"
        className="global-search-input"
      />
      {showPanel ? (
        <div className="global-search-panel">
          {loading ? (
            <div className="search-loading"><Spin size="small" /> Searching…</div>
          ) : groups.length === 0 ? (
            <div className="search-empty">
              <SearchOutlined />
              <strong>No matches for “{query.trim()}”</strong>
              <span>Try a course code (CS201), a topic (database), or an exam name.</span>
            </div>
          ) : (
            <>
              <div className="search-panel-head">
                <span>Results for “{query.trim()}”</span>
                <small>{data?.total || 0} match{data?.total === 1 ? '' : 'es'}</small>
              </div>
              {groups.map((group) => (
                <div className="search-result-group" key={group.type}>
                  <div className="search-result-group-title">
                    <span>{group.label}</span>
                    <span className="search-group-count">{group.count}</span>
                  </div>
                  {group.items.map((item) => (
                    <button
                      type="button"
                      className="search-result-item"
                      key={`${group.type}-${item.id}`}
                      onClick={() => go(item.link)}
                    >
                      <span className={`search-result-icon search-icon-${group.type}`}>
                        {GROUP_ICONS[group.type] || <SearchOutlined />}
                      </span>
                      <span className="search-result-copy">
                        <strong>{item.title}</strong>
                        <small>{item.subtitle}</small>
                      </span>
                    </button>
                  ))}
                </div>
              ))}
            </>
          )}
        </div>
      ) : null}
    </div>
  )
}

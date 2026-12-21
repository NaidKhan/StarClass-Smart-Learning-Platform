import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Button, Input, Spin } from 'antd'
import {
  ArrowLeftOutlined,
  AudioOutlined,
  CalendarOutlined,
  CheckCircleFilled,
  ClockCircleOutlined,
  CopyOutlined,
  DesktopOutlined,
  MessageOutlined,
  PlayCircleOutlined,
  QuestionCircleOutlined,
  ReloadOutlined,
  SendOutlined,
  SoundOutlined,
  StopOutlined,
  TeamOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import Brand from '../components/Brand'
import AvatarBadge from '../components/AvatarBadge'
import { LiveStatusPill, Pill } from '../components/StatusTags'
import { toast, getModal } from '../utils/feedback'
import { COVER_GRADIENTS, dayjs, formatDateTime, formatTime } from '../utils/format'

function countdownParts(target, nowMs) {
  const diff = Math.max(0, dayjs(target).valueOf() - nowMs)
  const total = Math.floor(diff / 1000)
  const days = Math.floor(total / 86400)
  const hours = Math.floor((total % 86400) / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  const seconds = total % 60
  return { diff, days, hours, minutes, seconds }
}

function formatElapsed(startIso, nowMs) {
  const total = Math.max(0, Math.floor((nowMs - dayjs(startIso).valueOf()) / 1000))
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  const seconds = total % 60
  return `${hours > 0 ? `${hours}:` : ''}${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
}

function LiveMessageBubble({ message, currentUser, hostId }) {
  const own = message.user?.id === currentUser.id
  const isHostMessage = message.user?.id === hostId
  const kindLabel = message.message_type === 'question' ? 'Question' : message.message_type === 'answer' ? 'Host answer' : null
  return (
    <div className={`live-msg ${own ? 'own' : ''}`}>
      {!own ? <AvatarBadge user={message.user} size={32} /> : null}
      <div className="live-msg-content">
        <div className="live-msg-meta">
          <strong>{own ? 'You' : message.user?.full_name}</strong>
          {isHostMessage ? <span className="mini-tag mini-tag-indigo">Host</span> : null}
          {kindLabel ? (
            <span className={`mini-tag ${kindLabel === 'Question' ? 'mini-tag-amber' : 'mini-tag-green'}`}>{kindLabel}</span>
          ) : null}
          <span>{formatTime(message.created_at)}</span>
        </div>
        <div className={`live-msg-bubble ${isHostMessage && !own ? 'from-host' : ''} type-${message.message_type}`}>
          {message.content}
        </div>
      </div>
      {own ? <AvatarBadge user={message.user} size={32} /> : null}
    </div>
  )
}

export default function LiveRoomPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()

  const [session, setSession] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [messages, setMessages] = useState([])
  const [messagesLoading, setMessagesLoading] = useState(true)
  const [tab, setTab] = useState('chat')
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [hostBusy, setHostBusy] = useState(false)
  const [handRaised, setHandRaised] = useState(false)
  const [now, setNow] = useState(Date.now())

  const sessionRef = useRef(null)
  const lastIdRef = useRef(0)
  const messagesEndRef = useRef(null)
  const composerRef = useRef(null)

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000)
    return () => window.clearInterval(timer)
  }, [])

  const mergeIncoming = useCallback((incoming) => {
    if (!incoming || !incoming.length) return
    setMessages((prev) => {
      const seen = new Set(prev.map((item) => item.id))
      const merged = [...prev]
      incoming.forEach((item) => {
        if (!seen.has(item.id)) {
          seen.add(item.id)
          merged.push(item)
        }
      })
      return merged
    })
    lastIdRef.current = Math.max(lastIdRef.current, ...incoming.map((item) => item.id))
  }, [])

  const fetchNewMessages = useCallback(async () => {
    try {
      const res = await api.get(`/live-sessions/${id}/messages`, { params: { after_id: lastIdRef.current } })
      mergeIncoming(res.data || [])
    } catch {
      // Polling errors should not interrupt the live room UI.
    }
  }, [id, mergeIncoming])

  const loadRoom = useCallback(() => {
    setLoading(true)
    setError('')
    setMessagesLoading(true)
    Promise.all([api.get(`/live-sessions/${id}`), api.get(`/live-sessions/${id}/messages`)])
      .then(([sessionRes, messageRes]) => {
        const sessionData = sessionRes.data
        const messageData = messageRes.data || []
        setSession(sessionData)
        sessionRef.current = sessionData
        setMessages(messageData)
        lastIdRef.current = messageData.reduce((max, item) => Math.max(max, item.id), 0)
      })
      .catch((err) => setError(err.message || 'Unable to open this live session.'))
      .finally(() => {
        setLoading(false)
        setMessagesLoading(false)
      })
  }, [id])

  useEffect(() => {
    loadRoom()
  }, [loadRoom])

  // Near real-time chat: poll new messages every 2.2s and session status every 5s.
  useEffect(() => {
    if (loading || error) return undefined
    let cancelled = false
    const pollMessages = async () => {
      if (cancelled) return
      await fetchNewMessages()
    }
    const pollSession = async () => {
      try {
        const res = await api.get(`/live-sessions/${id}`)
        if (cancelled) return
        const next = res.data
        const previous = sessionRef.current
        if (previous && previous.status !== next.status) {
          if (next.status === 'ended') toast.info('The host has ended this live session.')
        }
        sessionRef.current = next
        setSession(next)
      } catch {
        // Ignore transient polling errors.
      }
    }
    const messageTimer = window.setInterval(pollMessages, 2200)
    const sessionTimer = window.setInterval(pollSession, 5000)
    return () => {
      cancelled = true
      window.clearInterval(messageTimer)
      window.clearInterval(sessionTimer)
    }
  }, [id, loading, error, fetchNewMessages])

  const chatMessages = useMemo(() => messages.filter((item) => item.message_type === 'chat'), [messages])
  const qaMessages = useMemo(() => messages.filter((item) => item.message_type === 'question' || item.message_type === 'answer'), [messages])
  const visibleMessages = tab === 'qa' ? qaMessages : chatMessages

  useEffect(() => {
    if (tab !== 'participants') {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })
    }
  }, [tab, chatMessages.length, qaMessages.length])

  const isHost = Boolean(session && session.can_manage)
  const backPath = isHost ? '/app/manage/live' : '/app/live'

  const handleStart = async () => {
    setHostBusy(true)
    try {
      const res = await api.post(`/live-sessions/${id}/start`)
      setSession(res.data)
      sessionRef.current = res.data
      await fetchNewMessages()
      toast.success('Live session started. You are live!')
    } catch (err) {
      toast.error(err.message || 'Unable to start the live session.')
    } finally {
      setHostBusy(false)
    }
  }

  const handleEnd = () => {
    getModal()?.confirm({
      title: 'End this live session?',
      content: 'Students will no longer be able to send messages. The chat history stays available to read.',
      okText: 'End session',
      okButtonProps: { danger: true },
      onOk: async () => {
        setHostBusy(true)
        try {
          const res = await api.post(`/live-sessions/${id}/end`)
          setSession(res.data)
          sessionRef.current = res.data
          await fetchNewMessages()
          toast.success('Live session ended.')
        } catch (err) {
          toast.error(err.message || 'Unable to end the live session.')
        } finally {
          setHostBusy(false)
        }
      },
    })
  }

  const handleCopyCode = async () => {
    try {
      await navigator.clipboard.writeText(session.meeting_code)
      toast.success(`Meeting code ${session.meeting_code} copied.`)
    } catch {
      toast.info(`Meeting code: ${session.meeting_code}`)
    }
  }

  const handleSend = async () => {
    const content = draft.trim()
    if (!content) {
      toast.warning('Write a message first.')
      composerRef.current?.focus()
      return
    }
    if (!session || session.status !== 'live') {
      toast.warning('Chat is only available while the session is live.')
      return
    }
    const messageType = tab === 'qa' ? (isHost ? 'answer' : 'question') : 'chat'
    setSending(true)
    try {
      const res = await api.post(`/live-sessions/${id}/messages`, { content, message_type: messageType })
      mergeIncoming([res.data])
      setDraft('')
    } catch (err) {
      toast.error(err.message || 'Unable to send your message.')
    } finally {
      setSending(false)
    }
  }

  if (loading) {
    return (
      <div className="live-page live-boot">
        <Brand light />
        <Spin size="large" />
        <h2>Joining the live room…</h2>
        <p>Connecting you to the classroom.</p>
      </div>
    )
  }

  if (error || !session) {
    return (
      <div className="live-page live-boot">
        <Brand light to={backPath} />
        <div className="live-error-card">
          <div className="exam-error-icon"><VideoCameraOutlined /></div>
          <h2>Unable to join this live session</h2>
          <p>{error || 'The live room is not available right now.'}</p>
          <div className="exam-error-actions">
            <Button size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate(backPath)}>Go back</Button>
            <Button size="large" type="primary" icon={<ReloadOutlined />} onClick={loadRoom}>Try again</Button>
          </div>
        </div>
      </div>
    )
  }

  const wait = countdownParts(session.start_at, now)
  const waitingCountdown = wait.days > 0
    ? `${wait.days}d ${wait.hours}h ${wait.minutes}m`
    : `${String(wait.hours).padStart(2, '0')}:${String(wait.minutes).padStart(2, '0')}:${String(wait.seconds).padStart(2, '0')}`
  const stageGradient = COVER_GRADIENTS[session.course?.cover_color] || COVER_GRADIENTS.indigo
  const activeUserIds = new Set(messages.map((item) => item.user?.id).filter(Boolean))
  const host = session.teacher

  return (
    <div className="live-page">
      <header className="live-topbar">
        <div className="live-topbar-left">
          <Brand to={backPath} light size={34} />
          <span className="live-topbar-divider" />
          <div className="live-topbar-title">
            <strong>{session.title}</strong>
            <span>{session.course?.code} · {session.course?.title}</span>
          </div>
        </div>
        <div className="live-topbar-right">
          <LiveStatusPill status={session.status} />
          <span className="live-topbar-code"><VideoCameraOutlined /> {session.meeting_code}</span>
          <Button ghost icon={<ArrowLeftOutlined />} onClick={() => navigate(backPath)}>
            Exit room
          </Button>
        </div>
      </header>

      <div className="live-layout">
        <div className="live-stage-col">
          {session.status === 'live' ? (
            <div className="live-stage live-stage-live">
              <div className="live-stage-glow" />
              <div className="live-stage-topline">
                <span className="live-onair"><span className="live-dot" /> LIVE ON AIR</span>
                <span className="live-stage-elapsed"><ClockCircleOutlined /> In progress · {formatElapsed(session.start_at, now)}</span>
              </div>

              <div className="live-stage-slide" style={{ background: stageGradient }}>
                <div className="live-stage-grid-bg" />
                <span className="live-stage-orb live-stage-orb-one" />
                <span className="live-stage-orb live-stage-orb-two" />
                <div className="live-slide-copy">
                  <span className="live-slide-eyebrow">{session.course?.code} · {session.course?.category} · Live class</span>
                  <h2>{session.title}</h2>
                  <p>{session.description || 'The host is presenting live. Follow along and use the chat to ask questions.'}</p>
                  <div className="live-slide-points">
                    <span><MessageOutlined /> Ask questions in the Q&amp;A tab</span>
                    <span><TeamOutlined /> {session.participant_count} participants invited</span>
                    <span><VideoCameraOutlined /> Screen share is active</span>
                  </div>
                </div>
                <div className="live-presenter-card">
                  <div className="live-presenter-avatar">
                    <AvatarBadge user={host} size={86} />
                    <span className="live-speaking-ring" />
                  </div>
                  <strong>{host?.full_name}</strong>
                  <span>Host · Presenting</span>
                  <div className="live-wave" aria-hidden="true">
                    {[10, 18, 26, 14, 30, 22, 12, 24, 16, 28, 12, 20].map((height, index) => (
                      <i key={index} style={{ height, animationDelay: `${index * 0.08}s` }} />
                    ))}
                  </div>
                </div>
              </div>

              <div className="live-stage-controls">
                <div className="live-control-group">
                  <button type="button" className="stage-ctrl active" title="Microphone is on (simulated)" aria-label="Microphone on">
                    <AudioOutlined />
                  </button>
                  <button type="button" className="stage-ctrl active" title="Camera is on (simulated)" aria-label="Camera on">
                    <VideoCameraOutlined />
                  </button>
                  <button type="button" className="stage-ctrl active" title="Screen sharing is active (simulated)" aria-label="Screen share active">
                    <DesktopOutlined />
                  </button>
                </div>
                <button
                  type="button"
                  className={`stage-ctrl stage-hand ${handRaised ? 'raised' : ''}`}
                  onClick={() => {
                    setHandRaised((prev) => !prev)
                    toast[handRaised ? 'info' : 'success'](handRaised ? 'Hand lowered.' : 'Hand raised! Your teacher can see you would like to speak.')
                  }}
                  title="Raise your hand"
                >
                  <span aria-hidden="true">✋</span> {handRaised ? 'Hand raised' : 'Raise hand'}
                </button>
                <button type="button" className="stage-ctrl" onClick={() => setTab('participants')} title="View participants">
                  <TeamOutlined /> {session.participant_count}
                </button>
              </div>
            </div>
          ) : null}

          {session.status === 'scheduled' ? (
            <div className="live-stage live-stage-waiting">
              <div className="live-waiting-card">
                <div className="live-waiting-icon"><CalendarOutlined /></div>
                <span className="live-slide-eyebrow">{session.course?.code} · Upcoming live session</span>
                <h2>{session.title}</h2>
                <p className="live-waiting-when">{formatDateTime(session.start_at)} — {formatDateTime(session.end_at)}</p>
                {wait.diff > 0 ? (
                  <>
                    <div className="live-countdown">
                      {wait.days > 0 ? (
                        <div><strong>{wait.days}</strong><span>days</span></div>
                      ) : null}
                      <div><strong>{String(wait.hours).padStart(2, '0')}</strong><span>hours</span></div>
                      <div><strong>{String(wait.minutes).padStart(2, '0')}</strong><span>minutes</span></div>
                      <div><strong>{String(wait.seconds).padStart(2, '0')}</strong><span>seconds</span></div>
                    </div>
                    <p className="live-waiting-note">
                      {isHost
                        ? 'You are the host. The room will open for everyone as soon as you start the session.'
                        : 'The session has not started yet. Stay on this page — the room will open automatically when your teacher starts the class.'}
                    </p>
                  </>
                ) : (
                  <p className="live-waiting-note">
                    {isHost ? 'The scheduled time has arrived. Start the session whenever you are ready.' : 'Starting soon — waiting for the host to begin the session.'}
                  </p>
                )}
                {isHost ? (
                  <Button type="primary" size="large" icon={<PlayCircleOutlined />} loading={hostBusy} onClick={handleStart}>
                    Start session now
                  </Button>
                ) : (
                  <div className="live-waiting-pulse"><span /><span /><span /> Waiting for the host to start</div>
                )}
              </div>
            </div>
          ) : null}

          {session.status === 'ended' ? (
            <div className="live-stage live-stage-ended">
              <div className="live-waiting-card">
                <div className="live-ended-icon"><CheckCircleFilled /></div>
                <span className="live-slide-eyebrow">{session.course?.code} · Session replay</span>
                <h2>This live session has ended</h2>
                <p className="live-waiting-when">
                  Hosted by {host?.full_name} · Ended {formatDateTime(session.end_at)}
                </p>
                <p className="live-waiting-note">
                  The live classroom is closed. You can still read the full chat and Q&amp;A history in the panel, or head back to your other sessions.
                </p>
                <div className="live-ended-stats">
                  <div><strong>{chatMessages.length}</strong><span>Chat messages</span></div>
                  <div><strong>{qaMessages.length}</strong><span>Q&amp;A posts</span></div>
                  <div><strong>{session.participant_count}</strong><span>Participants</span></div>
                </div>
                <Button size="large" icon={<ArrowLeftOutlined />} onClick={() => navigate(backPath)}>
                  Back to live sessions
                </Button>
              </div>
            </div>
          ) : null}

          <div className="live-understage">
            <div className="live-understage-info">
              <h3>{session.title}</h3>
              <p>
                {session.course?.code} · {session.course?.title} · Hosted by <strong>{host?.full_name}</strong>
              </p>
              <div className="live-understage-meta">
                <span><CalendarOutlined /> {formatDateTime(session.start_at)} — {formatDateTime(session.end_at)}</span>
                <span><TeamOutlined /> {session.participant_count} invited</span>
              </div>
            </div>
            <div className="live-understage-actions">
              <button type="button" className="live-code-btn" onClick={handleCopyCode} title="Copy meeting code">
                <VideoCameraOutlined /> {session.meeting_code} <CopyOutlined />
              </button>
              {isHost && session.status === 'scheduled' ? (
                <Button type="primary" icon={<PlayCircleOutlined />} loading={hostBusy} onClick={handleStart}>Start session</Button>
              ) : null}
              {isHost && session.status === 'live' ? (
                <Button danger icon={<StopOutlined />} loading={hostBusy} onClick={handleEnd}>End session</Button>
              ) : null}
            </div>
          </div>
        </div>

        <aside className="live-panel">
          <div className="live-tabs" role="tablist">
            <button type="button" role="tab" aria-selected={tab === 'chat'} className={`live-tab ${tab === 'chat' ? 'active' : ''}`} onClick={() => setTab('chat')}>
              <MessageOutlined /> Chat <span className="live-tab-count">{chatMessages.length}</span>
            </button>
            <button type="button" role="tab" aria-selected={tab === 'qa'} className={`live-tab ${tab === 'qa' ? 'active' : ''}`} onClick={() => setTab('qa')}>
              <QuestionCircleOutlined /> Q&amp;A <span className="live-tab-count">{qaMessages.length}</span>
            </button>
            <button type="button" role="tab" aria-selected={tab === 'participants'} className={`live-tab ${tab === 'participants' ? 'active' : ''}`} onClick={() => setTab('participants')}>
              <TeamOutlined /> People <span className="live-tab-count">{session.participant_count}</span>
            </button>
          </div>

          {tab === 'participants' ? (
            <div className="live-participants">
              <div className="live-participants-head">
                <span>{session.participant_count} people in this classroom</span>
                <small>Host and enrolled students</small>
              </div>
              {(session.participants || []).map((participant) => {
                const active = activeUserIds.has(participant.id)
                return (
                  <div className="live-participant-row" key={`${participant.id}-${participant.is_host ? 'host' : 'student'}`}>
                    <AvatarBadge user={participant} size={38} />
                    <div className="live-participant-info">
                      <strong>{participant.full_name}{participant.id === user.id ? ' (you)' : ''}</strong>
                      <span>{participant.is_host ? 'Host teacher' : 'Student'}</span>
                    </div>
                    {participant.is_host ? (
                      <Pill tone="indigo" dot>Host</Pill>
                    ) : active ? (
                      <Pill tone="green" dot>Active in chat</Pill>
                    ) : (
                      <span className="muted">Invited</span>
                    )}
                  </div>
                )
              })}
            </div>
          ) : (
            <>
              <div className="live-messages">
                {messagesLoading ? (
                  <div className="live-empty"><Spin /></div>
                ) : visibleMessages.length === 0 ? (
                  <div className="live-empty">
                    {tab === 'chat' ? <MessageOutlined /> : <QuestionCircleOutlined />}
                    <strong>{tab === 'chat' ? 'No chat messages yet' : 'No questions yet'}</strong>
                    <p>
                      {session.status === 'live'
                        ? tab === 'chat'
                          ? 'Say hello or share a quick thought with the class.'
                          : isHost
                            ? 'Questions from students will appear here. Reply to post an official answer.'
                            : 'Ask the host a question — answers will appear in this thread.'
                        : session.status === 'scheduled'
                          ? 'The conversation starts when the host opens the room.'
                          : 'There were no messages in this thread.'}
                    </p>
                  </div>
                ) : (
                  visibleMessages.map((message) => (
                    <LiveMessageBubble key={message.id} message={message} currentUser={user} hostId={host?.id} />
                  ))
                )}
                <div ref={messagesEndRef} />
              </div>

              <div className="live-composer">
                {session.status === 'live' ? (
                  <>
                    <Input.TextArea
                      ref={composerRef}
                      value={draft}
                      onChange={(event) => setDraft(event.target.value)}
                      onPressEnter={(event) => {
                        if (!event.shiftKey) {
                          event.preventDefault()
                          handleSend()
                        }
                      }}
                      placeholder={
                        tab === 'chat'
                          ? 'Message the class… (Enter to send)'
                          : isHost
                            ? 'Write an official answer to the class… (Enter to send)'
                            : 'Ask the host a question… (Enter to send)'
                      }
                      autoSize={{ minRows: 1, maxRows: 4 }}
                      maxLength={500}
                      disabled={sending}
                    />
                    <Button type="primary" icon={<SendOutlined />} loading={sending} onClick={handleSend}>
                      {tab === 'qa' && isHost ? 'Answer' : 'Send'}
                    </Button>
                  </>
                ) : (
                  <div className="live-composer-disabled">
                    {session.status === 'scheduled' ? (
                      <><ClockCircleOutlined /> Chat opens when the host starts the session ({waitingCountdown}).</>
                    ) : (
                      <><CheckCircleFilled /> This session has ended — chat history is read-only.</>
                    )}
                  </div>
                )}
              </div>
            </>
          )}
        </aside>
      </div>
    </div>
  )
}

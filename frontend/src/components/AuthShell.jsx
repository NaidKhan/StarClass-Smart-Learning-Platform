import { Link } from 'react-router-dom'
import {
  CheckCircleFilled,
  FileDoneOutlined,
  StarFilled,
  TeamOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons'
import Brand from './Brand'
import AvatarBadge from './AvatarBadge'

const CONTENT = {
  login: {
    badge: 'Welcome back',
    title: 'Pick up right where you left off.',
    text: 'Your courses, upcoming exams and live classrooms are waiting for you in one calm, focused workspace.',
    points: [
      'Continue your courses and track exam progress',
      'Join live classes and chat with your teachers',
      'Review detailed results and feedback instantly',
    ],
  },
  register: {
    badge: 'Join StarClass',
    title: 'Start your learning journey today.',
    text: 'Create a student or teacher account in seconds and step into a modern campus experience built for focused learning.',
    points: [
      'Free student and teacher accounts',
      'Structured courses, exam center and live sessions',
      'Separate, secure workspace for every role',
    ],
  },
}

export default function AuthShell({ children, variant = 'login' }) {
  const content = CONTENT[variant] || CONTENT.login
  return (
    <div className="auth-page">
      <aside className="auth-showcase">
        <div className="auth-showcase-bg auth-bg-one" />
        <div className="auth-showcase-bg auth-bg-two" />
        <div className="auth-showcase-top">
          <Brand light />
          <Link to="/" className="auth-back-link">← Back to homepage</Link>
        </div>

        <div className="auth-showcase-body">
          <span className="auth-badge"><StarFilled /> {content.badge}</span>
          <h1>{content.title}</h1>
          <p>{content.text}</p>
          <ul className="auth-points">
            {content.points.map((point) => (
              <li key={point}><CheckCircleFilled /> {point}</li>
            ))}
          </ul>

          <div className="auth-showcase-cards">
            <div className="auth-float-card auth-float-live">
              <div className="auth-float-icon"><VideoCameraOutlined /></div>
              <div>
                <strong>Live Workshop</strong>
                <span>Recursion & Binary Trees · 28 joined</span>
              </div>
              <span className="live-pill"><span className="live-dot" /> LIVE</span>
            </div>
            <div className="auth-float-card auth-float-exam">
              <div className="auth-float-icon auth-float-icon-amber"><FileDoneOutlined /></div>
              <div>
                <strong>Midterm submitted</strong>
                <span>Auto-graded · pending 1 short answer</span>
              </div>
            </div>
            <div className="auth-float-card auth-float-people">
              <div className="auth-float-avatars">
                {['Elena Petrova', 'Liam Zhang', 'Aisha Khan', 'Noah Williams'].map((name, index) => (
                  <AvatarBadge
                    key={name}
                    user={{ full_name: name, avatar_color: ['violet', 'indigo', 'rose', 'teal'][index] }}
                    size={30}
                  />
                ))}
              </div>
              <div>
                <strong><TeamOutlined /> Thriving campus community</strong>
                <span>Students, teachers and admins in one place</span>
              </div>
            </div>
          </div>
        </div>

        <div className="auth-showcase-footer">
          <div className="auth-stars">
            {[1, 2, 3, 4, 5].map((item) => <StarFilled key={item} />)}
          </div>
          <p>“StarClass keeps my whole semester organised — I always know what to study next.”</p>
          <span>— Elena Petrova, Computer Science student</span>
        </div>
      </aside>

      <main className="auth-panel">
        <div className="auth-panel-mobile-brand">
          <Brand />
        </div>
        <div className="auth-card">{children}</div>
        <div className="auth-panel-footer">© {new Date().getFullYear()} StarClass Learning · Secure JWT authentication</div>
      </main>
    </div>
  )
}

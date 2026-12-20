import { getInitials } from '../utils/format'

export default function AvatarBadge({ user, size = 36, className = '', style }) {
  const name = user?.full_name || user?.name || '?'
  const color = user?.avatar_color || 'indigo'
  return (
    <span
      className={`avatar-badge avatar-${color} ${className}`}
      style={{ width: size, height: size, fontSize: Math.max(11, Math.round(size * 0.36)), ...style }}
      title={name}
    >
      {getInitials(name)}
    </span>
  )
}

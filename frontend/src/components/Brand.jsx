import { Link } from 'react-router-dom'

export function BrandMark({ size = 38 }) {
  return (
    <span className="brand-mark" style={{ width: size, height: size, borderRadius: size * 0.3 }}>
      <svg viewBox="0 0 48 48" width={size * 0.68} height={size * 0.68} aria-hidden="true">
        <path
          d="M24 3.5c1.9 10.7 5.8 14.6 16.5 16.5C29.8 21.9 25.9 25.8 24 36.5 22.1 25.8 18.2 21.9 7.5 20 18.2 18.1 22.1 14.2 24 3.5Z"
          fill="#fff"
        />
        <circle cx="36.5" cy="34" r="4.2" fill="#FFC857" />
      </svg>
    </span>
  )
}

export default function Brand({ to = '/', size = 38, light = false, hideTextOnMobile = false }) {
  return (
    <Link to={to} className={`brand ${light ? 'brand-light' : ''} ${hideTextOnMobile ? 'brand-compact' : ''}`}>
      <BrandMark size={size} />
      <span className="brand-copy">
        <span className="brand-name">
          StarClass<span className="brand-dot">.</span>
        </span>
        <span className="brand-tagline">SMART LEARNING PLATFORM</span>
      </span>
    </Link>
  )
}

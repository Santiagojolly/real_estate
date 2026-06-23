import { Link, useLocation } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { getStoredUser } from '../../api'
import PillNav from '../PillNav'
import './Navbar.css'

const investorLinks = [
  { path: '/dashboard', label: 'Dashboard', icon: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6' },
  { path: '/growth-zones', label: 'Growth Zones', icon: 'M13 7h8m0 0v8m0-8l-8 8-4-4-6 6' },
  { path: '/infrastructure', label: 'Infrastructure', icon: 'M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4' },
  { path: '/reports', label: 'AI Reports', icon: 'M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z' },
  { path: '/watchlist', label: 'Watchlist', icon: 'M5 5a2 2 0 012-2h10a2 2 0 012 2v16l-7-3.5L5 21V5z' },
]

function LAISLogo() {
  return (
    <svg width="28" height="28" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 4L6 12v8l14 8 14-8v-8L20 4z" fill="url(#lais-grad)" opacity="0.9"/>
      <path d="M6 20v8l14 8 14-8v-8l-14 8-14-8z" fill="url(#lais-grad)" opacity="0.5"/>
      <circle cx="20" cy="16" r="4" fill="#fff" opacity="0.95"/>
      <circle cx="20" cy="16" r="2" fill="#D97706"/>
      <path d="M20 10v-2M20 22v-2M14 16h-2M28 16h-2M15.5 11.5l-1.5-1.5M24.5 11.5l1.5-1.5M15.5 20.5l-1.5 1.5M24.5 20.5l1.5 1.5" stroke="#fff" strokeWidth="1" strokeLinecap="round" opacity="0.7"/>
      <defs>
        <linearGradient id="lais-grad" x1="6" y1="4" x2="34" y2="36" gradientUnits="userSpaceOnUse">
          <stop stopColor="#F59E0B"/>
          <stop offset="1" stopColor="#D97706"/>
        </linearGradient>
      </defs>
    </svg>
  )
}

export default function Navbar({ isAuth = false }: { isAuth?: boolean }) {
  const [scrolled, setScrolled] = useState(false)
  const loc = useLocation()
  const isLanding = loc.pathname === '/'

  useEffect(() => {
    const fn = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', fn)
    return () => window.removeEventListener('scroll', fn)
  }, [])

  // PillNav items for investor pages
  const pillNavItems = investorLinks.map(l => ({ label: l.label, href: l.path }));

  return (
    <nav className={`nav ${scrolled ? 'nav--scrolled' : ''} ${isAuth ? 'nav--auth' : ''} ${!isLanding && !isAuth ? 'nav--solid' : ''}`}>
      <Link to={isAuth ? '/dashboard' : '/'} className="nav__brand">
        <LAISLogo />
        <span className="nav__brand-text">LAIS</span>
      </Link>

      {/* Landing center links */}
      {isLanding && (
        <div className="nav__center">
          <a href="#how">How It Works</a>
          <a href="#features">Features</a>
          <a href="#results">Results</a>
        </div>
      )}

      {/* Investor navigation — PillNav style */}
      {isAuth && (
        <div className="nav__pill-wrap">
          <PillNav
            items={pillNavItems}
            activeHref={loc.pathname}
            baseColor="#f3f4f6"
            pillColor="#ffffff"
            hoveredPillTextColor="#111827"
            pillTextColor="#4b5563"
            initialLoadAnimation={false}
            className="nav__pill-inner"
          />
        </div>
      )}

      <div className="nav__right">
        {isAuth ? (
          <div className="nav__user">
            <Link to="/profile" className="nav__avatar" title="Profile">
              {(() => { const u = getStoredUser(); return u?.fullName?.[0]?.toUpperCase() || u?.email?.[0]?.toUpperCase() || 'U'; })()}
            </Link>
            <Link to="/" className="nav__logout" title="Logout" onClick={() => { localStorage.removeItem('token'); localStorage.removeItem('user'); }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9"/>
              </svg>
            </Link>
          </div>
        ) : (
          <>
            <Link to="/login" className="btn btn-ghost btn-sm">Sign In</Link>
            <Link to="/signup" className="btn btn-primary btn-sm">Start Free →</Link>
          </>
        )}
      </div>
    </nav>
  )
}

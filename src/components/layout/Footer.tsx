import { Link } from 'react-router-dom'
import './Footer.css'

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer__grid">
        <div className="footer__brand">
          <Link to="/" className="footer__logo">
            <svg width="22" height="22" viewBox="0 0 40 40" fill="none">
              <path d="M20 4L6 12v8l14 8 14-8v-8L20 4z" fill="url(#flogo)" opacity="0.9"/>
              <path d="M6 20v8l14 8 14-8v-8l-14 8-14-8z" fill="url(#flogo)" opacity="0.5"/>
              <circle cx="20" cy="16" r="4" fill="#fff" opacity="0.95"/>
              <circle cx="20" cy="16" r="2" fill="#D97706"/>
              <defs><linearGradient id="flogo" x1="6" y1="4" x2="34" y2="36" gradientUnits="userSpaceOnUse"><stop stopColor="#F59E0B"/><stop offset="1" stopColor="#D97706"/></linearGradient></defs>
            </svg>
            <span>LAIS</span>
          </Link>
          <p>Land Acquisition Intelligence System — AI-powered investment intelligence for modern land investors.</p>
        </div>
        <div className="footer__col">
          <h4>Product</h4>
          <a href="#">AI Analysis</a>
          <a href="#">Property Search</a>
          <a href="#">Infrastructure Map</a>
          <a href="#">Reports</a>
        </div>
        <div className="footer__col">
          <h4>Company</h4>
          <a href="#">About</a>
          <a href="#">Careers</a>
          <a href="#">Blog</a>
          <a href="#">Contact</a>
        </div>
        <div className="footer__col">
          <h4>Legal</h4>
          <a href="#">Privacy Policy</a>
          <a href="#">Terms of Service</a>
          <a href="#">Cookie Policy</a>
        </div>
      </div>
      <div className="container footer__bottom">
        <span>© 2026 LAIS Technologies Pvt. Ltd. All rights reserved.</span>
        <div className="footer__social">
          <a href="#" aria-label="Twitter">𝕏</a>
          <a href="#" aria-label="LinkedIn">in</a>
          <a href="#" aria-label="GitHub">GH</a>
        </div>
      </div>
    </footer>
  )
}

import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import MagicBento from '../components/MagicBento'
import PillNav from '../components/PillNav'
import './LandingPage.css'

/* ─── Animated Heading (char-by-char) ─── */
function AnimatedHeading({ text, delay = 200, charDelay = 30 }: { text: string; delay?: number; charDelay?: number }) {
  const [animate, setAnimate] = useState(false)
  useEffect(() => { const t = setTimeout(() => setAnimate(true), delay); return () => clearTimeout(t) }, [delay])

  const lines = text.split('\n')
  let globalIdx = 0

  return (
    <h1 className="hero-heading">
      {lines.map((line, lineIdx) => (
        <span key={lineIdx} className="hero-heading__line">
          {line.split('').map((char, charIdx) => {
            const idx = globalIdx++
            const d = idx * charDelay
            return (
              <span
                key={`${lineIdx}-${charIdx}`}
                className="hero-char"
                style={{
                  transitionDelay: `${d}ms`,
                  opacity: animate ? 1 : 0,
                  transform: animate ? 'translateX(0)' : 'translateX(-18px)',
                }}
              >
                {char === ' ' ? '\u00A0' : char}
              </span>
            )
          })}
          {lineIdx < lines.length - 1 && <br />}
        </span>
      ))}
    </h1>
  )
}

/* ─── FadeIn wrapper ─── */
function FadeIn({ children, delay = 0, duration = 1000 }: { children: React.ReactNode; delay?: number; duration?: number }) {
  const [show, setShow] = useState(false)
  useEffect(() => { const t = setTimeout(() => setShow(true), delay); return () => clearTimeout(t) }, [delay])
  return (
    <div style={{ opacity: show ? 1 : 0, transitionDuration: `${duration}ms` }} className="fade-in-wrap">
      {children}
    </div>
  )
}

/* ─── Main Landing ─── */
export default function LandingPage() {
  return (
    <div className="landing-dark">
      {/* Video Background */}
      <video
        className="landing-dark__video"
        autoPlay
        loop
        muted
        playsInline
      >
        <source src="https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260403_050628_c4e32401-fab4-4a27-b7a8-6e9291cd5959.mp4" type="video/mp4" />
      </video>

      {/* Navbar — PillNav + Auth buttons top right */}
      <div className="landing-dark__nav-wrap">
        <PillNav
          items={[
            { label: 'Home', href: '/' },
            { label: 'How It Works', href: '#how' },
            { label: 'Features', href: '#features' },
            { label: 'Results', href: '#results' },
          ]}
          activeHref="/"
          baseColor="rgba(0,0,0,0.6)"
          pillColor="rgba(255,255,255,0.15)"
          hoveredPillTextColor="#000000"
          pillTextColor="rgba(255,255,255,0.9)"
          initialLoadAnimation={false}
        />
        <div className="landing-dark__auth-btns">
          <Link to="/login" className="landing-dark__btn-glass liquid-glass">Sign In</Link>
          <Link to="/signup" className="landing-dark__btn-primary">Start Free</Link>
        </div>
      </div>

      {/* Hero Content */}
      <div className="landing-dark__hero">
        <div className="landing-dark__hero-grid">
          {/* Left */}
          <div className="landing-dark__hero-left">
            <AnimatedHeading text={"Invest in land\nwith intelligence."} delay={200} charDelay={30} />

            <FadeIn delay={800} duration={1000}>
              <p className="landing-dark__sub">
                We analyze infrastructure, legal risks, and market trends — so you invest with confidence, not guesswork.
              </p>
            </FadeIn>

            <FadeIn delay={1200} duration={1000}>
              <div className="landing-dark__btns">
                <Link to="/search" className="landing-dark__btn-primary">Explore Properties</Link>
              </div>
            </FadeIn>
          </div>

          {/* Right */}
          <div className="landing-dark__hero-right">
            <FadeIn delay={1400} duration={1000}>
              <div className="landing-dark__tag liquid-glass">
                Investing. Building. Advisory.
              </div>
            </FadeIn>
          </div>
        </div>
      </div>

      {/* ═══ BELOW-FOLD SECTIONS ═══ */}
      <div className="landing-dark__sections">
        {/* How It Works */}
        <section className="ld-section" id="how">
          <h2>How It <span className="ld-accent">Works</span></h2>
          <p className="ld-section__sub">From sign-up to full AI investment report in under 2 minutes</p>
          <div className="ld-steps">
            {[
              { n: '1', title: 'Enter Requirements', desc: 'Budget, location, purpose' },
              { n: '2', title: 'AI Analyzes Everything', desc: 'Infrastructure, trends, risks, legal' },
              { n: '3', title: 'Get Your Report', desc: 'Score, ROI forecast, recommendation' },
            ].map((s, i) => (
              <div className="ld-step" key={i}>
                <div className="ld-step__num">{s.n}</div>
                <h3>{s.title}</h3>
                <p>{s.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Features */}
        <section className="ld-section ld-section--dark" id="features">
          <h2>Core <span className="ld-accent">Features</span></h2>
          <MagicBento
            textAutoHide={false}
            enableStars={true}
            enableSpotlight={true}
            enableBorderGlow={true}
            enableTilt={true}
            enableMagnetism={true}
            clickEffect={true}
            spotlightRadius={300}
            particleCount={10}
            glowColor="217, 119, 6"
          />
        </section>

        {/* Results */}
        <section className="ld-section" id="results">
          <h2>Results That <span className="ld-accent">Speak</span></h2>
          <div className="ld-stats">
            <div><strong>10,247</strong><span>Properties Analyzed</span></div>
            <div><strong>524</strong><span>Infra Projects</span></div>
            <div><strong>92%</strong><span>Accuracy</span></div>
            <div><strong>₹840Cr</strong><span>Guided</span></div>
          </div>
          <div className="ld-cta-final">
            <p>Join 2,000+ investors using AI to find high-growth land.</p>
            <Link to="/signup" className="landing-dark__btn-primary" style={{marginTop:'20px',display:'inline-flex'}}>Start Free →</Link>
          </div>
        </section>
      </div>
    </div>
  )
}

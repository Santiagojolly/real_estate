import React, { useState } from 'react';
import { useNavigate, useLocation as useRouterLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { useAnalysis } from '../context/AnalysisContext';
import './DashboardPage.css';

export default function SearchPage() {
  const navigate = useNavigate();
  const routerLocation = useRouterLocation();
  const { runSearch } = useAnalysis();

  const [phase, setPhase] = useState<'input' | 'followup'>('input');
  const [budget, setBudget] = useState('');
  const [location, setLocation] = useState(() => {
    return new URLSearchParams(routerLocation.search).get('location') || '';
  });
  const [purpose, setPurpose] = useState('');

  // Follow-up state
  const [holdingPeriod, setHoldingPeriod] = useState('');
  const [riskTolerance, setRiskTolerance] = useState('');
  const [nearPreference, setNearPreference] = useState('');

  const handleInitialSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPhase('followup');
  };

  const handleFollowupSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const numericBudget = Number(budget) * 100000;
    try {
      runSearch({ budget: numericBudget, location, purpose, size: '10 cents' });
      navigate('/results', { state: { location } });
    } catch (err) {
      console.error('Search failed:', err);
    }
  };

  const resetSearch = () => {
    setPhase('input');
    setBudget('');
    setLocation('');
    setPurpose('');
    setHoldingPeriod('');
    setRiskTolerance('');
    setNearPreference('');
  };

  const pageVariants: import('framer-motion').Variants = {
    initial: { opacity: 0, scale: 0.98 },
    in: { opacity: 1, scale: 1, transition: { duration: 0.4, ease: 'easeOut', staggerChildren: 0.1 } },
    out: { opacity: 0, scale: 1.02, transition: { duration: 0.3 } }
  };



  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="dash">
        <div className="container">
          <AnimatePresence mode="wait">
            {phase === 'input' ? (
              <motion.div 
                key="input" 
                className="dash__input-phase"
                variants={pageVariants}
                initial="initial"
                animate="in"
                exit="out"
              >
              <div className="dash__welcome">
                <h1>What are you looking for?</h1>
                <p>Tell us your requirements. AI will find, rank & analyze the best land opportunities.</p>
              </div>

              <form onSubmit={handleInitialSubmit} className="dash__form-card">
                <div className="dash__form-grid">
                  <div className="dash__field">
                    <label>💰 Budget (₹ Lakhs)</label>
                    <input
                      type="number"
                      placeholder="e.g. 50"
                      value={budget}
                      onChange={(e) => setBudget(e.target.value)}
                      required
                    />
                  </div>
                  <div className="dash__field">
                    <label>📍 Location</label>
                    <input
                      type="text"
                      placeholder="e.g. Kochi"
                      value={location}
                      onChange={(e) => setLocation(e.target.value)}
                      required
                    />
                  </div>
                  <div className="dash__field">
                    <label>🎯 Purpose</label>
                    <select
                      value={purpose}
                      onChange={(e) => setPurpose(e.target.value)}
                      required
                    >
                      <option value="">Select...</option>
                      <option value="Investment">Investment</option>
                      <option value="Residential Construction">Residential Construction</option>
                      <option value="Commercial">Commercial</option>
                      <option value="Agricultural">Agricultural</option>
                    </select>
                  </div>
                </div>
                <button type="submit" className="btn btn-primary btn-xl btn-block">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
                  </svg>
                  Continue → AI Follow-up
                </button>
              </form>
              </motion.div>
            ) : (
              <motion.div 
                key="followup" 
                className="dash__followup-phase"
                variants={pageVariants}
                initial="initial"
                animate="in"
                exit="out"
              >
              <div className="dash__ai-thinking">
                <div className="dash__ai-avatar">🤖</div>
                <div>
                  <h2>AI Requirement Understanding</h2>
                  <p>I need a few more details to find the best matches for you.</p>
                </div>
              </div>
              <form onSubmit={handleFollowupSubmit} className="dash__followup-card">
                <div className="dash__fq">
                  <span className="dash__fq-num">Q1</span>
                  <div className="dash__fq-body">
                    <label>What is your holding period?</label>
                    <div className="dash__fq-options">
                      {['1-2 years', '3-5 years', '5-10 years', '10+ years'].map((o) => (
                        <button
                          key={o}
                          type="button"
                          className={`dash__fq-opt ${holdingPeriod === o ? 'dash__fq-opt--active' : ''}`}
                          onClick={() => setHoldingPeriod(o)}
                        >
                          {o}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="dash__fq">
                  <span className="dash__fq-num">Q2</span>
                  <div className="dash__fq-body">
                    <label>Risk tolerance?</label>
                    <div className="dash__fq-options">
                      {['Low - Safety first', 'Medium - Balanced', 'High - Max returns'].map((o) => (
                        <button
                          key={o}
                          type="button"
                          className={`dash__fq-opt ${riskTolerance === o ? 'dash__fq-opt--active' : ''}`}
                          onClick={() => setRiskTolerance(o)}
                        >
                          {o}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="dash__fq">
                  <span className="dash__fq-num">Q3</span>
                  <div className="dash__fq-body">
                    <label>Any proximity preference?</label>
                    <div className="dash__fq-options">
                      {['Near Metro/Transport', 'Near Schools', 'Near Airport', 'Near IT Parks', 'No preference'].map((o) => (
                        <button
                          key={o}
                          type="button"
                          className={`dash__fq-opt ${nearPreference === o ? 'dash__fq-opt--active' : ''}`}
                          onClick={() => setNearPreference(o)}
                        >
                          {o}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="dash__fq-summary">
                  <h4>📋 Your Profile</h4>
                  <div className="dash__fq-summary-grid">
                    <span>Budget: ₹{budget}L</span>
                    <span>Location: {location}</span>
                    <span>Purpose: {purpose}</span>
                    <span>Holding: {holdingPeriod || '—'}</span>
                    <span>Risk: {riskTolerance || '—'}</span>
                  </div>
                </div>
                <div className="dash__followup-actions">
                  <button type="button" className="btn btn-ghost btn-sm" onClick={resetSearch}>
                    ← Back
                  </button>
                  <button
                    type="submit"
                    className="btn btn-primary btn-xl"
                    disabled={!holdingPeriod || !riskTolerance}
                    style={{ flex: 1 }}
                  >
                    🚀 Find Properties with AI
                  </button>
                </div>
              </form>
            </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
    </PageWrapper>
  );
}

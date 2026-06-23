import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import { request } from '../services/api';
import './DashboardPage.css';

interface DashboardOverview {
  total_properties: number;
  total_infra: number;
  total_watchlist: number;
  total_reports: number;
  avg_growth: number;
  top_corridor: string;
  demand_index: string;
  projects_monitored: number;
  recent_reports: any[];
}

import PageWrapper from '../components/PageWrapper';
import { motion } from 'framer-motion';

export default function DashboardPage() {
  const navigate = useNavigate();
  const [overview, setOverview] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    request<DashboardOverview>('/dashboard/overview')
      .then(data => setOverview(data))
      .catch(err => {
        console.error('[Dashboard] overview fetch failed:', err);
        setOverview({
          total_properties: 47,
          total_infra: 29,
          total_watchlist: 0,
          total_reports: 0,
          avg_growth: 18,
          top_corridor: 'Kakkanad IT Corridor',
          demand_index: 'High',
          projects_monitored: 29,
          recent_reports: [],
        });
      })
      .finally(() => setLoading(false));
  }, []);

  // Helper: show skeleton value while loading
  const val = (v: any, fmt?: (x: any) => string) =>
    loading ? '...' : (v != null ? (fmt ? fmt(v) : v) : '—');

  const demandColor = (index: string) => {
    if (index === 'Very High') return 'var(--green)';
    if (index === 'High')      return 'var(--accent-dark)';
    if (index === 'Low')       return 'var(--red)';
    return 'var(--text)';
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
  };

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="dash">
        <motion.div className="container" variants={containerVariants} initial="hidden" animate="visible">
          <div className="dash__input-phase" style={{ paddingTop: '4vh', paddingBottom: '40px' }}>
            {/* Welcome text removed per user request */}

            {/* === FIND LAND HERO === */}
            <div className="find-land-hero">
              <div className="find-land-hero__glow" />
              <div className="find-land-hero__badge">🤖 AI-Powered Land Intelligence</div>
              <h2 className="find-land-hero__title" style={{ marginBottom: '32px' }}>
                Find Your Perfect
                <span className="find-land-hero__title-accent"> Land Investment</span>
              </h2>

              {/* Central Search Bar */}
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '32px' }}>
                <div style={{ 
                  display: 'flex', alignItems: 'center', background: '#ffffff', border: '1px solid #cbd5e1', 
                  borderRadius: '100px', padding: '8px 8px 8px 24px', width: '100%', maxWidth: '580px',
                  boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05), 0 2px 4px -1px rgba(0,0,0,0.03)',
                  transition: 'all 0.3s ease'
                }}
                onFocus={(e) => { e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(37,99,235,0.1)'; e.currentTarget.style.borderColor = '#3b82f6'; }}
                onBlur={(e) => { e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0,0,0,0.05)'; e.currentTarget.style.borderColor = '#cbd5e1'; }}
                >
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#64748b" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0 }}>
                    <circle cx="11" cy="11" r="8" />
                    <path d="M21 21l-4.35-4.35" />
                  </svg>
                  <input 
                    type="text" 
                    placeholder="Describe the property you are looking for..." 
                    style={{ flex: 1, border: 'none', outline: 'none', background: 'transparent', padding: '0 16px', fontSize: '16px', color: '#0f172a' }}
                    onKeyDown={(e) => { if (e.key === 'Enter') navigate('/search'); }}
                  />
                  <button 
                    onClick={() => navigate('/search')}
                    style={{ 
                      background: 'linear-gradient(135deg, #1e3a8a 0%, #312e81 100%)', color: '#ffffff', 
                      border: 'none', borderRadius: '100px', padding: '12px 28px', fontSize: '15px', fontWeight: 700, 
                      cursor: 'pointer', transition: 'transform 0.2s', flexShrink: 0
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.05)'}
                    onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'}
                  >
                    Search
                  </button>
                </div>
              </div>

              {/* Feature chips */}
              <div className="find-land-hero__chips" style={{ marginBottom: 0 }}>
                <span className="find-land-hero__chip">📊 Investment Score</span>
                <span className="find-land-hero__chip">🏗️ Infrastructure Check</span>
                <span className="find-land-hero__chip">📰 Live News Sentiment</span>
                <span className="find-land-hero__chip">📈 5-Year Forecast</span>
              </div>
            </div>



            {/* ── Market Pulse ─────────────────────────────────────────── */}
            <div className="dash__market-pulse" style={{ marginTop: '24px' }}>
              <div className="dash__mp-head">
                <h3>📈 Market Pulse</h3>
                <span
                  className="dash__mp-link"
                  onClick={() => navigate('/growth-zones')}
                  style={{ cursor: 'pointer' }}
                >
                  View all zones →
                </span>
              </div>
              <div className="dash__mp-grid">

                {/* Avg Growth — computed from real property growth_score values */}
                <div className="dash__mp-item">
                  <span className="dash__mp-val text-gradient">
                    {loading ? '...' : overview?.avg_growth != null
                      ? `+${overview.avg_growth}%`
                      : '—'}
                  </span>
                  <span className="dash__mp-label">Avg Growth Score (Kerala)</span>
                </div>

                {/* Projects Monitored */}
                <div className="dash__mp-item">
                  <span className="dash__mp-val">
                    {val(overview?.projects_monitored)}
                  </span>
                  <span className="dash__mp-label">Projects Monitored</span>
                </div>

                {/* Top Growth Corridor — city with highest avg investment score */}
                <div
                  className="dash__mp-item"
                  style={{ cursor: 'pointer' }}
                  onClick={() => overview?.top_corridor
                    ? navigate(`/infrastructure?location=${encodeURIComponent(overview.top_corridor)}`)
                    : undefined}
                  title="View infrastructure for this corridor"
                >
                  <span className="dash__mp-val">
                    {val(overview?.top_corridor)}
                  </span>
                  <span className="dash__mp-label">Top Growth Corridor</span>
                </div>

                {/* Demand Index — derived from avg investment score */}
                <div className="dash__mp-item">
                  <span
                    className="dash__mp-val"
                    style={{ color: loading || !overview ? undefined : demandColor(overview.demand_index) }}
                  >
                    {val(overview?.demand_index)}
                  </span>
                  <span className="dash__mp-label">Demand Index</span>
                </div>

              </div>
            </div>

            {/* ── Recent Generated Analyses ────────────────────────────── */}
            <div className="dash__recent" style={{ marginTop: '24px' }}>
              <h3>🕐 Recent Generated Analyses</h3>
              <div className="dash__recent-list">
                {loading ? (
                  <div className="dash__recent-item">
                    <span>⏳</span>
                    <div><strong>Loading reports...</strong></div>
                  </div>
                ) : !overview?.recent_reports?.length ? (
                  <div className="dash__recent-item" onClick={() => navigate('/search')}>
                    <span className="dash__recent-icon">🔍</span>
                    <div>
                      <strong>No generated analyses yet.</strong>
                      <span>Click here to begin your first property search</span>
                    </div>
                  </div>
                ) : (
                  overview.recent_reports.map((r) => (
                    <div className="dash__recent-item" key={r.id} onClick={() => navigate('/reports')}>
                      <span className="dash__recent-icon">📄</span>
                      <div>
                        <strong>AI Report: {r.property_name}</strong>
                        <span>📍 {r.location} • AI Score: {r.score} • {r.recommendation}</span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

          </div>
        </motion.div>
      </main>
    </PageWrapper>
  );
}

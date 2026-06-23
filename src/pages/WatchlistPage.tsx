import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { useProperties } from '../context/PropertyContext';
import { formatPrice } from '../components/PropertyCard';
import SkeletonCard from '../components/SkeletonCard';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import './InnerPages.css';

export default function WatchlistPage() {
  const navigate = useNavigate();
  const {
    watchlist,
    properties,
    loadingWatchlist,
    error,
    fetchWatchlist,
    fetchProperties,
    removeFromWatchlist,
  } = useProperties();

  // Local state to track functional alert bell toggles
  const [alertsDisabled, setAlertsDisabled] = useState<Record<string, boolean>>({});

  useEffect(() => {
    fetchWatchlist();
    fetchProperties();
  }, [fetchWatchlist, fetchProperties]);

  const handleRemove = async (id: string) => {
    if (!window.confirm('Are you sure you want to remove this property from your watchlist?')) return;
    try {
      await removeFromWatchlist(id);
    } catch (err) {
      console.error('Failed to remove watchlist item:', err);
    }
  };

  const toggleAlert = (id: string) => {
    setAlertsDisabled((prev) => ({
      ...prev,
      [id]: !prev[id],
    }));
  };

  const handleRetry = () => {
    fetchWatchlist();
    fetchProperties();
  };

  // Summary Metrics calculations
  const totalTracked = watchlist.length;
  const activeAlertsCount = watchlist.filter((w) => !alertsDisabled[w.id]).length;

  // Calculate dynamic average change in scores from text strings like "+8" or "-3"
  const avgChangeVal = () => {
    if (watchlist.length === 0) return 0;
    const totalChange = watchlist.reduce((sum, w) => {
      const val = parseInt(w.score_change || '0', 10);
      return sum + (isNaN(val) ? 0 : val);
    }, 0);
    return totalChange / watchlist.length;
  };

  const getBestScore = () => {
    if (watchlist.length === 0) return 0;
    const scores = watchlist.map((w) => {
      const matchedProp = properties.find((p) => p.id === w.property_id || p.title === w.property);
      return matchedProp?.investment_score || 50;
    });
    return Math.max(...scores);
  };

  const averageChange = avgChangeVal();
  const bestScore = getBestScore();

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="inner-page">
        <div className="container">
          <div className="inner-header animate-fade">
            <div>
              <h1>📌 Watchlist</h1>
              <p>Track price changes and get alerts for your saved properties</p>
            </div>
            <Link to="/search" className="btn btn-primary btn-sm">
              + Add Property
            </Link>
          </div>

          {error && (
            <div style={{ marginTop: '20px' }}>
              <ErrorState message={error} onRetry={handleRetry} />
            </div>
          )}

          {!error && (
            <>
              {loadingWatchlist ? (
                <div className="watchlist-list animate-fade">
                  {Array.from({ length: 3 }).map((_, idx) => <SkeletonCard key={idx} />)}
                </div>
              ) : watchlist.length === 0 ? (
                <EmptyState
                  title="No properties in watchlist"
                  description="Start by finding properties using AI analysis and save the ones you want to track."
                  actionText="Go to Search"
                  actionPath="/search"
                  icon="📌"
                />
              ) : (
                <div className="watchlist-list animate-fade">
                  {watchlist.map((w) => {
                    const matchedProp = properties.find(
                      (p) => p.id === w.property_id || p.title === w.property
                    );
                    const score = matchedProp?.investment_score || 50;

                    const scoreChangeStr = w.score_change || '0';
                    const isPositive = !scoreChangeStr.startsWith('-');
                    const isZero = scoreChangeStr === '0';
                    const changeTagClass = isZero ? 'tag-amber' : isPositive ? 'tag-green' : 'tag-red';
                    const alertOn = !alertsDisabled[w.id];

                    return (
                      <div className="watch-card" key={w.id}>
                        <div className="watch-card__score">{score}</div>
                        <div className="watch-card__info">
                          <h3>{w.property}</h3>
                          <span className="watch-card__loc">📍 {w.location}</span>
                        </div>
                        <div className="watch-card__price">
                          <span className="watch-card__price-val">{formatPrice(w.price)}</span>
                          <span className={`watch-card__change tag ${changeTagClass}`}>
                            {scoreChangeStr} Score change
                          </span>
                        </div>
                        <div className="watch-card__actions">
                          <button
                            className={`watch-card__alert-btn ${alertOn ? 'watch-card__alert-btn--on' : ''}`}
                            onClick={() => toggleAlert(w.id)}
                            title={alertOn ? 'Alerts ON' : 'Alerts OFF'}
                          >
                            🔔
                          </button>
                          <button
                            className="btn btn-outline btn-sm"
                            onClick={() => {
                              if (w.property_id) {
                                navigate(`/property/${w.property_id}`);
                              } else {
                                navigate('/search');
                              }
                            }}
                          >
                            Details
                          </button>
                          <button
                            className="btn btn-ghost btn-sm watch-card__remove"
                            onClick={() => handleRemove(w.id)}
                            title="Remove from watchlist"
                          >
                            ✕
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}

              {watchlist.length > 0 && !loadingWatchlist && (
                <div className="watchlist-summary animate-fade">
                  <h3>📊 Watchlist Insights</h3>
                  <div className="ws-grid">
                    <div className="ws-item">
                      <span className="ws-val">{totalTracked}</span>
                      <span className="ws-label">Properties Tracked</span>
                    </div>
                    <div className="ws-item">
                      <span className="ws-val">{activeAlertsCount}</span>
                      <span className="ws-label">Active Alerts</span>
                    </div>
                    <div className="ws-item">
                      <span className="ws-val text-gradient">
                        {averageChange >= 0 ? '+' : ''}
                        {averageChange.toFixed(1)}
                      </span>
                      <span className="ws-label">Avg Score change</span>
                    </div>
                    <div className="ws-item">
                      <span className="ws-val">{bestScore}</span>
                      <span className="ws-label">Best AI Score</span>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </PageWrapper>
  );
}

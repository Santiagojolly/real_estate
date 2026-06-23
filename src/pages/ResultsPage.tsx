import { Link, useLocation, useNavigate } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { useAnalysis } from '../context/AnalysisContext';
import { PropertyCard } from '../components/PropertyCard';
import LoadingScreen from '../components/LoadingScreen';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import './DashboardPage.css';

export default function ResultsPage() {
  const navigate = useNavigate();
  const locationState = useLocation().state as { location?: string } | null;
  const targetLocation = locationState?.location || 'your selected location';

  const { searchResults, loading, error, runSearch } = useAnalysis();

  const handleRetry = () => {
    if (locationState?.location) {
      runSearch({
        budget: 5000000,
        location: locationState.location,
        purpose: 'Investment',
        size: '10 Cents',
      });
    } else {
      navigate('/search');
    }
  };

  if (loading) {
    return <LoadingScreen location={targetLocation} />;
  }

  if (error) {
    return (
      <PageWrapper className="page">
        <Navbar isAuth />
        <main className="dash">
          <div className="container" style={{ marginTop: '40px' }}>
            <ErrorState message={error} onRetry={handleRetry} />
          </div>
        </main>
      </PageWrapper>
    );
  }

  if (!searchResults) {
    return (
      <PageWrapper className="page">
        <Navbar isAuth />
        <main className="dash">
          <div className="container" style={{ marginTop: '40px' }}>
            <EmptyState
              title="No Analysis Active"
              description="Please input your search parameters on the Search page to run AI property analysis."
              actionText="Go to Search"
              actionPath="/search"
            />
          </div>
        </main>
      </PageWrapper>
    );
  }

  const results = searchResults.all_properties || [];

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="dash">
        <div className="container animate-fade">
          <div className="dash__results">
            <div className="dash__results-head" style={{ marginBottom: '40px', borderBottom: '1px solid #e2e8f0', paddingBottom: '24px' }}>
              <div>
                <h1 style={{ 
                  margin: '0 0 8px 0', fontSize: '32px', fontWeight: 800, color: '#0f172a', letterSpacing: '-0.02em',
                  display: 'flex', alignItems: 'center', gap: '12px'
                }}>
                  <span style={{ fontSize: '36px' }}>✨</span> 
                  AI Found {results.length} Properties in {searchResults.property?.location || targetLocation}
                </h1>
                <p style={{ margin: 0, fontSize: '16px', color: '#64748b', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ color: '#3b82f6' }}>🎯</span> Ranked by AI Score • <span style={{ color: '#10b981' }}>💰</span> Fair pricing analyzed • <span style={{ color: '#8b5cf6' }}>🏗️</span> Infrastructure included
                </p>
              </div>
              <div className="dash__results-actions">
                <button 
                  className="btn btn-outline btn-sm" 
                  onClick={() => navigate('/search')}
                  style={{ borderRadius: '12px', fontWeight: 600, color: '#475569', border: '1px solid #cbd5e1' }}
                >
                  ← New Search
                </button>
                <Link 
                  to="/watchlist" 
                  className="btn btn-ghost btn-sm"
                  style={{ borderRadius: '12px', fontWeight: 600, color: '#0f172a', background: '#f8fafc' }}
                >
                  📌 Watchlist
                </Link>
              </div>
            </div>

            {/* Executive Summary Banner */}
            {searchResults.executive_summary && (
              <div style={{ 
                marginBottom: '40px', padding: '24px 32px', borderRadius: '24px', 
                background: 'linear-gradient(135deg, #eff6ff 0%, #f5f3ff 100%)',
                border: '1px solid #e0e7ff', display: 'flex', gap: '20px', alignItems: 'flex-start',
                boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02)'
              }}>
                <div style={{ 
                  width: '56px', height: '56px', borderRadius: '16px', background: '#ffffff',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '28px', flexShrink: 0,
                  boxShadow: '0 2px 4px rgba(0,0,0,0.05)'
                }}>🤖</div>
                <div>
                  <h3 style={{ margin: '0 0 8px 0', fontSize: '16px', fontWeight: 800, color: '#1e40af', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                    AI Executive Summary
                  </h3>
                  <p style={{ margin: 0, fontSize: '16px', color: '#334155', lineHeight: 1.6, fontWeight: 500 }}>
                    {searchResults.executive_summary}
                  </p>
                </div>
              </div>
            )}

            {results.length === 0 ? (
              <EmptyState
                title="No Matching Properties"
                description="We couldn't find any listings matching your criteria in this area. Try searching with a different budget or location."
                actionText="Try Another Search"
                actionPath="/search"
              />
            ) : (
              <div className="dash__results-list">
                {results.map((p: any, idx: number) => (
                  <PropertyCard
                    key={p.id}
                    property={p}
                    rank={idx + 1}
                  />
                ))}
              </div>
            )}
          </div>
        </div>
      </main>
    </PageWrapper>
  );
}

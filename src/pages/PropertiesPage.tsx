import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { request } from '../services/api';
import { formatPrice } from '../components/PropertyCard';
import SkeletonCard from '../components/SkeletonCard';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import './PropertiesPage.css';

export default function PropertiesPage() {
  const [properties, setProperties] = useState<any[]>([]);
  const [loadingProperties, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchProperties = () => {
    setLoading(true);
    setError(null);
    request<any[]>('/properties/')
      .then(setProperties)
      .catch((err) => setError(err.message || 'Failed to fetch properties'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchProperties();
  }, []);

  const handleRetry = () => {
    fetchProperties();
  };

  return (
    <PageWrapper className="inner-page">
      <Navbar isAuth />
      <main className="props">
        <div className="container">
          <div className="props__header animate-fade">
            <div>
              <h1>AI-Matched Properties</h1>
              <p>{properties.length} properties in database • Sorted by AI Score</p>
            </div>
            <Link to="/search" className="btn btn-outline btn-sm">
              ← New Search
            </Link>
          </div>

          {error && (
            <div style={{ marginTop: '20px' }}>
              <ErrorState message={error} onRetry={handleRetry} />
            </div>
          )}

          {!error && (
            <div className="props__grid animate-fade">
              {loadingProperties ? (
                Array.from({ length: 6 }).map((_, idx) => <SkeletonCard key={idx} />)
              ) : properties.length === 0 ? (
                <div style={{ gridColumn: '1 / -1' }}>
                  <EmptyState
                    title="No Properties In Database"
                    description="There are currently no ingested properties matching Kochi or other zones. Start by running an AI analysis to trigger automatic scraping."
                    actionText="Go to Search"
                    actionPath="/search"
                    icon="🏡"
                  />
                </div>
              ) : (
                properties.map((p) => {
                  const score = p.investment_score || 50;
                  const roiPercent = p.roi_forecast ? `+${p.roi_forecast}%` : '12%';

                  return (
                    <Link to={`/property/${p.id}`} className="pcard animate-fade" key={p.id}>
                      <div className="pcard__top">
                        <span className="pcard__score">{score}</span>
                        <span className="pcard__roi">{roiPercent} ROI</span>
                      </div>
                      <div className="pcard__body">
                        <h3>{p.title}</h3>
                        <p className="pcard__loc">📍 {p.location}</p>
                        <div className="pcard__meta">
                          <span>{p.area || 'Size N/A'}</span>
                          <span className="pcard__growth">Growth: {p.growth_score || 50}%</span>
                        </div>
                        <div className="pcard__bottom">
                          <span className="pcard__price">{formatPrice(p.price)}</span>
                          <span className="pcard__link">View Details →</span>
                        </div>
                      </div>
                    </Link>
                  );
                })
              )}
            </div>
          )}
        </div>
      </main>
    </PageWrapper>
  );
}

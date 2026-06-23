import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { reportService } from '../services/reportService';
import { useAnalysis } from '../context/AnalysisContext';
import SkeletonCard from '../components/SkeletonCard';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import './InnerPages.css';

export default function AIReportsPage() {
  const navigate = useNavigate();
  const { setSearchResults, setSelectedProperty } = useAnalysis();

  const [reports, setReports] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchReports = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await reportService.getReports();
      setReports(data || []);
    } catch (err: any) {
      console.error('[Reports] Fetch failed:', err.message);
      setError(err.message || 'Failed to fetch reports. Make sure backend is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReports();
  }, []);

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this report?')) return;
    try {
      await reportService.deleteReport(id);
      setReports((prev) => prev.filter((r) => r.id !== id));
    } catch (err: any) {
      console.error('Delete failed:', err);
      alert(err.message || 'Failed to delete report');
    }
  };

  const handleViewReport = (report: any) => {
    if (report.report_data) {
      setSearchResults(report.report_data);
      if (report.report_data.property) {
        setSelectedProperty(report.report_data.property);
      }
      navigate('/results');
    } else {
      // If no report_data, navigate to search page to generate one
      navigate('/search');
    }
  };

  const formatDate = (dateStr: string) => {
    if (!dateStr) return 'N/A';
    try {
      const d = new Date(dateStr);
      return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit' });
    } catch {
      return dateStr;
    }
  };

  const avgScore = reports.length > 0 ? Math.round(reports.reduce((s, r) => s + (r.score || 0), 0) / reports.length) : 0;
  const strongOpps = reports.filter((r) => (r.score || 0) >= 85).length;

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="inner-page">
        <div className="container">
          <div className="inner-header animate-fade">
            <div>
              <h1>📄 AI Reports</h1>
              <p>All generated investment analysis reports for Kerala properties</p>
            </div>
            <Link to="/search" className="btn btn-primary btn-sm">
              + Generate New Report
            </Link>
          </div>

          {error && (
            <div style={{ marginTop: '20px' }}>
              <ErrorState message={error} onRetry={fetchReports} />
            </div>
          )}

          {!error && (
            <>
              <div className="reports-list animate-fade">
                {loading ? (
                  Array.from({ length: 3 }).map((_, idx) => <SkeletonCard key={idx} />)
                ) : reports.length === 0 ? (
                  <EmptyState
                    title="No Generated Reports"
                    description="You have not generated any land intelligence reports yet. Start by defining requirements on the Search page."
                    actionText="Generate Report"
                    actionPath="/search"
                    icon="📄"
                  />
                ) : (
                  reports.map((r) => {
                    const score = r.score || 50;
                    const recommendation = r.recommendation || 'N/A';
                    return (
                      <div className="report-card" key={r.id} onClick={() => handleViewReport(r)} style={{ cursor: 'pointer' }}>
                        <div className="report-card__score">
                          <span className="report-card__score-val">{score}</span>
                          <span className="report-card__score-lbl">AI</span>
                        </div>
                        <div className="report-card__info">
                          <h3>{r.property_name}</h3>
                          <span className="report-card__loc">📍 {r.location}</span>
                          <span className="report-card__date">{formatDate(r.created_at)}</span>
                        </div>
                        <div className="report-card__right" onClick={(e) => e.stopPropagation()}>
                          <span
                            className={`tag ${
                              recommendation.toLowerCase().includes('strong buy') || recommendation.toLowerCase() === 'buy'
                                ? 'tag-green'
                                : recommendation.toLowerCase().includes('caution') || recommendation.toLowerCase() === 'hold'
                                ? 'tag-amber'
                                : 'tag-red'
                            }`}
                          >
                            {recommendation}
                          </span>
                          <button className="btn btn-outline btn-sm" onClick={() => handleViewReport(r)}>
                            View
                          </button>
                          <button
                            className="btn btn-ghost btn-sm"
                            onClick={(e) => handleDelete(r.id, e)}
                            style={{ color: 'var(--red)', fontSize: '16px', marginLeft: '6px' }}
                            title="Delete report"
                          >
                            ✕
                          </button>
                        </div>
                      </div>
                    );
                  })
                )}
              </div>

              {reports.length > 0 && !loading && (
                <div className="reports-summary animate-fade">
                  <div className="rs-item">
                    <span className="rs-val">{reports.length}</span>
                    <span className="rs-label">Total Reports</span>
                  </div>
                  <div className="rs-item">
                    <span className="rs-val">{strongOpps}</span>
                    <span className="rs-label">Strong Opportunities</span>
                  </div>
                  <div className="rs-item">
                    <span className="rs-val">{avgScore}</span>
                    <span className="rs-label">Avg AI Score</span>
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

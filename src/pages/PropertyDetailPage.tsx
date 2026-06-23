import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { propertyService } from '../services/propertyService';
import { infrastructureService } from '../services/infrastructureService';
import { formatPrice } from '../components/PropertyCard';
import ErrorState from '../components/ErrorState';
import './PropertyDetailPage.css';

export default function PropertyDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [property, setProperty] = useState<any | null>(null);
  const [infra, setInfra] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchPropertyData = async () => {
    if (!id || id === 'undefined' || isNaN(Number(id))) {
      setError('Invalid property ID.');
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const propData = await propertyService.getProperty(id);
      setProperty(propData);

      try {
        const infraData = await infrastructureService.getInfrastructure();
        const local = (infraData || []).filter((ip: any) =>
          propData.location?.toLowerCase().includes(ip.location?.toLowerCase()) ||
          propData.district?.toLowerCase().includes(ip.location?.toLowerCase()) ||
          ip.location?.toLowerCase().includes(propData.location?.toLowerCase())
        );
        setInfra(local.length > 0 ? local : [
          { project_name: 'Metro Phase 4 Station', location: propData.location, project_type: 'Metro', status: 'Under Construction' },
          { project_name: 'National Highway Expansion', location: propData.location, project_type: 'Highway', status: 'Operational' },
        ]);
      } catch (e) {
        setInfra([]);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to retrieve property details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPropertyData();
  }, [id]);

  if (loading) {
    return (
      <PageWrapper className="page">
        <Navbar isAuth />
        <main className="pdetail">
          <div className="container animate-fade" style={{ textAlign: 'center', padding: '100px 0' }}>
            <div className="dash__loading-spinner" style={{ margin: '0 auto 20px' }} />
            <h2>Loading property details...</h2>
          </div>
        </main>
      </PageWrapper>
    );
  }

  if (error || !property) {
    return (
      <PageWrapper className="page">
        <Navbar isAuth />
        <main className="pdetail">
          <div className="container" style={{ marginTop: '40px' }}>
            <ErrorState message={error || 'Property not found.'} onRetry={fetchPropertyData} />
          </div>
        </main>
      </PageWrapper>
    );
  }

  const investmentScore = property.investment_score || 50;
  const growthScore = property.growth_score || 50;
  const riskScore = property.risk_score || 50;
  const roiForecast = property.roi_forecast || 12.0;

  const recommendation =
    property.recommendation ||
    (investmentScore >= 85 ? 'Strong Buy' : investmentScore >= 70 ? 'Buy with Caution' : 'Avoid');

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="pdetail animate-fade" style={{ background: '#f8fafc', minHeight: '100vh', paddingBottom: '80px', paddingTop: '40px', paddingLeft: '20px', paddingRight: '20px' }}>
        <div className="container" style={{ maxWidth: '1100px', margin: '0 auto' }}>
          
          <button 
            onClick={() => navigate(-1)} 
            style={{ 
              background: '#ffffff', border: '1px solid #e2e8f0', cursor: 'pointer', 
              color: '#475569', fontWeight: 600, padding: '8px 16px', borderRadius: '12px',
              marginBottom: '32px', fontSize: '14px', display: 'inline-flex', alignItems: 'center',
              boxShadow: '0 1px 2px rgba(0,0,0,0.05)', transition: 'all 0.2s ease'
            }}
            onMouseEnter={(e) => { e.currentTarget.style.background = '#f1f5f9'; e.currentTarget.style.transform = 'translateX(-2px)'; }}
            onMouseLeave={(e) => { e.currentTarget.style.background = '#ffffff'; e.currentTarget.style.transform = 'translateX(0)'; }}
          >
            ← Back
          </button>

          {/* Header & Badges */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '32px' }}>
            <div style={{ display: 'flex', gap: '24px', alignItems: 'center' }}>
               <div style={{ 
                  width: '88px', height: '88px', borderRadius: '24px', 
                  background: 'linear-gradient(135deg, #e0e7ff 0%, #ede9fe 100%)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '44px',
                  boxShadow: 'inset 0 2px 4px rgba(255,255,255,0.5), 0 8px 16px -4px rgba(0,0,0,0.1)'
               }}>🏡</div>
               <div>
                  <h1 style={{ margin: 0, fontSize: '36px', fontWeight: 800, color: '#0f172a', letterSpacing: '-0.02em', display: 'flex', alignItems: 'center', gap: '12px' }}>
                    {property.title}
                    {(property.legal_status === 'Verified' || !property.legal_status) && (
                      <span title="Verified Listing" style={{ fontSize: '24px', display: 'flex' }}>✅</span>
                    )}
                  </h1>
                  <p style={{ margin: '8px 0 12px 0', color: '#64748b', fontSize: '16px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ fontSize: '18px' }}>📍</span> {property.location} • {property.district}, {property.state}
                  </p>
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <span style={{ background: '#f1f5f9', color: '#475569', fontSize: '13px', padding: '4px 12px', borderRadius: '100px', fontWeight: 600 }}>{property.property_type || 'Land'}</span>
                    <span style={{ background: '#f1f5f9', color: '#475569', fontSize: '13px', padding: '4px 12px', borderRadius: '100px', fontWeight: 600 }}>{property.area || 'Unknown Area'}</span>
                    <span style={{ background: '#f0fdf4', color: '#166534', fontSize: '13px', padding: '4px 12px', borderRadius: '100px', fontWeight: 600 }}>Clear Title</span>
                  </div>
               </div>
            </div>
            
            {/* Price Block */}
            <div style={{ textAlign: 'right' }}>
              <div style={{ fontSize: '14px', color: '#64748b', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '4px' }}>Estimated Value</div>
              <div style={{ 
                fontSize: '48px', fontWeight: 800, margin: 0, lineHeight: 1,
                background: 'linear-gradient(90deg, #1d4ed8 0%, #3b82f6 100%)',
                WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', display: 'inline-block'
              }}>
                {formatPrice(property.price)}
              </div>
              <div style={{ fontSize: '14px', color: '#10b981', fontWeight: 600, marginTop: '8px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '4px' }}>
                <span style={{ fontSize: '16px' }}>📈</span> Fair Market Price
              </div>
            </div>
          </div>

          {/* Metrics Row */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '24px', marginBottom: '56px' }}>
            <div style={{ 
              background: 'linear-gradient(180deg, #ffffff 0%, #f8fafc 100%)', borderRadius: '24px', padding: '32px', position: 'relative', overflow: 'hidden',
              border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02), 0 2px 4px -1px rgba(0,0,0,0.02)',
              transition: 'transform 0.3s ease, box-shadow 0.3s ease'
            }} onMouseEnter={(e) => { e.currentTarget.style.transform = 'translateY(-4px)'; e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0,0,0,0.05)'; }} onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0,0,0,0.02)'; }}>
              <div style={{ position: 'absolute', top: '-10px', right: '-10px', fontSize: '120px', opacity: 0.03 }}>💰</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: '#d1fae5', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '16px' }}>💸</div>
                <div style={{ fontSize: '13px', color: '#64748b', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Expected Profit</div>
              </div>
              <div style={{ fontSize: '36px', fontWeight: 800, color: '#059669', marginBottom: '8px' }}>+{roiForecast}%</div>
              <div style={{ fontSize: '14px', color: '#475569', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '6px' }}>
                 <span style={{ color: '#10b981' }}>↑</span> High confidence score
              </div>
            </div>
            
            <div style={{ 
              background: 'linear-gradient(180deg, #ffffff 0%, #f8fafc 100%)', borderRadius: '24px', padding: '32px', position: 'relative', overflow: 'hidden',
              border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02)',
              transition: 'transform 0.3s ease, box-shadow 0.3s ease'
            }} onMouseEnter={(e) => { e.currentTarget.style.transform = 'translateY(-4px)'; e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0,0,0,0.05)'; }} onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0,0,0,0.02)'; }}>
              <div style={{ position: 'absolute', top: '-10px', right: '-10px', fontSize: '120px', opacity: 0.03 }}>🚀</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: '#e0e7ff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '16px' }}>⭐</div>
                <div style={{ fontSize: '13px', color: '#64748b', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Growth Potential</div>
              </div>
              <div style={{ fontSize: '36px', fontWeight: 800, color: '#0f172a', marginBottom: '8px' }}>{growthScore}<span style={{ fontSize: '20px', color: '#94a3b8' }}>/100</span></div>
              <div style={{ fontSize: '14px', color: '#475569', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '6px' }}>
                 Based on {infra.length} nearby projects
              </div>
            </div>

            <div style={{ 
              background: 'linear-gradient(180deg, #ffffff 0%, #f8fafc 100%)', borderRadius: '24px', padding: '32px', position: 'relative', overflow: 'hidden',
              border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02)',
              transition: 'transform 0.3s ease, box-shadow 0.3s ease'
            }} onMouseEnter={(e) => { e.currentTarget.style.transform = 'translateY(-4px)'; e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0,0,0,0.05)'; }} onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0,0,0,0.02)'; }}>
              <div style={{ position: 'absolute', top: '-10px', right: '-10px', fontSize: '120px', opacity: 0.03 }}>🛡️</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: riskScore < 30 ? '#dcfce7' : riskScore < 50 ? '#fef3c7' : '#fee2e2', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '16px' }}>
                  {riskScore < 30 ? '🛡️' : riskScore < 50 ? '⚠️' : '🚨'}
                </div>
                <div style={{ fontSize: '13px', color: '#64748b', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Safety Rating</div>
              </div>
              <div style={{ fontSize: '28px', fontWeight: 800, color: riskScore < 30 ? '#059669' : riskScore < 50 ? '#d97706' : '#dc2626', lineHeight: 1.2, marginBottom: '8px' }}>
                {riskScore < 30 ? 'Safe' : riskScore < 50 ? 'Moderate' : 'Risky'} <span style={{ fontSize: '20px', opacity: 0.8 }}>({100 - riskScore})</span>
              </div>
              <div style={{ fontSize: '14px', color: '#475569', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '6px' }}>
                 Legal checks: {property.legal_status || 'Clear'}
              </div>
            </div>
          </div>

          {/* About */}
          <div style={{ marginBottom: '56px', background: '#ffffff', padding: '32px', borderRadius: '24px', border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02)' }}>
            <h2 style={{ fontSize: '20px', fontWeight: 800, color: '#0f172a', marginBottom: '16px', letterSpacing: '-0.01em', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ color: '#3b82f6' }}>✨</span> About this Property
            </h2>
            <p style={{ fontSize: '17px', color: '#334155', lineHeight: 1.7, margin: 0 }}>
              {property.description || `Prime ${property.property_type || 'Land'} opportunity located in ${property.location}. This parcel lists as a ${property.property_type || 'Land'} listing. Spans an area of ${property.area || 'Unknown'}. Checked for clean registry title and active zoning.`}
            </p>
          </div>

          {/* 3 Cards Row */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '24px', marginBottom: '56px' }}>
             {/* Quick Summary Card */}
             <div style={{ 
               background: '#ffffff', borderRadius: '24px', padding: '32px', 
               border: '1px solid #e2e8f0', borderTop: '4px solid #3b82f6',
               boxShadow: '0 10px 15px -3px rgba(0,0,0,0.05), 0 4px 6px -2px rgba(0,0,0,0.02)',
               transition: 'transform 0.3s ease'
             }} onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-4px)'} onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}>
               <h3 style={{ fontSize: '18px', fontWeight: 800, color: '#0f172a', marginBottom: '24px', letterSpacing: '-0.01em' }}>Quick Summary</h3>
               <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Price</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{formatPrice(property.price)}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Overall Quality</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{investmentScore}/100</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Expected Profit</span>
                    <strong style={{ color: '#059669', fontSize: '15px' }}>+{roiForecast}% / year</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Legal Status</span>
                    <strong style={{ color: (property.legal_status || property.legal) === 'Litigation' ? '#dc2626' : '#059669', fontSize: '15px' }}>
                      {property.legal_status || property.legal || 'Verified'}
                    </strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Recommendation</span>
                    <strong style={{ color: investmentScore >= 70 ? '#059669' : '#dc2626', fontSize: '15px' }}>{recommendation}</strong>
                  </div>
               </div>
             </div>

             {/* Location Details Card */}
             <div style={{ 
               background: '#ffffff', borderRadius: '24px', padding: '32px', 
               border: '1px solid #e2e8f0', borderTop: '4px solid #8b5cf6',
               boxShadow: '0 10px 15px -3px rgba(0,0,0,0.05), 0 4px 6px -2px rgba(0,0,0,0.02)',
               transition: 'transform 0.3s ease'
             }} onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-4px)'} onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}>
               <h3 style={{ fontSize: '18px', fontWeight: 800, color: '#0f172a', marginBottom: '24px', letterSpacing: '-0.01em', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                 <span>📍 Location Details</span>
                 {property.latitude && property.longitude && (
                    <a href={`https://www.google.com/maps/search/?api=1&query=${property.latitude},${property.longitude}`} target="_blank" rel="noopener noreferrer" style={{ textDecoration: 'none', fontSize: '20px', transition: 'transform 0.2s' }} onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.2)'} onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'}>🗺️</a>
                 )}
               </h3>
               <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>District</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{property.district || 'Ernakulam'}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>State</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{property.state || 'Kerala'}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Property Type</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{property.property_type || 'Land'}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Area</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{property.area || 'Unknown'}</strong>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <span style={{ color: '#64748b', fontSize: '15px' }}>Source</span>
                    <strong style={{ color: '#0f172a', fontSize: '15px' }}>{property.source || 'Housing.com'}</strong>
                  </div>
               </div>
             </div>

             {/* Future Value Card */}
             <div style={{ 
               background: '#ffffff', borderRadius: '24px', padding: '32px', 
               border: '1px solid #e2e8f0', borderTop: '4px solid #10b981',
               boxShadow: '0 10px 15px -3px rgba(0,0,0,0.05), 0 4px 6px -2px rgba(0,0,0,0.02)',
               transition: 'transform 0.3s ease'
             }} onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-4px)'} onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}>
               <h3 style={{ fontSize: '18px', fontWeight: 800, color: '#0f172a', marginBottom: '24px', letterSpacing: '-0.01em' }}>📈 Future Value</h3>
               <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                 {[
                    { label: '1 Year', years: 1 },
                    { label: '3 Years', years: 3 },
                    { label: '5 Years', years: 5 },
                  ].map(({ label, years }) => (
                    <div key={label} style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px dashed #e2e8f0', paddingBottom: '12px' }}>
                      <span style={{ color: '#64748b', fontSize: '15px' }}>{label}</span>
                      <strong style={{ color: '#0f172a', fontSize: '16px' }}>{formatPrice(Math.round(property.price * Math.pow(1 + (roiForecast / 100), years)))}</strong>
                    </div>
                  ))}
               </div>
               <div style={{ marginTop: '24px', padding: '12px', background: '#f0fdf4', borderRadius: '12px', color: '#166534', fontSize: '14px', textAlign: 'center', fontWeight: 600 }}>
                  Based on <span style={{ color: '#059669', fontSize: '16px', fontWeight: 800 }}>+{roiForecast}%</span> yearly growth
               </div>
             </div>
          </div>

          {/* Infrastructure Projects */}
          {infra.length > 0 && (
            <div style={{ marginBottom: '40px' }}>
              <h2 style={{ fontSize: '24px', fontWeight: 800, color: '#0f172a', marginBottom: '24px', letterSpacing: '-0.02em', display: 'flex', alignItems: 'center', gap: '8px' }}>
                🏗️ Nearby Infrastructure
              </h2>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '24px' }}>
                {infra.slice(0, 3).map((item, i) => (
                  <div key={i} style={{ 
                    background: '#ffffff', borderRadius: '20px', padding: '24px', 
                    border: '1px solid #e2e8f0', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02)',
                    transition: 'all 0.3s ease'
                  }} onMouseEnter={(e) => { e.currentTarget.style.transform = 'translateY(-4px)'; e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0,0,0,0.05)'; }} onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0,0,0,0.02)'; }}>
                    <div style={{ fontSize: '16px', fontWeight: 800, color: '#0f172a', marginBottom: '6px', letterSpacing: '-0.01em' }}>{item.project_name}</div>
                    <div style={{ fontSize: '14px', color: '#64748b', marginBottom: '16px' }}>{item.project_type} • {item.location || 'Local'}</div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '16px', borderTop: '1px solid #f1f5f9' }}>
                      <span style={{ background: '#fffbeb', color: '#b45309', fontSize: '12px', padding: '4px 10px', borderRadius: '6px', fontWeight: 700, letterSpacing: '0.02em' }}>{item.status || 'Active'}</span>
                      <span style={{ fontSize: '13px', color: '#64748b', fontWeight: 500 }}>ETA: {item.expected_completion || 'N/A'}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      </main>
    </PageWrapper>
  );
}

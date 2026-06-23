import { useState, useEffect, useRef } from 'react';
import { useLocation } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import PageWrapper from '../components/PageWrapper';
import { useInfrastructure } from '../context/InfrastructureContext';
import SkeletonCard from '../components/SkeletonCard';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import './InnerPages.css';

// ── Leaflet imports (dynamic to avoid SSR issues) ──────────────────────────
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix Leaflet's default icon path broken by bundlers
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl:       'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl:     'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

// ── Helpers ────────────────────────────────────────────────────────────────
const TYPE_COLOR: Record<string, string> = {
  Metro:      '#F59E0B',
  Highway:    '#6366F1',
  Airport:    '#0EA5E9',
  Port:       '#14B8A6',
  'IT Park':  '#8B5CF6',
  'Smart City':'#EC4899',
};
const DEFAULT_COLOR = '#EF4444';

function makePin(color: string, selected: boolean) {
  const size = selected ? 38 : 30;
  const shadow = selected ? 'drop-shadow(0 0 8px ' + color + 'aa)' : 'none';
  const svg = encodeURIComponent(`
    <svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 30 38">
      <circle cx="15" cy="13" r="11" fill="${color}" stroke="#fff" stroke-width="2.5"/>
      <polygon points="15,36 8,22 22,22" fill="${color}"/>
    </svg>`);
  return L.divIcon({
    html: `<div style="filter:${shadow};width:${size}px;height:${size}px">
             <img src="data:image/svg+xml,${svg}" width="${size}" height="${size}"/>
           </div>`,
    iconAnchor: [size / 2, size],
    popupAnchor: [0, -size],
    className: '',
  });
}

/** Fly map to selected marker */
function MapFlyTo({ lat, lon }: { lat: number; lon: number }) {
  const map = useMap();
  useEffect(() => { map.flyTo([lat, lon], 13, { duration: 1.2 }); }, [lat, lon]);
  return null;
}

// ── Main Component ─────────────────────────────────────────────────────────
export default function InfraProjectsPage() {
  const { infrastructureData, loading, error, fetchInfrastructure } = useInfrastructure();
  const routerLocation = useLocation();

  // Read ?location= and ?zone= query params set by GrowthZonesPage
  const qp            = new URLSearchParams(routerLocation.search);
  const zoneLocation  = qp.get('location') || '';
  const zoneName      = qp.get('zone')     || '';

  const [typeFilter, setTypeFilter]         = useState('All');
  const [statusFilter, setStatusFilter]     = useState('All');
  const [locationFilter, setLocationFilter] = useState(zoneLocation); // pre-seeded from query param
  const [viewMode, setViewMode]             = useState<'list' | 'map' | 'split'>('list');
  const [selectedId, setSelectedId]         = useState<any>(null);
  const cardRefs = useRef<Record<string, HTMLDivElement | null>>({});

  // Re-apply location filter whenever the route query changes (e.g. navigating from different zones)
  useEffect(() => {
    setLocationFilter(zoneLocation);
    setTypeFilter('All');
    setStatusFilter('All');
  }, [zoneLocation]);

  useEffect(() => { fetchInfrastructure(); }, [fetchInfrastructure]);

  const types    = ['All', ...Array.from(new Set(infrastructureData.map(p => p.project_type || p.type).filter(Boolean)))];
  const statuses = ['All', ...Array.from(new Set(infrastructureData.map(p => p.status).filter(Boolean)))];

  const filtered = infrastructureData.filter(p => {
    const pType   = p.project_type || p.type || 'Other';
    const pStatus = p.status || 'Unknown';
    if (typeFilter     !== 'All' && pType   !== typeFilter)   return false;
    if (statusFilter   !== 'All' && pStatus !== statusFilter) return false;
    // Location filter: match location, district, or city field
    if (locationFilter) {
      const loc = locationFilter.toLowerCase();
      const pLoc = [
        p.location, p.city, p.district, p.state
      ].filter(Boolean).map((s: string) => s.toLowerCase());
      if (!pLoc.some(s => s.includes(loc) || loc.includes(s.split(',')[0].trim()))) return false;
    }
    return true;
  });

  const mappable = filtered.filter(p =>
    p.latitude  != null && !isNaN(Number(p.latitude)) &&
    p.longitude != null && !isNaN(Number(p.longitude))
  );

  // Centre of Kerala as default
  const centre: [number, number] = mappable.length
    ? [
        mappable.reduce((s, p) => s + Number(p.latitude),  0) / mappable.length,
        mappable.reduce((s, p) => s + Number(p.longitude), 0) / mappable.length,
      ]
    : [10.15, 76.39];

  const selectedProject = filtered.find(p => p.id === selectedId);

  function handleMarkerClick(p: any) {
    setSelectedId(p.id);
    const ref = cardRefs.current[p.id];
    if (ref) ref.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function handleCardClick(p: any) {
    setSelectedId(p.id);
    if (viewMode === 'list' && p.latitude != null) setViewMode('split');
  }

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="inner-page">
        <div className="container">

          {/* Header */}
          <div className="inner-header animate-fade">
            <div>
              <h1>🏗️ Infrastructure Projects</h1>
              <p>Live tracking of government infrastructure projects impacting land values</p>
            </div>
            {/* View toggle */}
            <div style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
              {(['list', 'split', 'map'] as const).map(m => (
                <button
                  key={m}
                  onClick={() => setViewMode(m)}
                  style={{
                    padding: '8px 16px',
                    borderRadius: '100px',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    border: '1px solid var(--border)',
                    background: viewMode === m ? 'var(--accent)' : 'var(--bg)',
                    color:      viewMode === m ? '#fff' : 'var(--text-muted)',
                    transition: 'var(--transition)',
                  }}
                >
                  {m === 'list' ? '☰ List' : m === 'split' ? '⊟ Split' : '🗺️ Map'}
                </button>
              ))}
            </div>
          </div>

          {/* Zone context banner — shown when navigated from a Growth Zone */}
          {zoneLocation && (
            <div style={{
              display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              padding: '12px 18px', marginBottom: '14px',
              background: 'rgba(245,158,11,0.08)',
              border: '1px solid rgba(245,158,11,0.3)',
              borderRadius: 'var(--radius-lg)',
              fontSize: '13px',
              gap: '12px',
              flexWrap: 'wrap',
            }}>
              <span>
                🔥 Showing infrastructure for <strong>{zoneName || zoneLocation}</strong>
                {filtered.length > 0
                  ? ` — ${filtered.length} project${filtered.length !== 1 ? 's' : ''} found nearby`
                  : ' — no projects found in this area yet'}
              </span>
              <button
                onClick={() => setLocationFilter('')}
                style={{
                  background: 'none', border: '1px solid var(--border)',
                  borderRadius: '100px', padding: '4px 12px',
                  fontSize: '11px', cursor: 'pointer', color: 'var(--text-muted)',
                }}
              >
                ✕ Show All
              </button>
            </div>
          )}

          {error && <div style={{ marginTop: '20px' }}><ErrorState message={error} onRetry={fetchInfrastructure} /></div>}

          {!error && (
            <>
              {/* Filter bar */}
              <div className="filter-bar animate-fade">
                <div className="filter-group">
                  <span className="filter-label">Type:</span>
                  {types.map(t => (
                    <button key={t} className={`chip ${typeFilter === t ? 'chip--active' : ''}`} onClick={() => setTypeFilter(t)}>{t}</button>
                  ))}
                </div>
                <div className="filter-group">
                  <span className="filter-label">Status:</span>
                  {statuses.map(s => (
                    <button key={s} className={`chip ${statusFilter === s ? 'chip--active' : ''}`} onClick={() => setStatusFilter(s)}>{s}</button>
                  ))}
                </div>
              </div>

              {/* Map notice when no coordinates */}
              {(viewMode === 'map' || viewMode === 'split') && mappable.length === 0 && !loading && (
                <div style={{ padding: '20px', background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 'var(--radius-lg)', marginBottom: '16px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
                  ℹ️ No projects in this filter set have GPS coordinates available for mapping.
                </div>
              )}

              {/* Main content area */}
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: viewMode === 'split' ? '1fr 420px' : '1fr',
                  gap: '16px',
                  alignItems: 'start',
                }}
              >
                {/* ── Map Panel ─────────────────────────────── */}
                {(viewMode === 'map' || viewMode === 'split') && (
                  <div style={{ position: 'sticky', top: '80px' }}>
                    <div style={{
                      borderRadius: 'var(--radius-lg)',
                      overflow: 'hidden',
                      border: '1px solid var(--border)',
                      height: viewMode === 'map' ? '72vh' : '78vh',
                      background: '#1a1a2e',
                    }}>
                      {mappable.length > 0 && (
                        <MapContainer
                          center={centre}
                          zoom={9}
                          style={{ width: '100%', height: '100%' }}
                          zoomControl
                        >
                          <TileLayer
                            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> &copy; <a href="https://carto.com/">CARTO</a>'
                          />
                          {mappable.map(p => {
                            const pType = p.project_type || p.type || 'Other';
                            const color = TYPE_COLOR[pType] || DEFAULT_COLOR;
                            const isSelected = p.id === selectedId;
                            return (
                              <Marker
                                key={p.id}
                                position={[Number(p.latitude), Number(p.longitude)]}
                                icon={makePin(color, isSelected)}
                                eventHandlers={{ click: () => handleMarkerClick(p) }}
                                zIndexOffset={isSelected ? 1000 : 0}
                              >
                                <Popup>
                                  <div style={{ minWidth: '200px', fontFamily: 'inherit' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                                      <span style={{
                                        background: color,
                                        color: '#fff',
                                        borderRadius: '6px',
                                        padding: '2px 8px',
                                        fontSize: '11px',
                                        fontWeight: 700,
                                      }}>{pType}</span>
                                      <span style={{ fontSize: '11px', color: '#666' }}>{p.status}</span>
                                    </div>
                                    <strong style={{ fontSize: '13px', display: 'block', marginBottom: '4px' }}>
                                      {p.project_name || p.name}
                                    </strong>
                                    <span style={{ fontSize: '11px', color: '#888' }}>
                                      📍 {p.location}{p.district ? `, ${p.district}` : ''}
                                    </span>
                                    {p.impact_score && (
                                      <div style={{ marginTop: '6px', fontWeight: 700, color: '#F59E0B', fontSize: '12px' }}>
                                        Impact Score: {p.impact_score}/100
                                      </div>
                                    )}
                                    <a
                                      href={`https://www.google.com/maps/search/?api=1&query=${p.latitude},${p.longitude}`}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      style={{ fontSize: '11px', color: '#EF4444', marginTop: '8px', display: 'block', fontWeight: 600 }}
                                    >
                                      Open in Google Maps →
                                    </a>
                                  </div>
                                </Popup>
                              </Marker>
                            );
                          })}
                          {selectedProject?.latitude != null && (
                            <MapFlyTo
                              lat={Number(selectedProject.latitude)}
                              lon={Number(selectedProject.longitude)}
                            />
                          )}
                        </MapContainer>
                      )}
                    </div>

                    {/* Legend */}
                    <div style={{
                      display: 'flex', gap: '10px', flexWrap: 'wrap', marginTop: '10px',
                      padding: '10px 14px', background: 'var(--bg)', border: '1px solid var(--border)',
                      borderRadius: 'var(--radius-lg)', fontSize: '11px',
                    }}>
                      {Object.entries(TYPE_COLOR).map(([type, color]) => (
                        <span key={type} style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                          <span style={{ width: 10, height: 10, borderRadius: '50%', background: color, display: 'inline-block' }} />
                          {type}
                        </span>
                      ))}
                      <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                        <span style={{ width: 10, height: 10, borderRadius: '50%', background: DEFAULT_COLOR, display: 'inline-block' }} />
                        Other
                      </span>
                    </div>
                  </div>
                )}

                {/* ── List Panel ────────────────────────────── */}
                {(viewMode === 'list' || viewMode === 'split') && (
                  <div
                    className="infra-list animate-fade"
                    style={{ maxHeight: viewMode === 'split' ? '85vh' : undefined, overflowY: viewMode === 'split' ? 'auto' : undefined }}
                  >
                    {loading ? (
                      Array.from({ length: 4 }).map((_, idx) => <SkeletonCard key={idx} />)
                    ) : filtered.length === 0 ? (
                      <EmptyState title="No matching projects" description="No infrastructure projects found that match the chosen filters." icon="🏗️" />
                    ) : (
                      filtered.map(p => {
                        const pType = p.project_type || p.type || 'Other';
                        const color = TYPE_COLOR[pType] || DEFAULT_COLOR;
                        const isSelected = p.id === selectedId;
                        const affectedAreasList: string[] = Array.isArray(p.affected_areas)
                          ? p.affected_areas
                          : Array.isArray(p.affectedAreas)
                          ? p.affectedAreas
                          : typeof p.affected_areas === 'string'
                          ? p.affected_areas.split(',').map((s: string) => s.trim())
                          : [];

                        const budgetStr = typeof p.budget === 'number'
                          ? `₹${p.budget.toLocaleString()} Cr`
                          : p.budget || 'N/A';
                        const impactPercent = p.impact_score ? `${p.impact_score}/100` : p.impact || 'N/A';
                        const radiusStr    = p.impact_radius_km ? `${p.impact_radius_km}km` : p.radius || 'N/A';

                        const displayIcon = pType === 'Metro' ? '🚇'
                          : pType === 'Highway' ? '🛣️'
                          : pType === 'Airport' ? '✈️'
                          : pType === 'Port'    ? '⚓'
                          : '🏙️';

                        return (
                          <div
                            key={p.id}
                            ref={el => { cardRefs.current[p.id] = el; }}
                            className="infra-card"
                            onClick={() => handleCardClick(p)}
                            style={{
                              cursor: 'pointer',
                              borderColor: isSelected ? color : undefined,
                              boxShadow:   isSelected ? `0 0 0 2px ${color}55` : undefined,
                              transition: 'var(--transition)',
                            }}
                          >
                            {/* Left row */}
                            <div className="infra-card__left">
                              <div
                                className="infra-card__type"
                                style={{
                                  background: color + '20',
                                  border: `1px solid ${color}40`,
                                  borderRadius: '10px',
                                  width: 44, height: 44,
                                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                                  fontSize: '20px', flexShrink: 0,
                                }}
                              >
                                {displayIcon}
                              </div>
                              <div>
                                <h3 style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                  {p.project_name || p.name || 'Unnamed Project'}
                                  <span style={{ fontSize: '10px', background: color + '22', color, padding: '2px 7px', borderRadius: '100px', fontWeight: 600 }}>{pType}</span>
                                </h3>
                                <span className="infra-card__city">
                                  📍 {p.location || p.city}{p.district && p.state ? ` • ${p.district}, ${p.state}` : ''}
                                </span>
                              </div>
                            </div>

                            {/* Details row */}
                            <div className="infra-card__details">
                              <div className="infra-detail">
                                <span>Status</span>
                                <span className="tag tag-amber">{p.status || 'Planned'}</span>
                              </div>
                              <div className="infra-detail">
                                <span>Completion</span>
                                <strong>{p.expected_completion || p.completion_year || p.completion || 'N/A'}</strong>
                              </div>
                              <div className="infra-detail">
                                <span>Budget</span>
                                <strong>{budgetStr}</strong>
                              </div>
                              <div className="infra-detail">
                                <span>Price Impact</span>
                                <strong className="text-gradient">{impactPercent}</strong>
                              </div>
                              <div className="infra-detail">
                                <span>Impact Radius</span>
                                <strong>{radiusStr}</strong>
                              </div>
                            </div>

                            {p.description && (
                              <p className="infra-card__desc" style={{ fontSize: '13px', color: 'var(--text-muted)', marginTop: '12px', marginBottom: '8px', lineHeight: '1.4' }}>
                                {p.description}
                              </p>
                            )}

                            {/* Geo row */}
                            {p.latitude != null && p.longitude != null && (
                              <div className="infra-card__geo" style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '8px', marginTop: '6px', flexWrap: 'wrap' }}>
                                <span>🌐 {Number(p.latitude).toFixed(4)}, {Number(p.longitude).toFixed(4)}</span>
                                <span>•</span>
                                <button
                                  onClick={e => {
                                    e.stopPropagation();
                                    setSelectedId(p.id);
                                    if (viewMode === 'list') setViewMode('split');
                                  }}
                                  style={{ background: 'none', border: 'none', cursor: 'pointer', color, fontWeight: 700, fontSize: '12px', padding: 0 }}
                                >
                                  📍 View on Map
                                </button>
                                <span>•</span>
                                <a
                                  href={`https://www.google.com/maps/search/?api=1&query=${p.latitude},${p.longitude}`}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  onClick={e => e.stopPropagation()}
                                  style={{ color: 'var(--red)', textDecoration: 'none', fontWeight: 600 }}
                                >
                                  🗺️ Google Maps
                                </a>
                              </div>
                            )}

                            {p.source && (
                              <div className="infra-card__source" style={{ fontSize: '11px', color: 'var(--text-muted)', marginTop: '8px', borderTop: '1px solid var(--border)', paddingTop: '6px' }}>
                                Data: <strong style={{ color: 'var(--text)' }}>{p.source}</strong> {p.source_id ? `(ID: ${p.source_id})` : ''}
                              </div>
                            )}

                            {affectedAreasList.length > 0 && (
                              <div className="infra-card__areas" style={{ marginTop: '12px' }}>
                                <span className="infra-areas-label">Affected Areas:</span>
                                {affectedAreasList.map((a: string) => (
                                  <span className="tag tag-blue" key={a}>{a}</span>
                                ))}
                              </div>
                            )}
                          </div>
                        );
                      })
                    )}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </main>
    </PageWrapper>
  );
}

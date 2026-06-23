import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import Navbar from '../components/layout/Navbar'
import PageWrapper from '../components/PageWrapper'
import { infrastructureService } from '../services/infrastructureService'
import { useAnalysis } from '../context/AnalysisContext'
import SkeletonCard from '../components/SkeletonCard'
import ErrorState from '../components/ErrorState'
import './InnerPages.css'

const FALLBACK_ZONES = [
  { id: 1, name: 'Kakkanad IT Corridor', city: 'Kochi', state: 'Kerala', growth: 34, projects: 8, avgPrice: '₹5.2L/cent', demand: 'Very High', forecast: '+42%', forecastYrs: '3yr', score: 94, highlight: 'Infopark Phase 3 + Metro Extension', riskLevel: 'Low', population: '+14% YoY', transactions: 128, topProject: 'Kochi Metro Phase 2', appreciation: [4.2, 4.8, 5.2, 5.8, 6.9] },
  { id: 2, name: 'Technopark Phase 3 Belt', city: 'Thiruvananthapuram', state: 'Kerala', growth: 28, projects: 4, avgPrice: '₹4.8L/cent', demand: 'High', forecast: '+35%', forecastYrs: '3yr', score: 88, highlight: 'Technopark + Vizhinjam Port', riskLevel: 'Low', population: '+12% YoY', transactions: 85, topProject: 'Vizhinjam Port', appreciation: [4.0, 4.5, 4.8, 5.4, 6.2] },
  { id: 3, name: 'Cyberpark IT Corridor', city: 'Kozhikode', state: 'Kerala', growth: 26, projects: 3, avgPrice: '₹3.8L/cent', demand: 'High', forecast: '+32%', forecastYrs: '3yr', score: 84, highlight: 'Cyberpark Phase 2 + NH66', riskLevel: 'Low', population: '+10% YoY', transactions: 72, topProject: 'NH66 Bypass', appreciation: [3.2, 3.6, 3.8, 4.3, 5.0] },
  { id: 4, name: 'Puzhakkal Growth Zone', city: 'Thrissur', state: 'Kerala', growth: 22, projects: 3, avgPrice: '₹3.5L/cent', demand: 'Medium', forecast: '+28%', forecastYrs: '3yr', score: 78, highlight: 'NH Expansion + Guruvayur Road', riskLevel: 'Low', population: '+8% YoY', transactions: 60, topProject: 'Thrissur-Guruvayur NH', appreciation: [3.0, 3.3, 3.5, 3.9, 4.5] },
  { id: 5, name: 'Kannur Airport Belt', city: 'Kannur', state: 'Kerala', growth: 24, projects: 2, avgPrice: '₹2.8L/cent', demand: 'Medium', forecast: '+30%', forecastYrs: '3yr', score: 80, highlight: 'Airport Phase 2 + Smart City', riskLevel: 'Medium', population: '+9% YoY', transactions: 45, topProject: 'Kannur Airport Phase 2', appreciation: [2.4, 2.7, 2.8, 3.2, 3.8] },
  { id: 6, name: 'Palakkad Industrial Corridor', city: 'Palakkad', state: 'Kerala', growth: 20, projects: 2, avgPrice: '₹2.2L/cent', demand: 'Medium', forecast: '+25%', forecastYrs: '3yr', score: 72, highlight: 'KINFRA Park + Railway', riskLevel: 'Low', population: '+7% YoY', transactions: 38, topProject: 'KINFRA Industrial Park', appreciation: [1.8, 2.0, 2.2, 2.5, 2.9] },
]

export default function GrowthZonesPage() {
  const navigate = useNavigate()
  const { runSearch } = useAnalysis()

  const [zones, setZones] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [sortBy, setSortBy] = useState<'score' | 'growth' | 'demand'>('score')
  const [expandedId, setExpandedId] = useState<number | null>(null)
  const [searchingZoneId, setSearchingZoneId] = useState<number | null>(null)

  const fetchZones = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await infrastructureService.getGrowthZones()
      setZones(data || [])
    } catch (err: any) {
      console.error(err)
      // Use fallback Kerala data when backend is unreachable
      setZones(FALLBACK_ZONES)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchZones() }, [])

  const sorted = [...zones].sort((a, b) => {
    if (sortBy === 'score') return b.score - a.score
    if (sortBy === 'growth') return b.growth - a.growth
    return b.demand.length - a.demand.length
  })

  const uniqueCitiesCount = new Set(zones.map(z => z.city)).size

  /** Trigger AI search pre-loaded with this zone's city, go straight to /results */
  const handleSearchHere = async (z: any, e: React.MouseEvent) => {
    e.stopPropagation()
    setSearchingZoneId(z.id)
    try {
      // Use a sensible default budget (50L) so the search can run immediately
      runSearch({
        budget: 5_000_000,
        location: z.city,
        purpose: 'Investment',
        size: '10 cents',
      })
      navigate('/results', { state: { location: z.city } })
    } catch {
      setSearchingZoneId(null)
    }
  }

  /** Navigate to /infrastructure filtered to this zone's city */
  const handleViewInfra = (z: any, e: React.MouseEvent) => {
    e.stopPropagation()
    navigate(`/infrastructure?location=${encodeURIComponent(z.city)}&zone=${encodeURIComponent(z.name)}`)
  }

  return (
    <PageWrapper className="page">
      <Navbar isAuth />
      <main className="inner-page">
        <div className="container">
          <div className="inner-header">
            <div>
              <h1>🔥 Growth Zones</h1>
              <p>
                {loading
                  ? 'Analyzing high-growth corridors...'
                  : `AI-identified high-growth corridors — ${zones.length} zones tracked across ${uniqueCitiesCount} cities`}
              </p>
            </div>
            <div className="inner-header__actions">
              <button
                className={`btn btn-sm ${sortBy === 'score' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setSortBy('score')}
                disabled={loading || !!error}
              >By Score</button>
              <button
                className={`btn btn-sm ${sortBy === 'growth' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setSortBy('growth')}
                disabled={loading || !!error}
              >By Growth</button>
            </div>
          </div>

          {error && (
            <div style={{ marginTop: '20px' }}>
              <ErrorState message={error} onRetry={fetchZones} />
            </div>
          )}

          {/* Zone Cards */}
          {!error && (
            <div className="zone-grid animate-fade">
              {loading ? (
                Array.from({ length: 4 }).map((_, idx) => <SkeletonCard key={idx} />)
              ) : sorted.length === 0 ? (
                <p className="no-results">No zones currently tracked in the database.</p>
              ) : (
                sorted.map((z, idx) => (
                  <div
                    className={`zone-card ${expandedId === z.id ? 'zone-card--expanded' : ''}`}
                    key={z.id}
                    onClick={() => setExpandedId(expandedId === z.id ? null : z.id)}
                    style={{ cursor: 'pointer' }}
                  >
                    <div className="zone-card__rank">#{idx + 1}</div>
                    <div className="zone-card__head">
                      <div>
                        <h3>{z.name}</h3>
                        <span className="zone-card__city">📍 {z.city}, {z.state}</span>
                      </div>
                      <div className="zone-card__score">
                        <span className="zone-card__score-val">{z.score}</span>
                        <span className="zone-card__score-lbl">Score</span>
                      </div>
                    </div>
                    <div className="zone-card__stats">
                      <div><span className="zs-label">Growth</span><span className="zs-val zs-val--accent">+{z.growth}% YoY</span></div>
                      <div><span className="zs-label">3yr Forecast</span><span className="zs-val zs-val--green">{z.forecast}</span></div>
                      <div><span className="zs-label">Avg Price</span><span className="zs-val">{z.avgPrice}</span></div>
                      <div><span className="zs-label">Demand</span><span className="zs-val">{z.demand}</span></div>
                    </div>
                    <div className="zone-card__infra">
                      <span className="tag tag-blue">{z.projects} infra projects</span>
                      <span className={`tag ${z.riskLevel === 'Low' ? 'tag-green' : 'tag-amber'}`}>Risk: {z.riskLevel}</span>
                      <span className="zone-card__highlight">{z.highlight}</span>
                    </div>

                    {/* Expanded Detail */}
                    {expandedId === z.id && (
                      <div className="zone-card__detail" onClick={e => e.stopPropagation()}>
                        <div className="zone-detail-grid">
                          <div className="zone-detail-item"><span className="zdl">Population Growth</span><strong>{z.population}</strong></div>
                          <div className="zone-detail-item"><span className="zdl">Recent Listings</span><strong>{z.transactions} matches</strong></div>
                          <div className="zone-detail-item"><span className="zdl">Top Infrastructure Project</span><strong>{z.topProject}</strong></div>
                          <div className="zone-detail-item"><span className="zdl">Zoning Risk</span><strong className={z.riskLevel === 'Low' ? 'text-green' : 'text-amber'}>{z.riskLevel}</strong></div>
                        </div>
                        <div className="zone-detail-forecast">
                          <span className="zdl">Projected Price Trend (₹ Lakhs)</span>
                          <div className="zone-price-row">
                            {z.appreciation.map((p: number, i: number) => (
                              <div className="zone-price-item" key={i}>
                                <span className="zone-price-val">₹{p}L</span>
                                <span className="zone-price-yr">{['2026', '2027', '2028', '2029', '2030'][i]}</span>
                              </div>
                            ))}
                          </div>
                        </div>

                        {/* ── Action Buttons ── */}
                        <div className="zone-detail-actions">
                          {/* Search Properties Here — triggers AI search for this zone's city */}
                          <button
                            className="btn btn-primary btn-sm"
                            onClick={e => handleSearchHere(z, e)}
                            disabled={searchingZoneId === z.id}
                            style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
                          >
                            {searchingZoneId === z.id
                              ? '⏳ Searching...'
                              : `🔍 Search Properties in ${z.city}`}
                          </button>

                          {/* View Infrastructure — goes to /infrastructure pre-filtered by city */}
                          <button
                            className="btn btn-outline btn-sm"
                            onClick={e => handleViewInfra(z, e)}
                            style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
                          >
                            🏗️ View {z.city} Infrastructure
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      </main>
    </PageWrapper>
  )
}

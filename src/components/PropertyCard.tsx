import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useProperties } from '../context/PropertyContext';

interface PropertyCardProps {
  property: any;
  rank?: number;
}

export const formatPrice = (price: number | string | undefined | null): string => {
  if (price === undefined || price === null) return 'Price on Request';
  if (typeof price === 'string') return price;
  if (price >= 10000000) {
    return `₹${(price / 10000000).toFixed(2)} Cr`;
  } else if (price >= 100000) {
    return `₹${(price / 100000).toFixed(1)} Lakh`;
  }
  return `₹${price.toLocaleString('en-IN')}`;
};

export const PropertyCard: React.FC<PropertyCardProps> = ({
  property: p,
  rank,
}) => {
  const navigate = useNavigate();
  const { watchlist, addToWatchlist, removeFromWatchlist } = useProperties();
  
  if (!p) return null;

  const isSaved = watchlist.some((w) => w.id === p.id);
  
  const handleToggleSave = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (isSaved) {
      removeFromWatchlist(p.id);
    } else {
      addToWatchlist(p);
    }
  };

  const investmentScore = p.investment_score || 50;

  return (
    <div 
      className="animate-fade"
      onClick={() => navigate(`/property/${p.id}`)} 
      style={{ 
        display: 'flex',
        background: '#ffffff',
        borderRadius: '20px',
        border: '1px solid #e5e7eb',
        padding: '24px 32px',
        gap: '24px',
        cursor: 'pointer',
        boxShadow: '0 4px 6px -1px rgba(0,0,0,0.02), 0 2px 4px -1px rgba(0,0,0,0.02)',
        transition: 'all 0.2s ease',
        alignItems: 'center',
        marginBottom: '16px'
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.borderColor = '#cbd5e1';
        e.currentTarget.style.transform = 'translateY(-2px)';
        e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0,0,0,0.05), 0 4px 6px -2px rgba(0,0,0,0.02)';
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.borderColor = '#e5e7eb';
        e.currentTarget.style.transform = 'translateY(0)';
        e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0,0,0,0.02), 0 2px 4px -1px rgba(0,0,0,0.02)';
      }}
    >
      {/* Rank Indicator */}
      {rank !== undefined && (
        <div style={{
          width: '48px', height: '48px', flexShrink: 0,
          background: '#f8fafc', borderRadius: '50%',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: '16px', fontWeight: 800, color: '#94a3b8',
          border: '1px solid #f1f5f9'
        }}>
          #{rank}
        </div>
      )}

      {/* Main Info */}
      <div style={{ flex: 1 }}>
        <h3 style={{ margin: '0 0 6px 0', fontSize: '20px', fontWeight: 800, color: '#0f172a', letterSpacing: '-0.01em' }}>
          {p.title}
        </h3>
        <p style={{ margin: 0, fontSize: '15px', color: '#64748b', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{ fontSize: '16px' }}>📍</span> {p.location} • {p.area || 'Unknown'}
        </p>
      </div>

      {/* Metrics Row */}
      <div style={{ display: 'flex', gap: '40px', alignItems: 'center', borderRight: '1px solid #f1f5f9', paddingRight: '40px' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <span style={{ fontSize: '12px', color: '#94a3b8', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.05em' }}>Price</span>
          <span style={{ fontSize: '22px', fontWeight: 800, color: '#2563eb' }}>{formatPrice(p.price)}</span>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          <span style={{ fontSize: '12px', color: '#94a3b8', textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.05em' }}>Exp. Profit</span>
          <span style={{ fontSize: '18px', fontWeight: 700, color: '#059669' }}>+{p.roi_forecast || 12.0}% / yr</span>
        </div>
      </div>

      {/* AI Score Badge */}
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '6px', minWidth: '90px' }}>
        <div style={{ 
          background: investmentScore >= 80 ? '#0f172a' : '#f1f5f9',
          color: investmentScore >= 80 ? '#ffffff' : '#0f172a',
          padding: '10px 20px', borderRadius: '14px',
          fontSize: '22px', fontWeight: 800,
          boxShadow: investmentScore >= 80 ? '0 4px 6px -1px rgba(0,0,0,0.1)' : 'none'
        }}>
          {investmentScore}
        </div>
        <span style={{ fontSize: '11px', color: '#64748b', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.05em' }}>AI Score</span>
      </div>

      {/* Action Buttons */}
      <div style={{ display: 'flex', gap: '12px', marginLeft: '16px' }}>
        <button 
          onClick={handleToggleSave}
          style={{ 
            width: '48px', height: '48px', borderRadius: '14px', 
            background: isSaved ? '#fef3c7' : '#ffffff',
            border: `1px solid ${isSaved ? '#fde68a' : '#e2e8f0'}`,
            color: isSaved ? '#d97706' : '#94a3b8',
            fontSize: '22px', display: 'flex', alignItems: 'center', justifyContent: 'center',
            cursor: 'pointer', transition: 'all 0.2s',
            boxShadow: '0 1px 2px rgba(0,0,0,0.05)'
          }}
          title={isSaved ? 'Remove from Watchlist' : 'Save to Watchlist'}
          onMouseEnter={(e) => { if(!isSaved) e.currentTarget.style.background = '#f8fafc' }}
          onMouseLeave={(e) => { if(!isSaved) e.currentTarget.style.background = '#ffffff' }}
        >
          {isSaved ? '★' : '☆'}
        </button>
      </div>
    </div>
  );
};

export default PropertyCard;

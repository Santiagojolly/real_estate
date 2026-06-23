import React from 'react';

export const SkeletonCard: React.FC = () => {
  return (
    <div
      style={{
        padding: '20px',
        border: '1px solid var(--border)',
        borderRadius: 'var(--radius-lg)',
        background: 'var(--bg)',
        display: 'flex',
        flexDirection: 'column',
        gap: '12px',
        animation: 'pulse 1.5s infinite ease-in-out',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ width: '60%', height: '18px', background: 'var(--bg-alt)', borderRadius: '4px' }} />
        <div style={{ width: '40px', height: '40px', background: 'var(--bg-alt)', borderRadius: '50%' }} />
      </div>
      <div style={{ width: '45%', height: '14px', background: 'var(--bg-alt)', borderRadius: '4px' }} />
      <div style={{ display: 'flex', gap: '8px', marginTop: '4px' }}>
        <div style={{ width: '80px', height: '22px', background: 'var(--bg-alt)', borderRadius: '6px' }} />
        <div style={{ width: '80px', height: '22px', background: 'var(--bg-alt)', borderRadius: '6px' }} />
        <div style={{ width: '80px', height: '22px', background: 'var(--bg-alt)', borderRadius: '6px' }} />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', marginTop: '6px' }}>
        <div style={{ height: '8px', background: 'var(--bg-alt)', borderRadius: '4px', width: '100%' }} />
        <div style={{ height: '8px', background: 'var(--bg-alt)', borderRadius: '4px', width: '90%' }} />
      </div>
    </div>
  );
};

export default SkeletonCard;

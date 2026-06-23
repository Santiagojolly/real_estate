import React from 'react';

interface ErrorStateProps {
  message: string;
  onRetry?: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ message, onRetry }) => {
  return (
    <div
      className="animate-fade"
      style={{
        padding: '32px 24px',
        border: '1px solid var(--red-light)',
        borderRadius: 'var(--radius-lg)',
        background: 'var(--red-light)',
        color: 'var(--red)',
        textAlign: 'center',
        maxWidth: '480px',
        margin: '24px auto',
      }}
    >
      <span style={{ fontSize: '32px', display: 'block', marginBottom: '8px' }}>⚠️</span>
      <h3 style={{ fontSize: '16px', fontWeight: '700', marginBottom: '6px' }}>Oops! Something went wrong</h3>
      <p style={{ fontSize: '13px', marginBottom: '14px' }}>{message}</p>
      {onRetry && (
        <button className="btn btn-danger btn-sm" onClick={onRetry} style={{ background: 'var(--red)', color: '#fff' }}>
          Retry Request
        </button>
      )}
    </div>
  );
};

export default ErrorState;

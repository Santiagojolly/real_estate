import React from 'react';
import { Link } from 'react-router-dom';

interface EmptyStateProps {
  icon?: string;
  title: string;
  description: string;
  actionText?: string;
  actionPath?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon = '🔍',
  title,
  description,
  actionText,
  actionPath,
}) => {
  return (
    <div className="empty-state animate-fade" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
      <span className="empty-icon" style={{ fontSize: '48px', marginBottom: '12px' }}>{icon}</span>
      <h3 style={{ fontSize: '18px', fontWeight: '700', marginBottom: '6px' }}>{title}</h3>
      <p style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '16px', maxWidth: '380px', margin: '0 auto 16px', textAlign: 'center' }}>
        {description}
      </p>
      {actionText && actionPath && (
        <Link to={actionPath} className="btn btn-primary">
          {actionText}
        </Link>
      )}
    </div>
  );
};

export default EmptyState;

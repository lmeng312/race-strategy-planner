import React, { useEffect } from 'react';
import '../styles/strava-theme.css';

export const Toast = ({ 
  message, 
  type = 'info', 
  onClose,
  duration = 3000 
}) => {
  useEffect(() => {
    if (duration && onClose) {
      const timer = setTimeout(onClose, duration);
      return () => clearTimeout(timer);
    }
  }, [duration, onClose]);

  const typeClass = `toast-${type}`;
  
  return (
    <div className={`toast ${typeClass}`}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
        <div>{message}</div>
        {onClose && (
          <button 
            onClick={onClose}
            style={{ 
              background: 'none', 
              border: 'none', 
              cursor: 'pointer',
              fontSize: '1.25rem',
              padding: '0 0 0 1rem',
              color: 'var(--text-secondary)'
            }}
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
};

export default Toast;


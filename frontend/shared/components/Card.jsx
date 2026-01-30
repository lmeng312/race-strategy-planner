import React from 'react';
import '../styles/strava-theme.css';

export const Card = ({ 
  children, 
  interactive = false,
  onClick,
  className = '',
  ...props 
}) => {
  const baseClass = 'card';
  const interactiveClass = interactive ? 'card-interactive' : '';
  
  return (
    <div
      className={`${baseClass} ${interactiveClass} ${className}`}
      onClick={onClick}
      {...props}
    >
      {children}
    </div>
  );
};

export default Card;


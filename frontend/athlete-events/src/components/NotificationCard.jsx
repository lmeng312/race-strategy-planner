import React from 'react';
import { FiBell, FiTrendingUp, FiClock, FiAward } from 'react-icons/fi';
import './NotificationCard.css';

const NotificationCard = ({ notification, onEventClick, onDismiss }) => {
  const getIcon = (type) => {
    switch (type) {
      case 'post_activity':
        return <FiTrendingUp size={20} />;
      case 'milestone':
        return <FiAward size={20} />;
      case 'early_bird':
      case 'last_call':
        return <FiClock size={20} />;
      case 'weekly_digest':
        return <FiBell size={20} />;
      default:
        return <FiBell size={20} />;
    }
  };

  const getTypeClass = (type) => {
    switch (type) {
      case 'milestone':
        return 'notification-success';
      case 'last_call':
        return 'notification-warning';
      default:
        return 'notification-info';
    }
  };

  return (
    <div className={`notification-card ${getTypeClass(notification.type)} ${notification.read ? 'read' : ''}`}>
      <div className="notification-icon">
        {getIcon(notification.type)}
      </div>
      
      <div className="notification-content">
        <div className="notification-body">
          <h4 className="notification-title">{notification.title}</h4>
          <p className="notification-message">{notification.message}</p>
          
          {notification.suggestedEvents && (
            <div className="suggested-events">
              {notification.suggestedEvents.slice(0, 2).map(event => (
                <button 
                  key={event.id}
                  className="mini-event-card"
                  onClick={() => onEventClick(event)}
                >
                  {event.name}
                </button>
              ))}
            </div>
          )}
        </div>
        
        <div className="notification-footer">
          <span className="notification-time">{notification.timestamp}</span>
          
          {notification.event && (
            <button 
              className="notification-cta"
              onClick={() => onEventClick(notification.event)}
            >
              View Event →
            </button>
          )}
        </div>
      </div>

      {onDismiss && !notification.read && (
        <button 
          className="notification-dismiss"
          onClick={() => onDismiss(notification.id)}
        >
          ×
        </button>
      )}
    </div>
  );
};

export default NotificationCard;


import React from 'react';
import { FiMapPin, FiCalendar, FiShare2, FiBell, FiBookmark } from 'react-icons/fi';
import { FaBookmark } from 'react-icons/fa';
import { IoMdPeople } from 'react-icons/io';
import '../../../shared/styles/strava-theme.css';
import './EventCard.css';

const EventCard = ({ event, onEventClick, onNotifyBrand, onSave, isSaved }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  const handleNotifyClick = (e) => {
    e.stopPropagation();
    onNotifyBrand?.(event.brand);
  };

  const handleShareClick = (e) => {
    e.stopPropagation();
    // Share functionality
  };

  const handleSaveClick = (e) => {
    e.stopPropagation();
    onSave?.(event);
  };

  return (
    <div className="event-card" onClick={() => onEventClick(event)}>
      <div className="event-image-container">
        <img src={event.image} alt={event.name} className="event-image" />
        {event.isBrandChallenge && (
          <div className="brand-badge">{event.brand}</div>
        )}
      </div>
      
      <div className="event-content">
        <h3 className="event-title">{event.name}</h3>
        
        <div className="event-meta">
          <div className="meta-item">
            <FiCalendar size={14} />
            <span>{formatDate(event.date)}</span>
            {event.endDate && <span> - {formatDate(event.endDate)}</span>}
          </div>
          <div className="meta-item">
            <FiMapPin size={14} />
            <span>{event.location.city}</span>
            {event.location.distance > 0 && (
              <span className="distance-away">{event.location.distance} miles away</span>
            )}
          </div>
        </div>

        {event.recommendationReason && (
          <div className="recommendation-reason">
            <span className="reason-icon">💡</span>
            {event.recommendationReason}
          </div>
        )}

        {event.socialProof && (
          <div className="social-proof">
            <IoMdPeople size={16} />
            <div className="avatar-cluster">
              {[...Array(Math.min(3, event.socialProof.followingCount))].map((_, i) => (
                <div key={i} className="avatar" />
              ))}
            </div>
            <span>
              {event.socialProof.followingCount > 0
                ? `${event.socialProof.followingCount} athletes you follow${event.isBrandChallenge ? ' joined' : ' are interested'}`
                : `${event.socialProof.totalInterested} athletes ${event.isBrandChallenge ? 'joined' : 'interested'}`}
            </span>
          </div>
        )}

        <div className="event-actions">
          {event.isBrandChallenge ? (
            <>
              <button 
                className={`action-btn save-btn ${isSaved ? 'saved' : ''}`}
                onClick={handleSaveClick}
                title={isSaved ? 'Saved' : 'Save challenge'}
              >
                {isSaved ? <FaBookmark size={16} /> : <FiBookmark size={16} />}
              </button>
              <button 
                className="action-btn notify-btn"
                onClick={handleNotifyClick}
                title="Get notified of all challenges from this brand"
              >
                <FiBell size={16} />
              </button>
              <button className="action-btn share-btn" onClick={handleShareClick}>
                <FiShare2 size={16} />
              </button>
              <button className="btn btn-primary btn-sm join-btn">
                Join
              </button>
            </>
          ) : (
            <>
              <button 
                className={`action-btn save-btn ${isSaved ? 'saved' : ''}`}
                onClick={handleSaveClick}
                title={isSaved ? 'Saved' : 'Save event'}
              >
                {isSaved ? <FaBookmark size={16} /> : <FiBookmark size={16} />}
              </button>
              <button className="action-btn share-btn" onClick={handleShareClick}>
                <FiShare2 size={16} />
              </button>
              <button className="btn btn-primary btn-sm register-btn">
                Register
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default EventCard;


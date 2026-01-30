import React from 'react';
import { FiCalendar, FiMapPin } from 'react-icons/fi';
import './RecommendationCard.css';

const RecommendationCard = ({ event, onCheckOut }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  return (
    <div className="recommendation-card">
      <div className="recommendation-header">
        <span className="recommendation-emoji">🏃</span>
        <h3>Ready for your next challenge?</h3>
      </div>
      
      <div className="recommendation-content">
        <div className="recommendation-thumbnail">
          <img src={event.image} alt={event.name} />
        </div>
        
        <div className="recommendation-details">
          <h4>{event.name}</h4>
          <div className="recommendation-meta">
            <span>
              <FiCalendar size={14} />
              {formatDate(event.date)}
            </span>
            <span>•</span>
            <span>
              <FiMapPin size={14} />
              {event.location.city}
            </span>
            <span>•</span>
            <span>{event.distance.value} {event.distance.unit}</span>
          </div>
          <p className="recommendation-reason">
            "{event.recommendationReason}"
          </p>
        </div>
      </div>
      
      <button 
        className="recommendation-cta"
        onClick={() => onCheckOut(event)}
      >
        Check it out →
      </button>
    </div>
  );
};

export default RecommendationCard;


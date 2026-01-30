import React from 'react';
import { FiX, FiCalendar, FiMapPin, FiShare2, FiBell, FiBookmark } from 'react-icons/fi';
import { FaBookmark } from 'react-icons/fa';
import { IoMdPeople } from 'react-icons/io';
import { Button } from '../../../shared/components/Button';
import './EventDetailModal.css';

const EventDetailModal = ({ event, onClose, onNotifyBrand, onSave, isSaved }) => {
  if (!event) return null;

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      month: 'long', 
      day: 'numeric', 
      year: 'numeric' 
    });
  };

  const handleNotify = () => {
    onNotifyBrand?.(event.brand);
  };

  const handleSave = () => {
    onSave?.(event);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal event-detail-modal" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>
          <FiX size={24} />
        </button>

        <div className="modal-hero">
          <img src={event.image} alt={event.name} />
          {event.isBrandChallenge && (
            <div className="hero-brand-badge">{event.brand}</div>
          )}
        </div>

        <div className="modal-content">
          <h2 className="modal-title">{event.name}</h2>
          
          <div className="modal-meta">
            <div className="meta-row">
              <FiCalendar size={18} />
              <span>
                {formatDate(event.date)}
                {event.endDate && ` - ${formatDate(event.endDate)}`}
              </span>
            </div>
            <div className="meta-row">
              <FiMapPin size={18} />
              <span>{event.location.city}, {event.location.state}</span>
            </div>
          </div>

          <div className="detail-section">
            <h4>Event Details</h4>
            <div className="detail-grid">
              <div className="detail-item">
                <span className="detail-label">Distance</span>
                <span className="detail-value">{event.distance.value} {event.distance.unit}</span>
              </div>
              <div className="detail-item">
                <span className="detail-label">Type</span>
                <span className="detail-value">{event.type.replace('_', ' ').split(' ').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')}</span>
              </div>
            </div>
          </div>

          {event.recommendationReason && (
            <div className="recommendation-section">
              <h4>💡 Why we think you'll love this</h4>
              <p>{event.recommendationReason}</p>
              {!event.isBrandChallenge && (
                <p className="recommendation-detail">
                  Based on your training, you're ready for this distance. You've completed similar runs at this pace recently.
                </p>
              )}
            </div>
          )}

          {!event.isBrandChallenge && event.price && (
            <div className="pricing-section">
              <h4>Registration & Pricing</h4>
              <ul className="pricing-list">
                <li><strong>Early Bird:</strong> XX (until Apr 1)</li>
                <li><strong>Regular:</strong> XX (until May 1)</li>
                <li><strong>Late:</strong> XX (until May 15)</li>
              </ul>
            </div>
          )}

          {event.isBrandChallenge && event.rewards && (
            <div className="rewards-section">
              <h4>Rewards</h4>
              <ul className="rewards-list">
                {event.rewards.map((reward, index) => (
                  <li key={index}>✓ {reward}</li>
                ))}
              </ul>
            </div>
          )}

          {event.socialProof && (
            <div className="social-section">
              <h4>Social</h4>
              <div className="social-stats">
                <IoMdPeople size={20} />
                <div className="avatar-group">
                  {[...Array(Math.min(5, event.socialProof.followingCount))].map((_, i) => (
                    <div key={i} className="avatar-lg" />
                  ))}
                </div>
                <span>
                  {event.socialProof.followingCount > 0 
                    ? `${event.socialProof.followingCount} athletes you follow ${event.isBrandChallenge ? 'joined' : 'are going to'} this event`
                    : `${event.socialProof.totalInterested} athletes ${event.isBrandChallenge ? 'joined' : 'interested'}`}
                </span>
              </div>
            </div>
          )}

          <div className="modal-actions">
            {event.isBrandChallenge ? (
              <>
                <Button 
                  variant="secondary" 
                  onClick={handleSave}
                  icon={isSaved ? <FaBookmark /> : <FiBookmark />}
                  className={isSaved ? 'saved-button' : ''}
                >
                  {isSaved ? 'Saved' : 'Save'}
                </Button>
                <Button 
                  variant="secondary" 
                  onClick={handleNotify}
                  icon={<FiBell />}
                >
                  Notify Me of {event.brand} Challenges
                </Button>
                <Button 
                  variant="secondary"
                  icon={<FiShare2 />}
                >
                  Share
                </Button>
                <Button variant="primary">
                  Join Challenge →
                </Button>
              </>
            ) : (
              <>
                <Button 
                  variant="secondary" 
                  onClick={handleSave}
                  icon={isSaved ? <FaBookmark /> : <FiBookmark />}
                  className={isSaved ? 'saved-button' : ''}
                >
                  {isSaved ? 'Saved' : 'Save'}
                </Button>
                <Button 
                  variant="secondary"
                  icon={<FiShare2 />}
                >
                  Share
                </Button>
                <Button variant="primary">
                  Register Now →
                </Button>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default EventDetailModal;


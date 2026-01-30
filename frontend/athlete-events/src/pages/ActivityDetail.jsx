import React, { useState } from 'react';
import { FiClock, FiTrendingUp, FiZap } from 'react-icons/fi';
import RecommendationCard from '../components/RecommendationCard';
import EventDetailModal from '../components/EventDetailModal';
import { mockActivity, mockEvents } from '../data/mockData';
import './ActivityDetail.css';

const ActivityDetail = () => {
  const [selectedEvent, setSelectedEvent] = useState(null);
  const recommendedEvent = mockEvents[0]; // Bay to Breakers

  return (
    <div className="activity-detail">
      <div className="container-sm">
        <div className="activity-header">
          <h1>{mockActivity.name}</h1>
          <p className="activity-date">
            {new Date(mockActivity.date).toLocaleDateString('en-US', {
              weekday: 'long',
              month: 'long',
              day: 'numeric',
              year: 'numeric'
            })} at {mockActivity.time}
          </p>
        </div>

        <div className="activity-stats-grid">
          <div className="stat-card">
            <div className="stat-icon distance">
              <FiTrendingUp size={24} />
            </div>
            <div className="stat-content">
              <span className="stat-value">{mockActivity.distance} mi</span>
              <span className="stat-label">Distance</span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon duration">
              <FiClock size={24} />
            </div>
            <div className="stat-content">
              <span className="stat-value">{mockActivity.duration}</span>
              <span className="stat-label">Time</span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon pace">
              <FiZap size={24} />
            </div>
            <div className="stat-content">
              <span className="stat-value">{mockActivity.pace}</span>
              <span className="stat-label">Pace</span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon calories">
              🔥
            </div>
            <div className="stat-content">
              <span className="stat-value">{mockActivity.calories}</span>
              <span className="stat-label">Calories</span>
            </div>
          </div>
        </div>

        <div className="activity-splits">
          <h3>Splits</h3>
          <div className="splits-table">
            {mockActivity.splits.map(split => (
              <div key={split.mile} className="split-row">
                <span className="split-mile">Mile {split.mile}</span>
                <span className="split-pace">{split.pace} /mi</span>
                <span className="split-elevation">+{split.elevation} ft</span>
              </div>
            ))}
          </div>
        </div>

        <RecommendationCard
          event={recommendedEvent}
          onCheckOut={setSelectedEvent}
        />

        <div className="activity-actions">
          <button className="btn btn-secondary">Edit Activity</button>
          <button className="btn btn-secondary">Share</button>
        </div>
      </div>

      {selectedEvent && (
        <EventDetailModal
          event={selectedEvent}
          onClose={() => setSelectedEvent(null)}
        />
      )}
    </div>
  );
};

export default ActivityDetail;


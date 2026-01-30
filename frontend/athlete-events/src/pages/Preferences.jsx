import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FiChevronDown, FiChevronUp, FiArrowLeft } from 'react-icons/fi';
import { Button } from '../../../shared/components/Button';
import { Toast } from '../../../shared/components/Toast';
import { userProfile } from '../data/mockData';
import './Preferences.css';

const Preferences = () => {
  const [preferences, setPreferences] = useState({
    ...userProfile.preferences,
    followedBrands: ['Brooks Running'],
    notifySports: ['running'],
    notifyDistances: ['5K', '10K', 'Half Marathon'],
    notifyNearby: true,
    notifyMatchingInterests: true
  });
  const [expandedSection, setExpandedSection] = useState(null);
  const [toast, setToast] = useState(null);

  const handleToggle = (key) => {
    setPreferences(prev => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  const handleEventTypeToggle = (type) => {
    setPreferences(prev => ({
      ...prev,
      eventTypes: prev.eventTypes.includes(type)
        ? prev.eventTypes.filter(t => t !== type)
        : [...prev.eventTypes, type]
    }));
  };

  const handleBrandToggle = (brand) => {
    setPreferences(prev => ({
      ...prev,
      followedBrands: prev.followedBrands.includes(brand)
        ? prev.followedBrands.filter(b => b !== brand)
        : [...prev.followedBrands, brand]
    }));
  };

  const handleSportNotifyToggle = (sport) => {
    setPreferences(prev => ({
      ...prev,
      notifySports: prev.notifySports.includes(sport)
        ? prev.notifySports.filter(s => s !== sport)
        : [...prev.notifySports, sport]
    }));
  };

  const handleDistanceNotifyToggle = (distance) => {
    setPreferences(prev => ({
      ...prev,
      notifyDistances: prev.notifyDistances.includes(distance)
        ? prev.notifyDistances.filter(d => d !== distance)
        : [...prev.notifyDistances, distance]
    }));
  };

  const handleSave = () => {
    // Save preferences (would typically save to backend)
    setToast({
      message: 'Preferences saved successfully!',
      type: 'success'
    });
  };

  const toggleExpanded = (section) => {
    setExpandedSection(expandedSection === section ? null : section);
  };

  return (
    <div className="preferences-page">
      <div className="container-sm">
        <div className="preferences-header">
          <Link to="/" className="back-button">
            <FiArrowLeft size={20} />
            <span>Back to Events</span>
          </Link>
          <h1>Notification Preferences</h1>
          <p>Customize your event recommendations and notification settings</p>
        </div>

        <div className="preferences-content">
          <div className="preference-section">
            <h3>Notification Preferences</h3>
            <p className="section-description">Manage all your notification and recommendation settings</p>
            
            <h4 className="subsection-title">Event Recommendations</h4>
            <div className="preference-item">
              <div className="preference-label">
                <strong>Show me event recommendations</strong>
                <p>Get personalized event and challenge suggestions based on your activity</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences.showRecommendations}
                  onChange={() => handleToggle('showRecommendations')}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>

            <h4 className="subsection-title">Notification Settings</h4>
            
            <div className="preference-item">
              <div className="preference-label">
                <strong>Weekly event digest emails</strong>
                <p>Receive a summary of recommended events every week</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences.emailDigest}
                  onChange={() => handleToggle('emailDigest')}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>

            <div className="preference-item">
              <div className="preference-label">
                <strong>Early bird pricing alerts</strong>
                <p>Get notified when registration opens for saved events</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences.earlyBirdAlerts}
                  onChange={() => handleToggle('earlyBirdAlerts')}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>

            <div className="preference-item">
              <div className="preference-label">
                <strong>Last call reminders</strong>
                <p>Reminders when registration is closing for saved events</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences.lastCallReminders}
                  onChange={() => handleToggle('lastCallReminders')}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>

            <h4 className="subsection-title">Brand Notifications</h4>
            <p className="section-description">Get notified about events and challenges from brands you follow</p>
            
            <div className="checkbox-group">
              {['Brooks Running', 'Nike', 'Adidas', 'Asics', 'New Balance'].map(brand => (
                <label key={brand} className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={preferences.followedBrands?.includes(brand)}
                    onChange={() => handleBrandToggle(brand)}
                  />
                  <span>{brand}</span>
                </label>
              ))}
            </div>

            <h4 className="subsection-title">Notification Criteria</h4>
            <p className="section-description">Choose what types of events you want to be notified about</p>
            
            <div className="preference-item">
              <div className="preference-label">
                <strong>Notify me about nearby events</strong>
                <p>Get notifications for events within your location radius</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences.notifyNearby}
                  onChange={() => handleToggle('notifyNearby')}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>

            <div className="preference-item">
              <div className="preference-label">
                <strong>Notify me about events matching my interests</strong>
                <p>Get notifications based on your sport and distance preferences below</p>
              </div>
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={preferences.notifyMatchingInterests}
                  onChange={() => handleToggle('notifyMatchingInterests')}
                />
                <span className="toggle-slider"></span>
              </label>
            </div>

            <div className="preference-subsection">
              <h4>Sports to notify me about</h4>
              <div className="checkbox-group">
                {['running', 'cycling', 'triathlon'].map(sport => (
                  <label key={sport} className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={preferences.notifySports?.includes(sport)}
                      onChange={() => handleSportNotifyToggle(sport)}
                      disabled={!preferences.notifyMatchingInterests}
                    />
                    <span style={{ textTransform: 'capitalize' }}>{sport}</span>
                  </label>
                ))}
              </div>
            </div>

            <div className="preference-subsection">
              <h4>Distances to notify me about</h4>
              <div className="checkbox-group">
                {['5K', '10K', 'Half Marathon', 'Marathon', 'Ultra Marathon'].map(distance => (
                  <label key={distance} className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={preferences.notifyDistances?.includes(distance)}
                      onChange={() => handleDistanceNotifyToggle(distance)}
                      disabled={!preferences.notifyMatchingInterests}
                    />
                    <span>{distance}</span>
                  </label>
                ))}
              </div>
            </div>

            <h4 className="subsection-title">Event Type Preferences</h4>
            <p className="section-description">Select the types of events you're interested in</p>
            
            <div className="checkbox-group">
              {[
                { value: 'road_race', label: 'Road races' },
                { value: 'trail_race', label: 'Trail races' },
                { value: 'cycling', label: 'Cycling events' },
                { value: 'triathlon', label: 'Triathlons' },
                { value: 'challenge', label: 'Virtual challenges' }
              ].map(type => (
                <label key={type.value} className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={preferences.eventTypes.includes(type.value)}
                    onChange={() => handleEventTypeToggle(type.value)}
                  />
                  <span>{type.label}</span>
                </label>
              ))}
            </div>

            <h4 className="subsection-title">Distance Preferences</h4>
            <div className="slider-group">
              <label>Show events within {preferences.maxDistance} miles</label>
              <input
                type="range"
                min="10"
                max="200"
                step="10"
                value={preferences.maxDistance}
                onChange={(e) => setPreferences(prev => ({
                  ...prev,
                  maxDistance: parseInt(e.target.value)
                }))}
                className="distance-slider"
              />
              <div className="slider-labels">
                <span>10 mi</span>
                <span>200 mi</span>
              </div>
            </div>

            <h4 className="subsection-title">Location Radius</h4>
            <div className="slider-group">
              <label>Show events within {preferences.locationRadius} miles from your location</label>
              <input
                type="range"
                min="5"
                max="100"
                step="5"
                value={preferences.locationRadius}
                onChange={(e) => setPreferences(prev => ({
                  ...prev,
                  locationRadius: parseInt(e.target.value)
                }))}
                className="distance-slider"
              />
              <div className="slider-labels">
                <span>5 mi</span>
                <span>100 mi</span>
              </div>
            </div>
          </div>

          <div className="preference-section expandable">
            <button
              className="expandable-header"
              onClick={() => toggleExpanded('why')}
            >
              <span>Why am I seeing these recommendations?</span>
              {expandedSection === 'why' ? <FiChevronUp /> : <FiChevronDown />}
            </button>
            {expandedSection === 'why' && (
              <div className="expandable-content">
                <p>
                  We recommend events and challenges based on your recent activity patterns, including:
                </p>
                <ul>
                  <li>Your primary sport and training frequency</li>
                  <li>Typical distances and pace from your activities</li>
                  <li>Location and geographic preferences</li>
                  <li>Events your friends and club members are interested in</li>
                  <li>Challenges you've completed or shown interest in</li>
                  <li>Training progression indicators (increasing mileage, speed work)</li>
                </ul>
                <p>
                  We never share your personal data with event organizers unless you explicitly register for their event.
                </p>
              </div>
            )}
          </div>

          <div className="preferences-actions">
            <Button variant="primary" onClick={handleSave}>
              Save Preferences
            </Button>
          </div>
        </div>
      </div>

      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      )}
    </div>
  );
};

export default Preferences;


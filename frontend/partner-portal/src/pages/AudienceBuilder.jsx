import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FiUsers, FiMapPin, FiActivity, FiTrendingUp, FiUser, FiArrowLeft } from 'react-icons/fi';
import './AudienceBuilder.css';

const AudienceBuilder = () => {
  const navigate = useNavigate();
  
  const [filters, setFilters] = useState({
    geography: {
      country: 'US',
      states: [],
      cities: [],
      radius: 50
    },
    trainingActivity: [],
    engagementHistory: [],
    demographics: {
      ageRange: [18, 65],
      gender: 'all'
    }
  });

  const [estimatedAudience, setEstimatedAudience] = useState(125000);

  const trainingActivityOptions = [
    { value: 'active_racer', label: 'Active Race Participant', description: '5+ races in past year' },
    { value: 'new_racer', label: 'New to Racing', description: '2-5 races in past year' },
    { value: 'casual', label: 'Casual Athlete', description: '0-1 races in past year' }
  ];

  const engagementOptions = [
    { value: 'previous_participants', label: 'Previous Challenge Participants', description: 'Completed your past challenges' },
    { value: 'brand_followers', label: 'Brand Followers', description: 'Part of your club' },
    { value: 'high_engagers', label: 'High Engagers', description: 'Frequently interact with your content' }
  ];

  const sampleProfiles = [
    {
      id: 1,
      name: 'Sarah M.',
      location: 'San Francisco, CA',
      activities: '42 runs this month',
      avgDistance: '6.2 mi average',
      races: 'Active Race Participant',
      avatar: '🏃‍♀️',
      brandEngagement: {
        wearsBrooks: true,
        shoe: 'Ghost 15',
        challengesCompleted: 3
      }
    },
    {
      id: 2,
      name: 'Mike T.',
      location: 'Seattle, WA',
      activities: '28 runs this month',
      avgDistance: '4.8 mi average',
      races: 'New to Racing',
      avatar: '🏃‍♂️',
      brandEngagement: {
        wearsBrooks: true,
        shoe: 'Adrenaline GTS 23',
        challengesCompleted: 1
      }
    },
    {
      id: 3,
      name: 'Jessica L.',
      location: 'Portland, OR',
      activities: '35 runs this month',
      avgDistance: '8.1 mi average',
      races: 'Active Race Participant',
      avatar: '🏃‍♀️',
      brandEngagement: {
        wearsBrooks: true,
        shoe: 'Glycerin 20',
        challengesCompleted: 5
      }
    }
  ];

  const handleTrainingActivityToggle = (value) => {
    setFilters(prev => ({
      ...prev,
      trainingActivity: prev.trainingActivity.includes(value)
        ? prev.trainingActivity.filter(v => v !== value)
        : [...prev.trainingActivity, value]
    }));
    
    // Simulate audience size change
    setEstimatedAudience(prev => 
      filters.trainingActivity.includes(value) ? prev + 25000 : prev - 25000
    );
  };

  const handleEngagementToggle = (value) => {
    setFilters(prev => ({
      ...prev,
      engagementHistory: prev.engagementHistory.includes(value)
        ? prev.engagementHistory.filter(v => v !== value)
        : [...prev.engagementHistory, value]
    }));
    
    setEstimatedAudience(prev => 
      filters.engagementHistory.includes(value) ? prev - 15000 : prev + 15000
    );
  };

  const handleSaveAudience = () => {
    // Save audience and navigate to campaign creation
    navigate('/campaign/create', { state: { audience: filters, audienceSize: estimatedAudience } });
  };

  return (
    <div className="audience-builder-page">
      <header className="portal-header">
        <div className="container">
          <div className="header-content">
            <button className="back-button" onClick={() => navigate('/')}>
              <FiArrowLeft size={20} />
              <span>Back to Dashboard</span>
            </button>
            <h1>Audience Builder</h1>
          </div>
        </div>
      </header>

      <div className="audience-builder-content container">
        <div className="builder-layout">
          {/* Filters Section */}
          <div className="filters-panel">
            <div className="panel-header">
              <h2>Target Audience Filters</h2>
              <p>Define your ideal audience for this campaign</p>
            </div>

            {/* Geography Filter */}
            <div className="filter-section">
              <div className="filter-header">
                <FiMapPin className="filter-icon" />
                <h3>Geography</h3>
              </div>
              <div className="filter-content">
                <div className="form-group">
                  <label>Country</label>
                  <select 
                    value={filters.geography.country}
                    onChange={(e) => setFilters(prev => ({
                      ...prev,
                      geography: { ...prev.geography, country: e.target.value }
                    }))}
                  >
                    <option value="US">United States</option>
                    <option value="UK">United Kingdom</option>
                    <option value="CA">Canada</option>
                    <option value="AU">Australia</option>
                  </select>
                </div>
                
                <div className="form-group">
                  <label>Target States/Regions</label>
                  <input 
                    type="text" 
                    placeholder="e.g., California, Oregon, Washington"
                    onChange={(e) => {
                      const states = e.target.value.split(',').map(s => s.trim()).filter(Boolean);
                      setFilters(prev => ({
                        ...prev,
                        geography: { ...prev.geography, states }
                      }));
                    }}
                  />
                </div>

                <div className="form-group">
                  <label>Radius: {filters.geography.radius} miles</label>
                  <input 
                    type="range"
                    min="10"
                    max="200"
                    step="10"
                    value={filters.geography.radius}
                    onChange={(e) => setFilters(prev => ({
                      ...prev,
                      geography: { ...prev.geography, radius: parseInt(e.target.value) }
                    }))}
                    className="slider"
                  />
                  <div className="slider-labels">
                    <span>10 mi</span>
                    <span>200 mi</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Training Activity Filter */}
            <div className="filter-section">
              <div className="filter-header">
                <FiActivity className="filter-icon" />
                <h3>Training Activity</h3>
              </div>
              <div className="filter-content">
                {trainingActivityOptions.map(option => (
                  <label key={option.value} className="checkbox-option">
                    <input
                      type="checkbox"
                      checked={filters.trainingActivity.includes(option.value)}
                      onChange={() => handleTrainingActivityToggle(option.value)}
                    />
                    <div className="option-details">
                      <strong>{option.label}</strong>
                      <span className="option-description">{option.description}</span>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            {/* Engagement Filter */}
            <div className="filter-section">
              <div className="filter-header">
                <FiTrendingUp className="filter-icon" />
                <h3>Engagement</h3>
              </div>
              <div className="filter-content">
                {engagementOptions.map(option => (
                  <label key={option.value} className="checkbox-option">
                    <input
                      type="checkbox"
                      checked={filters.engagementHistory.includes(option.value)}
                      onChange={() => handleEngagementToggle(option.value)}
                    />
                    <div className="option-details">
                      <strong>{option.label}</strong>
                      <span className="option-description">{option.description}</span>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            {/* Demographics Filter */}
            <div className="filter-section">
              <div className="filter-header">
                <FiUser className="filter-icon" />
                <h3>Demographics</h3>
              </div>
              <div className="filter-content">
                <div className="form-group">
                  <label>Age Range: {filters.demographics.ageRange[0]} - {filters.demographics.ageRange[1]}</label>
                  <div className="age-range-inputs">
                    <input
                      type="number"
                      min="18"
                      max="80"
                      value={filters.demographics.ageRange[0]}
                      onChange={(e) => setFilters(prev => ({
                        ...prev,
                        demographics: {
                          ...prev.demographics,
                          ageRange: [parseInt(e.target.value), prev.demographics.ageRange[1]]
                        }
                      }))}
                    />
                    <span>to</span>
                    <input
                      type="number"
                      min="18"
                      max="80"
                      value={filters.demographics.ageRange[1]}
                      onChange={(e) => setFilters(prev => ({
                        ...prev,
                        demographics: {
                          ...prev.demographics,
                          ageRange: [prev.demographics.ageRange[0], parseInt(e.target.value)]
                        }
                      }))}
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label>Gender</label>
                  <select 
                    value={filters.demographics.gender}
                    onChange={(e) => setFilters(prev => ({
                      ...prev,
                      demographics: { ...prev.demographics, gender: e.target.value }
                    }))}
                  >
                    <option value="all">All</option>
                    <option value="male">Male</option>
                    <option value="female">Female</option>
                    <option value="other">Other</option>
                  </select>
                </div>
              </div>
            </div>
          </div>

          {/* Preview Section */}
          <div className="preview-panel">
            <div className="audience-estimate">
              <div className="estimate-header">
                <FiUsers size={32} className="estimate-icon" />
                <div>
                  <h2>Estimated Audience</h2>
                  <p>Based on your selected filters</p>
                </div>
              </div>
              <div className="estimate-number">
                {estimatedAudience.toLocaleString()}
              </div>
              <p className="estimate-description">
                Athletes match your targeting criteria
              </p>
            </div>

            <div className="sample-profiles">
              <h3>Sample Audience Profiles</h3>
              <p className="section-description">Here's who you'll reach with these filters</p>
              
              <div className="profiles-list">
                {sampleProfiles.map(profile => (
                  <div key={profile.id} className="profile-card">
                    <div className="profile-avatar">{profile.avatar}</div>
                    <div className="profile-info">
                      <h4>{profile.name}</h4>
                      <div className="profile-detail">
                        <FiMapPin size={14} />
                        <span>{profile.location}</span>
                      </div>
                      <div className="profile-detail">
                        <FiActivity size={14} />
                        <span>{profile.activities}</span>
                      </div>
                      <div className="profile-stats">
                        <span className="stat-item">{profile.avgDistance}</span>
                        <span className="stat-divider">•</span>
                        <span className="stat-item">{profile.races}</span>
                      </div>
                      
                      {profile.brandEngagement && (
                        <div className="brand-engagement">
                          <div className="engagement-badge">
                            <span className="badge-icon">👟</span>
                            <span>Wears Brooks {profile.brandEngagement.shoe}</span>
                          </div>
                          <div className="engagement-badge">
                            <span className="badge-icon">🏆</span>
                            <span>{profile.brandEngagement.challengesCompleted} Brooks challenges completed</span>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="action-buttons">
              <button className="btn btn-secondary" onClick={() => navigate('/')}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={handleSaveAudience}>
                Continue to Campaign
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AudienceBuilder;


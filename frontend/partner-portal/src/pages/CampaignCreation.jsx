import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { FiArrowLeft, FiCheck, FiUpload, FiEye } from 'react-icons/fi';
import './CampaignCreation.css';

const CampaignCreation = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const audienceData = location.state || {};

  const [currentStep, setCurrentStep] = useState(1);
  const [campaignData, setCampaignData] = useState({
    // Challenge Details
    challengeName: '',
    challengeType: 'distance',
    startDate: '',
    endDate: '',
    description: '',
    goal: '',
    
    // Creative Assets
    heroImage: null,
    badgeImage: null,
    
    // Messaging
    customMessage: '',
    callToAction: 'Join Challenge',
    
    // Budget & Duration
    pricingModel: 'CPS',
    budget: '',
    duration: 30,
    targetImpressions: ''
  });

  const steps = [
    { number: 1, title: 'Challenge Details', completed: currentStep > 1 },
    { number: 2, title: 'Creative Assets', completed: currentStep > 2 },
    { number: 3, title: 'Messaging', completed: currentStep > 3 },
    { number: 4, title: 'Budget & Launch', completed: currentStep > 4 }
  ];

  const handleInputChange = (field, value) => {
    setCampaignData(prev => ({ ...prev, [field]: value }));
  };

  const handleFileUpload = (field, event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setCampaignData(prev => ({ ...prev, [field]: reader.result }));
      };
      reader.readAsDataURL(file);
    }
  };

  const handleNext = () => {
    if (currentStep < 4) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleLaunch = () => {
    // Navigate to performance page with mock campaign
    navigate('/performance/new-campaign');
  };

  const calculateEstimatedCost = () => {
    const { pricingModel, budget, duration } = campaignData;
    const audienceSize = audienceData.audienceSize || 125000;
    
    if (!budget) return 'N/A';
    
    if (pricingModel === 'CPS') {
      return `~${Math.round(parseInt(budget) / 15)} signups`;
    } else if (pricingModel === 'CPM') {
      return `~${Math.round((parseInt(budget) / 10) * 1000).toLocaleString()} impressions`;
    } else {
      return `~${Math.round(parseInt(budget) / 2)} clicks`;
    }
  };

  return (
    <div className="campaign-creation-page">
      <header className="portal-header">
        <div className="container">
          <div className="header-content">
            <button className="back-button" onClick={() => navigate('/audience-builder')}>
              <FiArrowLeft size={20} />
              <span>Back to Audience Builder</span>
            </button>
            <h1>Create New Challenge Campaign</h1>
          </div>
        </div>
      </header>

      {/* Progress Indicator */}
      <div className="progress-section">
        <div className="container">
          <div className="progress-steps">
            {steps.map((step, index) => (
              <React.Fragment key={step.number}>
                <div 
                  className={`progress-step ${currentStep === step.number ? 'active' : ''} ${step.completed ? 'completed' : ''}`}
                  onClick={() => setCurrentStep(step.number)}
                >
                  <div className="step-number">
                    {step.completed ? <FiCheck size={20} /> : step.number}
                  </div>
                  <span className="step-title">{step.title}</span>
                </div>
                {index < steps.length - 1 && (
                  <div className={`progress-line ${step.completed ? 'completed' : ''}`} />
                )}
              </React.Fragment>
            ))}
          </div>
        </div>
      </div>

      <div className="campaign-content container">
        <div className="creation-layout">
          {/* Form Section */}
          <div className="form-panel">
            {/* Step 1: Challenge Details */}
            {currentStep === 1 && (
              <div className="form-step">
                <h2>Challenge Details</h2>
                <p className="step-description">Set up the basic information for your challenge</p>

                <div className="form-group">
                  <label>Challenge Name *</label>
                  <input
                    type="text"
                    placeholder="e.g., December 10K x Brooks Challenge"
                    value={campaignData.challengeName}
                    onChange={(e) => handleInputChange('challengeName', e.target.value)}
                  />
                </div>

                <div className="form-group">
                  <label>Challenge Type *</label>
                  <select
                    value={campaignData.challengeType}
                    onChange={(e) => handleInputChange('challengeType', e.target.value)}
                  >
                    <option value="distance">Distance Challenge</option>
                    <option value="time">Time Challenge</option>
                    <option value="frequency">Activity Frequency</option>
                    <option value="elevation">Elevation Challenge</option>
                  </select>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Start Date *</label>
                    <input
                      type="date"
                      value={campaignData.startDate}
                      onChange={(e) => handleInputChange('startDate', e.target.value)}
                    />
                  </div>
                  <div className="form-group">
                    <label>End Date *</label>
                    <input
                      type="date"
                      value={campaignData.endDate}
                      onChange={(e) => handleInputChange('endDate', e.target.value)}
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label>Goal *</label>
                  <input
                    type="text"
                    placeholder="e.g., Run 10K total distance"
                    value={campaignData.goal}
                    onChange={(e) => handleInputChange('goal', e.target.value)}
                  />
                </div>

                <div className="form-group">
                  <label>Description</label>
                  <textarea
                    rows="4"
                    placeholder="Describe your challenge and what makes it special..."
                    value={campaignData.description}
                    onChange={(e) => handleInputChange('description', e.target.value)}
                  />
                </div>
              </div>
            )}

            {/* Step 2: Creative Assets */}
            {currentStep === 2 && (
              <div className="form-step">
                <h2>Creative Assets</h2>
                <p className="step-description">Upload images to make your challenge stand out</p>

                <div className="form-group">
                  <label>Hero Image *</label>
                  <p className="field-hint">Recommended size: 1200x630px</p>
                  <div className="upload-area">
                    <input
                      type="file"
                      id="heroImage"
                      accept="image/*"
                      onChange={(e) => handleFileUpload('heroImage', e)}
                      style={{ display: 'none' }}
                    />
                    <label htmlFor="heroImage" className="upload-button">
                      <FiUpload size={24} />
                      <span>Click to upload or drag and drop</span>
                    </label>
                    {campaignData.heroImage && (
                      <div className="uploaded-preview">
                        <img src={campaignData.heroImage} alt="Hero" />
                      </div>
                    )}
                  </div>
                </div>

                <div className="form-group">
                  <label>Challenge Badge *</label>
                  <p className="field-hint">Recommended size: 400x400px</p>
                  <div className="upload-area">
                    <input
                      type="file"
                      id="badgeImage"
                      accept="image/*"
                      onChange={(e) => handleFileUpload('badgeImage', e)}
                      style={{ display: 'none' }}
                    />
                    <label htmlFor="badgeImage" className="upload-button">
                      <FiUpload size={24} />
                      <span>Click to upload or drag and drop</span>
                    </label>
                    {campaignData.badgeImage && (
                      <div className="uploaded-preview badge-preview">
                        <img src={campaignData.badgeImage} alt="Badge" />
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Step 3: Messaging */}
            {currentStep === 3 && (
              <div className="form-step">
                <h2>Challenge Messaging</h2>
                <p className="step-description">Craft your message to attract participants</p>

                <div className="form-group">
                  <label>Custom Message *</label>
                  <textarea
                    rows="4"
                    placeholder="Write a compelling message to encourage athletes to join..."
                    value={campaignData.customMessage}
                    onChange={(e) => handleInputChange('customMessage', e.target.value)}
                  />
                  <p className="field-hint">{campaignData.customMessage.length}/280 characters</p>
                </div>

                <div className="form-group">
                  <label>Call to Action Button</label>
                  <input
                    type="text"
                    placeholder="e.g., Join Challenge, Sign Up Now"
                    value={campaignData.callToAction}
                    onChange={(e) => handleInputChange('callToAction', e.target.value)}
                  />
                </div>
              </div>
            )}

            {/* Step 4: Budget & Launch */}
            {currentStep === 4 && (
              <div className="form-step">
                <h2>Budget & Campaign Duration</h2>
                <p className="step-description">Set your budget and choose your pricing model</p>

                <div className="form-group">
                  <label>Pricing Model *</label>
                  <div className="pricing-models">
                    <label className={`pricing-option ${campaignData.pricingModel === 'CPS' ? 'selected' : ''}`}>
                      <input
                        type="radio"
                        name="pricingModel"
                        value="CPS"
                        checked={campaignData.pricingModel === 'CPS'}
                        onChange={(e) => handleInputChange('pricingModel', e.target.value)}
                      />
                      <div className="pricing-details">
                        <strong>CPS - Cost Per Signup</strong>
                        <span>Pay only when athletes join your challenge</span>
                        <span className="pricing-rate">~$15 per signup</span>
                      </div>
                    </label>

                    <label className={`pricing-option ${campaignData.pricingModel === 'CPM' ? 'selected' : ''}`}>
                      <input
                        type="radio"
                        name="pricingModel"
                        value="CPM"
                        checked={campaignData.pricingModel === 'CPM'}
                        onChange={(e) => handleInputChange('pricingModel', e.target.value)}
                      />
                      <div className="pricing-details">
                        <strong>CPM - Cost Per Thousand Impressions</strong>
                        <span>Pay for every 1,000 views of your challenge</span>
                        <span className="pricing-rate">~$10 per 1,000 impressions</span>
                      </div>
                    </label>

                    <label className={`pricing-option ${campaignData.pricingModel === 'CPC' ? 'selected' : ''}`}>
                      <input
                        type="radio"
                        name="pricingModel"
                        value="CPC"
                        checked={campaignData.pricingModel === 'CPC'}
                        onChange={(e) => handleInputChange('pricingModel', e.target.value)}
                      />
                      <div className="pricing-details">
                        <strong>CPC - Cost Per Click</strong>
                        <span>Pay when athletes click to view details</span>
                        <span className="pricing-rate">~$2 per click</span>
                      </div>
                    </label>
                  </div>
                </div>

                <div className="form-group">
                  <label>Total Budget *</label>
                  <input
                    type="text"
                    placeholder="Enter amount without currency symbol"
                    value={campaignData.budget}
                    onChange={(e) => handleInputChange('budget', e.target.value)}
                  />
                  <p className="field-hint">Budget will appear as XX in the interface</p>
                </div>

                <div className="form-group">
                  <label>Campaign Duration: {campaignData.duration} days</label>
                  <input
                    type="range"
                    min="7"
                    max="90"
                    step="1"
                    value={campaignData.duration}
                    onChange={(e) => handleInputChange('duration', parseInt(e.target.value))}
                    className="slider"
                  />
                  <div className="slider-labels">
                    <span>7 days</span>
                    <span>90 days</span>
                  </div>
                </div>

                <div className="estimated-results">
                  <h4>Estimated Results</h4>
                  <div className="result-item">
                    <span>Target Audience:</span>
                    <strong>{(audienceData.audienceSize || 125000).toLocaleString()} athletes</strong>
                  </div>
                  <div className="result-item">
                    <span>Expected Outcome:</span>
                    <strong>{calculateEstimatedCost()}</strong>
                  </div>
                </div>
              </div>
            )}

            {/* Navigation Buttons */}
            <div className="form-actions">
              {currentStep > 1 && (
                <button className="btn btn-secondary" onClick={handleBack}>
                  Back
                </button>
              )}
              {currentStep < 4 ? (
                <button className="btn btn-primary" onClick={handleNext}>
                  Continue
                </button>
              ) : (
                <button className="btn btn-primary" onClick={handleLaunch}>
                  Launch Campaign
                </button>
              )}
            </div>
          </div>

          {/* Live Preview Panel */}
          <div className="preview-panel">
            <div className="preview-header">
              <FiEye size={20} />
              <h3>Live Preview</h3>
            </div>
            <p className="preview-description">How your challenge will appear to athletes</p>

            <div className="challenge-preview-card">
              {campaignData.heroImage ? (
                <img src={campaignData.heroImage} alt="Challenge" className="preview-hero" />
              ) : (
                <div className="preview-placeholder">Hero Image</div>
              )}
              
              <div className="preview-content">
                {campaignData.badgeImage && (
                  <img src={campaignData.badgeImage} alt="Badge" className="preview-badge" />
                )}
                
                <h4>{campaignData.challengeName || 'Challenge Name'}</h4>
                
                <div className="preview-meta">
                  {campaignData.startDate && campaignData.endDate && (
                    <span className="preview-dates">
                      {new Date(campaignData.startDate).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })} - {new Date(campaignData.endDate).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                    </span>
                  )}
                  {campaignData.goal && (
                    <span className="preview-goal">{campaignData.goal}</span>
                  )}
                </div>

                {campaignData.customMessage && (
                  <p className="preview-message">{campaignData.customMessage}</p>
                )}

                <button className="preview-cta btn btn-primary">
                  {campaignData.callToAction}
                </button>

                <div className="preview-sponsor">
                  <span>Sponsored by Brooks Running</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CampaignCreation;


import React from 'react';
import { useNavigate } from 'react-router-dom';
import './CampaignTable.css';

const CampaignTable = ({ campaigns }) => {
  const navigate = useNavigate();

  return (
    <div className="campaign-table-container">
      <div className="table-header">
        <h3>Active Challenges</h3>
      </div>
      
      <div className="campaign-table">
        <div className="table-row header-row">
          <div className="table-cell">Challenge Name</div>
          <div className="table-cell">Status</div>
          <div className="table-cell">Impressions</div>
          <div className="table-cell">Signups</div>
          <div className="table-cell">Participants</div>
        </div>
        
        {campaigns.map(campaign => (
          <div 
            key={campaign.id} 
            className="table-row data-row"
            onClick={() => navigate(`/performance/${campaign.id}`)}
          >
            <div className="table-cell campaign-name">
              <div className="name-primary">{campaign.name}</div>
            </div>
            <div className="table-cell">
              <span className={`status-badge ${campaign.status}`}>
                {campaign.status.toUpperCase()}
              </span>
            </div>
            <div className="table-cell">{campaign.performance.impressions.toLocaleString()}</div>
            <div className="table-cell">{campaign.performance.signups.toLocaleString()}</div>
            <div className="table-cell">{campaign.performance.participants}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default CampaignTable;


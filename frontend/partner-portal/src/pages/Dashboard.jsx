import React from 'react';
import { useNavigate } from 'react-router-dom';
import DashboardStats from '../components/DashboardStats';
import CampaignTable from '../components/CampaignTable';
import { Button } from '../../../shared/components/Button';
import { campaigns, partnerProfiles } from '../data/mockData';
import './Dashboard.css';

const Dashboard = () => {
  const navigate = useNavigate();
  const partner = partnerProfiles.brand; // Brooks Running
  
  // Filter to show only Brooks campaigns
  const brooksCampaigns = campaigns.filter(c => c.partnerId === partner.id);
  
  // Calculate stats
  const stats = {
    activeChallenges: brooksCampaigns.length,
    totalImpressions: brooksCampaigns.reduce((sum, c) => sum + c.performance.impressions, 0),
    participationRate: (brooksCampaigns.reduce((sum, c) => sum + c.performance.participationRate, 0) / brooksCampaigns.length).toFixed(1),
    participants: brooksCampaigns.reduce((sum, c) => sum + c.performance.participants, 0)
  };

  return (
    <div className="dashboard-page">
      <header className="portal-header">
        <div className="container">
          <div className="header-content">
            <h1>Strava Events Partner</h1>
            <div className="user-menu">
              <span>{partner.name}</span>
            </div>
          </div>
        </div>
      </header>

      <div className="container">
        <div className="welcome-section">
          <h2>Welcome back, {partner.name}</h2>
          <Button 
            variant="primary"
            onClick={() => navigate('/audience-builder')}
          >
            + Create New Challenge
          </Button>
        </div>

        <DashboardStats stats={stats} />
        <CampaignTable campaigns={brooksCampaigns} />
      </div>
    </div>
  );
};

export default Dashboard;


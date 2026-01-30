import React from 'react';
import './DashboardStats.css';

const DashboardStats = ({ stats }) => {
  return (
    <div className="dashboard-stats">
      <div className="stat-card">
        <div className="stat-label">Active Challenges</div>
        <div className="stat-value">{stats.activeChallenges}</div>
      </div>
      
      <div className="stat-card">
        <div className="stat-label">Total Impressions</div>
        <div className="stat-value">{stats.totalImpressions.toLocaleString()}</div>
      </div>
      
      <div className="stat-card">
        <div className="stat-label">Participation Rate</div>
        <div className="stat-value">{stats.participationRate}%</div>
      </div>
      
      <div className="stat-card">
        <div className="stat-label">Challenge Participants</div>
        <div className="stat-value">{stats.participants.toLocaleString()}</div>
      </div>
    </div>
  );
};

export default DashboardStats;


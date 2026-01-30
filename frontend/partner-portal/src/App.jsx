import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import AudienceBuilder from './pages/AudienceBuilder';
import CampaignCreation from './pages/CampaignCreation';
import CampaignPerformance from './pages/CampaignPerformance';
import '../../shared/styles/strava-theme.css';

function App() {
  return (
    <Router>
      <div className="app">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/audience-builder" element={<AudienceBuilder />} />
          <Route path="/campaign/create" element={<CampaignCreation />} />
          <Route path="/performance/:id" element={<CampaignPerformance />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

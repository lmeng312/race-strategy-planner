import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import EventsHub from './pages/EventsHub';
import ActivityDetail from './pages/ActivityDetail';
import Preferences from './pages/Preferences';
import '../../shared/styles/strava-theme.css';

function App() {
  return (
    <Router>
      <div className="app">
        <Routes>
          <Route path="/" element={<EventsHub />} />
          <Route path="/events" element={<EventsHub />} />
          <Route path="/activities/:id" element={<ActivityDetail />} />
          <Route path="/preferences" element={<Preferences />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

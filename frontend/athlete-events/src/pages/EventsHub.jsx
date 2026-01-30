import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FiBell, FiSettings } from 'react-icons/fi';
import EventCard from '../components/EventCard';
import EventDetailModal from '../components/EventDetailModal';
import FilterSidebar from '../components/FilterSidebar';
import NotificationCard from '../components/NotificationCard';
import { mockEvents, mockNotifications, userProfile } from '../data/mockData';
import { Toast } from '../../../shared/components/Toast';
import './EventsHub.css';

const EventsHub = () => {
  const [activeTab, setActiveTab] = useState('recommended');
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [showNotifications, setShowNotifications] = useState(false);
  const [savedEvents, setSavedEvents] = useState(new Set());
  const [filters, setFilters] = useState({
    sports: [],
    brands: [],
    maxDistance: 100,
    radius: 50,
    search: ''
  });
  const [toast, setToast] = useState(null);

  const handleFilterChange = (key, value, checked) => {
    if (key === 'reset') {
      setFilters({ sports: [], brands: [], maxDistance: 100, radius: 50, search: '' });
      return;
    }

    if (key === 'sports' || key === 'brands') {
      setFilters(prev => ({
        ...prev,
        [key]: checked 
          ? [...prev[key], value]
          : prev[key].filter(item => item !== value)
      }));
    } else {
      setFilters(prev => ({ ...prev, [key]: value }));
    }
  };

  const handleNotifyBrand = (brand) => {
    setToast({
      message: `You'll be notified about new challenges from ${brand}!`,
      type: 'success'
    });
    setTimeout(() => setToast(null), 3000);
  };

  const handleSaveEvent = (event) => {
    setSavedEvents(prev => {
      const newSet = new Set(prev);
      if (newSet.has(event.id)) {
        newSet.delete(event.id);
        setToast({
          message: `Removed "${event.name}" from saved events`,
          type: 'info'
        });
      } else {
        newSet.add(event.id);
        setToast({
          message: `Saved "${event.name}" for later!`,
          type: 'success'
        });
      }
      setTimeout(() => setToast(null), 3000);
      return newSet;
    });
  };

  const filteredEvents = mockEvents.filter(event => {
    // Filter by sport
    if (filters.sports.length > 0 && !filters.sports.includes(event.type)) {
      return false;
    }
    
    // Filter by brand
    if (filters.brands.length > 0) {
      if (!event.brand || !filters.brands.includes(event.brand)) {
        return false;
      }
    }
    
    // Filter by search
    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      const matchesName = event.name.toLowerCase().includes(searchLower);
      const matchesLocation = event.location.city.toLowerCase().includes(searchLower);
      const matchesOrganizer = event.organizer.toLowerCase().includes(searchLower);
      
      if (!matchesName && !matchesLocation && !matchesOrganizer) {
        return false;
      }
    }
    
    return true;
  });

  const recommendedEvents = filteredEvents.filter(e => e.recommendationReason);
  const savedEvents = filteredEvents.filter(e => e.saved);
  const nearbyEvents = filteredEvents.filter(e => e.location.distance < filters.radius);

  const getEvents = () => {
    switch (activeTab) {
      case 'recommended':
        return recommendedEvents;
      case 'nearby':
        return nearbyEvents;
      case 'saved':
        return savedEvents;
      default:
        return recommendedEvents;
    }
  };

  return (
    <div className="events-hub">
      <header className="hub-header">
        <div className="container">
          <div className="header-content">
            <div className="logo">
              <svg className="logo-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M15.387 17.944l-2.089-4.116h-3.065L15.387 24l5.15-10.172h-3.066m-7.008-5.599l2.836 5.598h4.172L10.463 0l-7 13.828h4.169" fill="#FC4C02"/>
              </svg>
              <h1>Strava Events</h1>
            </div>
            <div className="header-actions">
              <div className="notification-wrapper">
                <button 
                  className="notification-btn"
                  onClick={() => setShowNotifications(!showNotifications)}
                >
                  <FiBell size={20} />
                  {mockNotifications.filter(n => !n.read).length > 0 && (
                    <span className="notification-badge"></span>
                  )}
                </button>
                {showNotifications && (
                  <div className="notifications-dropdown">
                    <h3>Notifications</h3>
                    <div className="notifications-list">
                      {mockNotifications.map(notification => (
                        <NotificationCard
                          key={notification.id}
                          notification={notification}
                          onEventClick={setSelectedEvent}
                        />
                      ))}
                    </div>
                  </div>
                )}
              </div>
              <Link to="/preferences" className="settings-btn" title="Notification Preferences">
                <FiSettings size={20} />
              </Link>
              <div className="user-avatar">
                {userProfile.name.charAt(0)}
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="container">
        <div className="hub-tabs">
          <button 
            className={`tab ${activeTab === 'recommended' ? 'active' : ''}`}
            onClick={() => setActiveTab('recommended')}
          >
            Recommended for You
          </button>
          <button 
            className={`tab ${activeTab === 'nearby' ? 'active' : ''}`}
            onClick={() => setActiveTab('nearby')}
          >
            Nearby
          </button>
          <button 
            className={`tab ${activeTab === 'saved' ? 'active' : ''}`}
            onClick={() => setActiveTab('saved')}
          >
            Saved
          </button>
        </div>

        <div className="hub-content">
          <aside className="hub-sidebar">
            <FilterSidebar 
              filters={filters}
              onFilterChange={handleFilterChange}
            />
          </aside>

          <main className="hub-main">
            <div className="events-grid">
              {getEvents().map(event => (
                <EventCard
                  key={event.id}
                  event={event}
                  onEventClick={setSelectedEvent}
                  onNotifyBrand={handleNotifyBrand}
                  onSave={handleSaveEvent}
                  isSaved={savedEvents.has(event.id)}
                />
              ))}
            </div>

            {getEvents().length === 0 && (
              <div className="empty-state">
                <p>No events match your filters</p>
                <button 
                  className="btn btn-secondary"
                  onClick={() => handleFilterChange('reset')}
                >
                  Reset Filters
                </button>
              </div>
            )}
          </main>
        </div>
      </div>

      {selectedEvent && (
        <EventDetailModal
          event={selectedEvent}
          onClose={() => setSelectedEvent(null)}
          onNotifyBrand={handleNotifyBrand}
          onSave={handleSaveEvent}
          isSaved={savedEvents.has(selectedEvent.id)}
        />
      )}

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

export default EventsHub;


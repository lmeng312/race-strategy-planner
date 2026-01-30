import React, { useState } from 'react';
import './FilterSidebar.css';

const FilterSidebar = ({ filters, onFilterChange }) => {
  const [expanded, setExpanded] = useState({
    sport: true,
    brands: true,
    distance: true,
    date: true,
    location: true
  });

  const toggleSection = (section) => {
    setExpanded(prev => ({ ...prev, [section]: !prev[section] }));
  };

  return (
    <div className="filter-sidebar">
      <h3 className="filter-title">Filters</h3>

      <div className="search-section">
        <input
          type="text"
          placeholder="Search events..."
          value={filters.search || ''}
          onChange={(e) => onFilterChange('search', e.target.value)}
          className="search-input"
        />
      </div>

      <div className="filter-section">
        <button 
          className="filter-header" 
          onClick={() => toggleSection('sport')}
        >
          <span>Sport</span>
          <span className="toggle-icon">{expanded.sport ? '▼' : '▶'}</span>
        </button>
        {expanded.sport && (
          <div className="filter-content">
            {['Running', 'Cycling', 'Triathlon'].map(sport => (
              <label key={sport} className="checkbox-label">
                <input
                  type="checkbox"
                  checked={filters.sports?.includes(sport.toLowerCase())}
                  onChange={(e) => onFilterChange('sports', sport.toLowerCase(), e.target.checked)}
                />
                <span>{sport}</span>
              </label>
            ))}
          </div>
        )}
      </div>

      <div className="filter-section">
        <button 
          className="filter-header" 
          onClick={() => toggleSection('brands')}
        >
          <span>Brands</span>
          <span className="toggle-icon">{expanded.brands ? '▼' : '▶'}</span>
        </button>
        {expanded.brands && (
          <div className="filter-content">
            {['Brooks Running', 'Nike', 'Adidas', 'Asics'].map(brand => (
              <label key={brand} className="checkbox-label">
                <input
                  type="checkbox"
                  checked={filters.brands?.includes(brand)}
                  onChange={(e) => onFilterChange('brands', brand, e.target.checked)}
                />
                <span>{brand}</span>
              </label>
            ))}
          </div>
        )}
      </div>

      <div className="filter-section">
        <button 
          className="filter-header" 
          onClick={() => toggleSection('distance')}
        >
          <span>Distance</span>
          <span className="toggle-icon">{expanded.distance ? '▼' : '▶'}</span>
        </button>
        {expanded.distance && (
          <div className="filter-content">
            <div className="range-slider">
              <label>5K - 100 mi</label>
              <input 
                type="range" 
                min="0" 
                max="100" 
                value={filters.maxDistance || 100}
                onChange={(e) => onFilterChange('maxDistance', parseInt(e.target.value))}
              />
            </div>
          </div>
        )}
      </div>

      <div className="filter-section">
        <button 
          className="filter-header" 
          onClick={() => toggleSection('date')}
        >
          <span>Date</span>
          <span className="toggle-icon">{expanded.date ? '▼' : '▶'}</span>
        </button>
        {expanded.date && (
          <div className="filter-content">
            <div className="date-inputs">
              <input 
                type="date" 
                value={filters.startDate || ''}
                onChange={(e) => onFilterChange('startDate', e.target.value)}
              />
              <span>to</span>
              <input 
                type="date" 
                value={filters.endDate || ''}
                onChange={(e) => onFilterChange('endDate', e.target.value)}
              />
            </div>
          </div>
        )}
      </div>

      <div className="filter-section">
        <button 
          className="filter-header" 
          onClick={() => toggleSection('location')}
        >
          <span>Location</span>
          <span className="toggle-icon">{expanded.location ? '▼' : '▶'}</span>
        </button>
        {expanded.location && (
          <div className="filter-content">
            <div className="range-slider">
              <label>Within {filters.radius || 50} miles</label>
              <input 
                type="range" 
                min="5" 
                max="100" 
                step="5"
                value={filters.radius || 50}
                onChange={(e) => onFilterChange('radius', parseInt(e.target.value))}
              />
            </div>
          </div>
        )}
      </div>

      <button 
        className="btn btn-secondary" 
        style={{ width: '100%', marginTop: 'var(--spacing-lg)' }}
        onClick={() => onFilterChange('reset')}
      >
        Reset Filters
      </button>
    </div>
  );
};

export default FilterSidebar;


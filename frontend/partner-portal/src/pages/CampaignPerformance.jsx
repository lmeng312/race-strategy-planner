import React from 'react';
import { useParams } from 'react-router-dom';
import { LineChart, Line, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { campaigns, performanceOverTime, performanceByDay, audienceBreakdown, userDistribution, topCities } from '../data/mockData';
import './CampaignPerformance.css';

const CampaignPerformance = () => {
  const { id } = useParams();
  const campaign = campaigns.find(c => c.id === id) || campaigns[2]; // Default to December 10K
  
  const COLORS = ['#FC4C02', '#FF7043', '#FF9A76', '#FFC1A9', '#FFE8DC'];

  return (
    <div className="performance-page">
      <div className="container">
        <div className="performance-header">
          <div>
            <h1>{campaign.name}</h1>
            <span className={`status-badge ${campaign.status}`}>
              {campaign.status.toUpperCase()}
            </span>
          </div>
          <div className="header-actions">
            <button className="btn btn-secondary btn-sm">Pause</button>
            <button className="btn btn-secondary btn-sm">Edit</button>
            <button className="btn btn-secondary btn-sm">Duplicate</button>
          </div>
        </div>

        <div className="metrics-grid">
          <div className="metric-card">
            <div className="metric-label">Impressions</div>
            <div className="metric-value">{campaign.performance.impressions.toLocaleString()}</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Clicks</div>
            <div className="metric-value">{campaign.performance.clicks.toLocaleString()}</div>
            <div className="metric-sublabel">{campaign.performance.ctr}% CTR</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Signups</div>
            <div className="metric-value">{campaign.performance.signups.toLocaleString()}</div>
            <div className="metric-sublabel">{campaign.performance.signupConversionRate}% CVR</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Challenge Completions</div>
            <div className="metric-value">{campaign.performance.participants}</div>
            <div className="metric-sublabel">{campaign.performance.completions} completed</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Participation Rate</div>
            <div className="metric-value">{campaign.performance.participationRate}%</div>
            <div className="metric-sublabel">(signups/impr)</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Cost per Signup</div>
            <div className="metric-value">XX</div>
          </div>
        </div>

        <div className="participation-funnel">
          <h3>Participation Funnel</h3>
          <div className="funnel-visualization">
            <div className="funnel-step">
              <div className="funnel-label">Impressions</div>
              <div className="funnel-bar" style={{ width: '100%' }}>
                {campaign.performance.impressions.toLocaleString()}
              </div>
              <div className="funnel-percent">100%</div>
            </div>
            <div className="funnel-arrow">→</div>
            <div className="funnel-step">
              <div className="funnel-label">Clicks</div>
              <div className="funnel-bar" style={{ width: `${campaign.performance.ctr * 10}%` }}>
                {campaign.performance.clicks.toLocaleString()}
              </div>
              <div className="funnel-percent">{campaign.performance.ctr}%</div>
            </div>
            <div className="funnel-arrow">→</div>
            <div className="funnel-step">
              <div className="funnel-label">Signups</div>
              <div className="funnel-bar" style={{ width: `${campaign.performance.participationRate * 10}%` }}>
                {campaign.performance.signups.toLocaleString()}
              </div>
              <div className="funnel-percent">{campaign.performance.participationRate}%</div>
            </div>
            <div className="funnel-arrow">→</div>
            <div className="funnel-step">
              <div className="funnel-label">Active</div>
              <div className="funnel-bar" style={{ width: `${(campaign.performance.participants / campaign.performance.impressions * 100) * 10}%` }}>
                {campaign.performance.participants}
              </div>
              <div className="funnel-percent">{(campaign.performance.participants / campaign.performance.signups * 100).toFixed(1)}%</div>
            </div>
            <div className="funnel-arrow">→</div>
            <div className="funnel-step">
              <div className="funnel-label">Complete</div>
              <div className="funnel-bar" style={{ width: `${(campaign.performance.completions / campaign.performance.impressions * 100) * 10}%` }}>
                {campaign.performance.completions}
              </div>
              <div className="funnel-percent">{campaign.performance.completionRate}%</div>
            </div>
          </div>
        </div>

        <div className="charts-section">
          <div className="chart-card">
            <h3>Challenge Engagement Over Time</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={performanceOverTime}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="clicks" stroke="#0066CC" strokeWidth={2} />
                <Line type="monotone" dataKey="signups" stroke="#FC4C02" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="charts-row">
            <div className="chart-card half">
              <h3>User Distribution (by activity level)</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={userDistribution}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${value}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {userDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="chart-card half">
              <h3>Participant Breakdown</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={audienceBreakdown}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${name}: ${value}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {audienceBreakdown.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        <div className="top-cities-section">
          <h3>Top 10 Cities by Participants</h3>
          <div className="cities-table">
            <div className="cities-row header">
              <span>City</span>
              <span>Impressions</span>
              <span>Clicks</span>
              <span>Signups</span>
              <span>Participants</span>
            </div>
            {topCities.map((city, index) => (
              <div key={index} className="cities-row">
                <span>{city.city}, {city.state}</span>
                <span>{city.impressions.toLocaleString()}</span>
                <span>{city.clicks}</span>
                <span>{city.signups}</span>
                <span>{city.participants}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="insights-section">
          <h3>💡 Participant Insights</h3>
          <ul>
            <li>"Challenge Enthusiasts (10+ challenges) have 2.4x higher completion rates"</li>
            <li>"Participants with Brooks gear are 1.8x more likely to complete"</li>
            <li>"Average participant is logging 3.2 miles/week toward goal"</li>
            <li>"{campaign.performance.signupConversionRate}% of clicks convert to signups (above industry average of 25%)"</li>
          </ul>
        </div>

        <div className="export-actions">
          <button className="btn btn-secondary">Export Report PDF</button>
          <button className="btn btn-secondary">Export CSV</button>
          <button className="btn btn-secondary">Share Results</button>
        </div>
      </div>
    </div>
  );
};

export default CampaignPerformance;


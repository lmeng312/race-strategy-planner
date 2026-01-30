# Strava Events Feature - React Prototypes

Two standalone React applications demonstrating the complete Strava Events feature:
1. **Athlete Events App** - For athletes discovering and joining events/challenges
2. **Partner Portal App** - For event organizers and brands managing campaigns

## Features Overview

### Athlete Events App
- Personalized event discovery with smart recommendations
- Filter by sport, distance, date, and location
- Event detail modals with registration information
- Brooks Running brand challenges
- Post-activity event recommendations
- Notification system (weekly digests, early bird alerts, last call reminders)
- User preferences and notification settings

### Partner Portal App
- Dashboard with campaign overview and key metrics
- Brooks Running challenge examples:
  - December 10K x Brooks Challenge
  - Brooks Adrenaline GTS 25 Challenge
  - November 5K x Brooks Challenge
- Detailed performance analytics:
  - Impressions, Clicks, Signups, Participants
  - Click-through rates and conversion metrics
  - Participation funnel visualization
  - User distribution by activity level
  - Geographic performance (top cities)
  - Time-series charts

## Quick Start

### Install All Dependencies

From the `frontend` directory:

```bash
# Install athlete events app
cd athlete-events
npm install

# Install partner portal app
cd ../partner-portal
npm install
```

### Run Both Apps

**Athlete Events App** (runs on port 5173):
```bash
cd athlete-events
npm run dev
```

**Partner Portal** (runs on port 5174):
```bash
cd partner-portal
npm run dev
```

Then open:
- Athlete App: http://localhost:5173
- Partner Portal: http://localhost:5174

## Project Structure

```
frontend/
├── shared/                      # Shared components and styles
│   ├── components/
│   │   ├── Button.jsx          # Reusable button component
│   │   ├── Card.jsx            # Card component
│   │   └── Toast.jsx           # Toast notification
│   └── styles/
│       └── strava-theme.css    # Strava design system
│
├── athlete-events/              # Athlete-facing app
│   ├── src/
│   │   ├── components/         # Event cards, modals, filters
│   │   ├── pages/              # EventsHub, ActivityDetail, Preferences
│   │   ├── data/               # Mock data
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── README.md
│
└── partner-portal/              # Partner-facing app
    ├── src/
    │   ├── components/         # Dashboard stats, campaign table
    │   ├── pages/              # Dashboard, CampaignPerformance
    │   ├── data/               # Mock campaign data
    │   ├── App.jsx
    │   └── main.jsx
    └── README.md
```

## Design System

Both apps use a shared Strava design system:
- **Primary Color**: Strava Orange (#FC4C02)
- **Typography**: System font stack (-apple-system, etc.)
- **Spacing**: Consistent spacing scale (xs to 2xl)
- **Components**: Buttons, Cards, Modals, Toasts
- **Responsive**: Mobile-first, fully responsive

## Key Metrics & Terminology

### Partner Portal Metrics
- **Impressions**: Total number of times the challenge was shown
- **Clicks**: Number of clicks on the challenge card
- **CTR (Click-Through Rate)**: (Clicks / Impressions) × 100
- **Signups**: Number of athletes who joined the challenge
- **Signup Conversion Rate**: (Signups / Clicks) × 100
- **Participants**: Athletes actively participating (logged activity)
- **Participation Rate**: (Signups / Impressions) × 100
- **Completions**: Athletes who completed the challenge goal
- **Completion Rate**: (Completions / Signups) × 100

### User Distribution (by activity level)
- **Challenge Enthusiast (10+ challenges)**: Most active segment
- **Regular Participant (5-9 challenges)**: Regular challenge participants
- **Challenge Curious (1-4 challenges)**: Occasional participants
- **New to Challenges**: First-time challenge participants

## Mock Data

### Athlete Events App
- 10 events (races + Brooks challenges)
- User profile with activity history
- Post-activity data with splits
- 6 notification examples
- User preferences

### Partner Portal
- 3 Brooks Running campaigns with full metrics
- Time-series performance data (15 days)
- User distribution data
- Top 10 cities performance
- Sample athlete profiles
- Audience insights

## Technology Stack

- **React 18** with Vite
- **React Router v6** for routing
- **Recharts** for data visualization
- **React Icons** for iconography
- **CSS Modules** for styling
- **Mock Data** (no backend required)

## Features Implemented

### ✅ Athlete Experience
- [x] Events discovery hub
- [x] Personalized recommendations
- [x] Filter & search functionality
- [x] Event detail modals
- [x] Brand challenge cards (Brooks Running)
- [x] Post-activity recommendations
- [x] Notification system
- [x] User preferences
- [x] "Notify me of brand challenges" feature

### ✅ Partner Experience
- [x] Dashboard overview
- [x] Campaign table with sorting
- [x] Performance analytics page
- [x] Key metrics display
- [x] Participation funnel
- [x] Time-series charts
- [x] User distribution charts
- [x] Geographic performance table
- [x] Audience insights
- [x] Brooks Running examples

## Notes

- All pricing values display as "XX" placeholder
- Challenges are free (XX = 0)
- Three Brooks challenges are featured throughout both apps
- User distribution based on challenge history (not activity distribution)
- Participation Rate = Signups / Impressions (not CTR)
- All data is mock/simulated for prototype purposes

## Next Steps

To connect to real data:
1. Replace mock data files with API calls
2. Implement state management (Redux/Context)
3. Add authentication
4. Connect to Strava OAuth
5. Implement real-time updates
6. Add image upload functionality
7. Integrate payment processing for paid events

## Support

See individual README files in each app directory for app-specific documentation:
- `athlete-events/README.md`
- `partner-portal/README.md`


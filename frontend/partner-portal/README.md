# Strava Events - Partner Portal

Partner portal for event organizers and brands to create and manage event campaigns.

## Features

- **Dashboard**: Overview of active campaigns with key metrics
- **Campaign Management**: View all campaigns with performance stats
- **Performance Analytics**: Detailed metrics including:
  - Impressions, Clicks, Signups, Participants
  - Participation funnel visualization
  - Time-series charts
  - User distribution by activity level
  - Geographic performance (top cities)
  - Audience insights

## Brooks Running Examples

The portal showcases Brooks Running brand challenges:
- December 10K x Brooks Challenge
- Brooks Adrenaline GTS 25 Challenge
- November 5K x Brooks Challenge

## Getting Started

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:5174`

### Build for Production

```bash
npm run build
```

## Pages

- `/` - Dashboard (campaign overview)
- `/dashboard` - Dashboard
- `/performance/:id` - Campaign Performance (detailed analytics)

## Mock Data

The app uses mock data located in `src/data/mockData.js` including:
- Brooks Running campaigns with full performance metrics
- Time-series performance data
- Audience segmentation data
- Top cities by performance
- User distribution by activity level

## Metrics Shown

- **Impressions**: Total ad views
- **Clicks**: Click-through with CTR%
- **Signups**: Challenge signups with conversion rate
- **Participants**: Active participants
- **Completions**: Users who completed the challenge
- **Participation Rate**: Signups/Impressions percentage
- **User Distribution**: By challenge history (Enthusiast, Regular, Curious, New)

## Design

- Follows Strava's design system
- Strava Orange (#FC4C02) as primary color
- Professional dashboard aesthetic
- Interactive charts using Recharts
- Fully responsive design

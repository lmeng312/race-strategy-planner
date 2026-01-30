# Strava Events - Athlete App

Athlete-facing event discovery application for finding and joining races and challenges.

## Features

- **Events Hub**: Discover personalized event recommendations
- **Filtering**: Filter by sport, distance, date, and location
- **Event Details**: View complete event information with registration options
- **Brand Challenges**: Brooks Running and other brand challenges
- **Notifications**: Post-activity recommendations, training milestones, early bird alerts
- **Preferences**: Customize your event recommendations and notification settings

## Getting Started

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Build for Production

```bash
npm run build
```

## Pages

- `/` - Events Hub (main discovery page)
- `/events` - Events Hub
- `/activities/:id` - Activity Detail with post-activity recommendations
- `/preferences` - User preferences and notification settings

## Mock Data

The app uses mock data located in `src/data/mockData.js` including:
- 10 events (races + Brooks challenges)
- User profile with preferences
- Activity data with splits
- Notification examples

## Design

- Follows Strava's design system
- Strava Orange (#FC4C02) as primary color
- Clean, modern UI with smooth transitions
- Fully responsive (mobile, tablet, desktop)

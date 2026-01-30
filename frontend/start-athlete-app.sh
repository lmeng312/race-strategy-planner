#!/bin/bash

# Start the Athlete Events App

echo "🏃 Starting Strava Events - Athlete App..."
echo "📍 App will be available at http://localhost:5173"
echo ""

cd "$(dirname "$0")/athlete-events"

if [ ! -d "node_modules" ]; then
  echo "📦 Installing dependencies..."
  npm install
fi

npm run dev


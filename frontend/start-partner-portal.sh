#!/bin/bash

# Start the Partner Portal App

echo "🎯 Starting Strava Events - Partner Portal..."
echo "📍 App will be available at http://localhost:5174"
echo ""

cd "$(dirname "$0")/partner-portal"

if [ ! -d "node_modules" ]; then
  echo "📦 Installing dependencies..."
  npm install
fi

npm run dev


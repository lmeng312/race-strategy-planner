#!/bin/bash
# Quick API test script for Race Strategy Planner

BASE_URL="http://localhost:8001"

echo "🧪 Race Strategy Planner - API Test Suite"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo -e "${BLUE}Test 1: Health Check${NC}"
echo "GET $BASE_URL/health"
curl -s "$BASE_URL/health" | jq .
echo ""
echo ""

# Test 5: Coach Mode - Preferences and Suggestions (requires COACH_MODE=1)
echo -e "${BLUE}Test 5: Coach Mode (if enabled)${NC}"
echo "POST $BASE_URL/api/preferences"
curl -s -X POST "$BASE_URL/api/preferences" \
  -H "Content-Type: application/json" \
  -d '{
    "equipment": ["dumbbells", "resistance bands"],
    "dietary_prefs": ["vegetarian"]
  }' | jq .
echo ""

echo "POST $BASE_URL/api/coach/workouts/suggest"
curl -s -X POST "$BASE_URL/api/coach/workouts/suggest" \
  -H "Content-Type: application/json" \
  -d '{
    "request": "45 min strength workout focusing on knee strengthening"
  }' | jq '.title, .total_duration_min, .blocks[0]'
echo ""

echo "POST $BASE_URL/api/coach/meals/suggest"
curl -s -X POST "$BASE_URL/api/coach/meals/suggest" \
  -H "Content-Type: application/json" \
  -d '{
    "workout_type": "strength",
    "duration_min": 45,
    "timing": "both"
  }' | jq '.pre[0], .post[0]'
echo ""
echo ""

# Test 2: AI Nutrition Estimation
echo -e "${BLUE}Test 2: AI Nutrition Estimation${NC}"
echo "POST $BASE_URL/api/nutrition/estimate"
curl -s -X POST "$BASE_URL/api/nutrition/estimate" \
  -H "Content-Type: application/json" \
  -d '{
    "meal_description": "Large bowl of oatmeal with banana and almonds for breakfast, grilled chicken caesar salad for lunch, salmon fillet with quinoa and roasted vegetables for dinner, protein shake as post-workout snack"
  }' | jq .
echo ""
echo ""

# Test 3: Race Strategy Analysis
echo -e "${BLUE}Test 3: Race Strategy Analysis (Last Week)${NC}"
echo "POST $BASE_URL/api/analyze-race-strategy"
curl -s -X POST "$BASE_URL/api/analyze-race-strategy" \
  -H "Content-Type: application/json" \
  -d @sample_data.json | jq '.readiness_score, .activity_summary[:200], .insights[0][:200]'
echo ""
echo ""

# Test 4: File Upload (CSV)
echo -e "${BLUE}Test 4: CSV File Upload${NC}"
echo "POST $BASE_URL/api/upload-data"
if [ -f "sample_workouts.csv" ]; then
  curl -s -X POST "$BASE_URL/api/upload-data" \
    -F "file=@sample_workouts.csv" | jq .
else
  echo -e "${YELLOW}⚠️  sample_workouts.csv not found${NC}"
fi
echo ""
echo ""

# Summary
echo -e "${GREEN}✓ All API tests completed!${NC}"
echo ""
echo "View full API docs: http://localhost:8001/docs"



# AI Health Tracker - Interactive Prototypes

This directory contains fully functional HTML/CSS/JavaScript prototypes demonstrating the AI Health Tracker application based on the PRD in `HEALTH_TRACKER_PRD.md`.

## Getting Started

Open `index.html` in your browser to see all available prototypes and start exploring.

**⭐ RECOMMENDED: Start with the Unified Dashboard**
- `unified-dashboard.html` - **Complete product view with all features integrated**

**Alternative: Explore Individual Features:**
1. Start with `setup-flow.html` - Onboarding experience
2. View `health-dashboard.html` - Daily health snapshot
3. Explore `performance-trends.html` - Performance charts
4. Check `correlations.html` - Key feature showing what drives performance
5. Review `weekly-insights.html` - Weekly summary report
6. Try `file-upload.html` - Data import interface
7. Log meals with `nutrition-logging.html` - AI-powered nutrition entry

## Prototypes Included

### ⭐ `unified-dashboard.html` - Complete Product Dashboard **[START HERE]**
**The main prototype showing how all features work together in a single, unified interface.**

This is the most important prototype - it demonstrates the complete product vision with:
- **2-column layout**: Main content (left) + Sidebar (right)
- **Header actions**: Log Nutrition, Upload Data, Sync, Settings (top-right)
- **Readiness widget**: Today's score (7/10) with gauge + 4 key metrics
- **Nutrition breakdown**: Today's calories (2,250), macros with progress bars, energy balance
- **Performance trends preview**: Mini chart + key stats (pace, volume, PRs)
- **Top 3 correlations preview**: Sleep, HRV, rest days with strength bars
- **Recent activity feed**: Last 3 workouts with quick stats
- **AI insights panel**: 3 actionable insights (success, info, warning)
- **Weekly summary**: 9 activities, 68km, day-by-day dots
- **Goals progress**: 3 weekly goals with progress bars
- **Responsive design**: Stacks to 1 column on mobile

**Key Design Features:**
- Interactive Chart.js visualizations
- Color-coded insights (green=success, yellow=warning, blue=info)
- Hover states on clickable elements
- Links to detailed views for each feature
- Real-time feel with live data display

**Use This To:**
- Demo the complete product to stakeholders
- Show how features integrate cohesively
- Explain user workflow in context
- Get feedback on information hierarchy
- Test navigation patterns

---

### 1. `index.html` - Demo Homepage
Central navigation hub with overview of all prototypes and architecture info.

### 2. `setup-flow.html` - Onboarding Flow
- Choose between API connection or file upload
- Connect fitness apps (Strava, Garmin, Apple Health mockups)
- Learning period timeline explanation
- What to expect overview

### 3. `health-dashboard.html` - Today View
- Readiness score with interactive gauge (7/10)
- Key metrics cards: Sleep (7.8h), HRV (62ms), RHR (48bpm), Training Load
- AI-generated insights section
- Alerts for overtraining/recovery needs
- Recent activity feed with workout details

### 4. `performance-trends.html` - Performance Analysis
- Interactive line chart showing pace improvement over 3 months
- Sport tabs (Running, Cycling, Strength)
- Key metrics: Average pace, weekly volume, frequency
- PR tracker with milestone cards
- Period comparison (this month vs. last month vs. best month)

### 5. `correlations.html` - Performance Insights ⭐
**Key Feature** - Demonstrates AI-powered correlation analysis:
- Top 5 factors ranked by correlation strength (r values)
- Sleep duration correlation with performance (r = 0.68)
- HRV correlation (r = 0.54)
- Days since rest correlation (r = -0.48)
- Interactive scatter plots (expandable)
- Actionable insights based on patterns
- Pattern discovery section

### 6. `weekly-insights.html` - Weekly Deep-Dive
- Weekly summary with total activities, distance, sleep avg, HRV avg
- Day-by-day breakdown with visual calendar
- Training load trend chart
- Sleep quality bar chart
- Weekly goal progress with circular progress indicators
- AI-generated insights specific to the week
- Recommendations and warnings for next week
- Nutrition balance summary

### 7. `file-upload.html` - Data Import
- 4-step upload wizard with progress indicator
- CSV template download with sample data
- Drag-and-drop upload zone
- File validation with detailed error messages
- Preview table showing first 10 rows
- Validation summary (valid rows, errors, warnings)
- Column specification reference
- Support for Strava/Garmin/Apple Health exports

### 8. `nutrition-logging.html` - Nutrition Tracking ⭐ NEW
**AI-Powered Nutrition Logging** (addresses manual entry gap):
- **AI Estimator (Recommended)**: Describe meals naturally, AI estimates calories/macros
  - "Oatmeal for breakfast, chicken wrap for lunch..." → 2,250 kcal estimate
  - Natural language processing using existing LLM
  - Provides breakdown: calories, protein, carbs, fat
  - Takes ~30 seconds including AI processing
- **Manual Entry**: Precise input for users who track externally
  - Total calories (required), macros (optional)
  - Form validation with reasonable ranges
- **Quick Suggestions**: Pre-filled examples (light day, normal, heavy)
- **History View**: Recent nutrition logs with edit capability
- **Method Toggle**: Switch between AI and manual anytime

## Technical Details

### Dependencies
- **Chart.js 4.4.0** - Interactive charts (line, bar, scatter, doughnut)
- **Google Fonts** - Inter (UI) and JetBrains Mono (numbers)
- **styles.css** - Shared design system from budget planner prototypes

### Features Demonstrated
✅ Readiness scoring algorithm visualization  
✅ Performance trend analysis with regression lines  
✅ Correlation discovery (statistical significance)  
✅ Multi-sport support (running, cycling, strength)  
✅ File upload with validation  
✅ Responsive design (mobile-friendly)  
✅ Interactive data visualizations  
✅ AI-generated insight summaries  
✅ Goal tracking with progress indicators  

### Sample Data
All prototypes use realistic sample data:
- 3 months of running data (38 runs)
- Pace improvement: 6:30 → 5:34 min/km (15% improvement)
- Sleep data: 7.6h average
- HRV data: 61ms average
- Training load trends with weekly comparisons

## Design System

### Colors
- **Primary**: Green (#10B981) - Success, achievements, positive trends
- **Secondary**: Purple (#8B5CF6) - Secondary actions
- **Info**: Blue (#3B82F6) - Insights, informational cards
- **Warning**: Amber (#F59E0B) - Alerts, cautions
- **Danger**: Red (#EF4444) - Errors, negative trends

### Typography
- **UI Font**: Inter (sans-serif)
- **Numeric Font**: JetBrains Mono (monospace) for metrics

### Components
- Cards with rounded corners (`--radius-md`, `--radius-lg`)
- Gradient backgrounds for key sections
- Shadow elevations for depth
- Badge system for statuses
- Progress bars and circular progress indicators

## Implementation Notes

### What's Working (Prototype Features)
- All navigation between pages
- Interactive charts (hover, tooltips)
- Chart expand/collapse in correlations
- File upload simulation with validation preview
- OAuth connection mockups
- Responsive layout (works on mobile)

### What's Simulated (For Demo)
- File upload uses `setTimeout()` to simulate processing
- OAuth connections use `alert()` to show flow
- Charts use static sample data (not dynamic)
- Readiness score is hardcoded (not calculated)
- Correlation values are sample data

### To Make Production-Ready
1. Connect to FastAPI backend (see `backend/main.py` architecture)
2. Implement real LangGraph multi-agent system
3. Add actual file parsing (pandas in Python backend)
4. Implement OAuth flows for Strava/Garmin/Apple Health
5. Calculate readiness scores from real HRV/sleep/load data
6. Run correlation analysis using scipy.stats
7. Add database (PostgreSQL) for user data storage
8. Implement authentication and session management

## Browser Support
- Chrome 90+
- Safari 14+
- Firefox 88+
- Edge 90+

## File Structure
```
prototypes/
├── index.html                  # Demo homepage (start here)
├── setup-flow.html             # Onboarding
├── health-dashboard.html       # Today view
├── performance-trends.html     # Performance analysis
├── correlations.html           # Correlation insights ⭐
├── weekly-insights.html        # Weekly summary
├── file-upload.html           # Data import
├── styles.css                  # Shared design system
└── README.md                   # This file
```

## Key Learnings

### From Trip Planner to Health Tracker
This prototype demonstrates how the AI Trip Planner architecture can be adapted:

| Trip Planner | Health Tracker |
|--------------|----------------|
| Research Agent → Activity Agent | Analyzes workouts instead of destinations |
| Budget Agent → Recovery Agent | Evaluates sleep/HRV instead of costs |
| Local Agent → Nutrition Agent | Tracks calories instead of local guides |
| Itinerary Agent → Insights Agent | Synthesizes health overview instead of travel plan |
| Web search tools → Fitness API clients | Strava/Garmin instead of Tavily |
| RAG for travel tips → RAG for training science | Sports nutrition research database |

### Multi-Agent Architecture Benefits
1. **Parallel Execution**: Activity, Recovery, and Nutrition agents run simultaneously
2. **Separation of Concerns**: Each agent has specific domain expertise
3. **Composable**: Easy to add new agents (e.g., Injury Prevention Agent)
4. **Testable**: Individual agents can be tested in isolation
5. **Graceful Degradation**: If one API fails, others continue

## Next Steps

To implement the full system:
1. ✅ Write PRD (done - see `HEALTH_TRACKER_PRD.md`)
2. ✅ Create prototypes (done - this directory)
3. [ ] Secure API credentials (Strava, Garmin developer accounts)
4. [ ] Build training science knowledge base (200+ articles for RAG)
5. [ ] Adapt trip planner agents for health domain
6. [ ] Implement OAuth flows
7. [ ] Build file upload endpoint with validation
8. [ ] Create performance trend analysis tools
9. [ ] Build correlation engine
10. [ ] Develop frontend with real backend integration

## Questions or Feedback?

This prototype is designed to demonstrate the user experience and architecture. For implementation details, see:
- `HEALTH_TRACKER_PRD.md` - Full product requirements
- `backend/main.py` - Multi-agent architecture (trip planner)
- `README.md` - Project overview and setup

---

**Built with ❤️ to demonstrate multi-agent AI patterns for fitness tracking**

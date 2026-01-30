# Race Strategy Planner

A **production-ready multi-agent AI system** for race strategy planning and training progress analysis. Helps athletes determine if they're on track for their race goals and generates personalized pacing strategies.

## What You'll Learn

- 🤖 **Multi-Agent Orchestration**: 4 specialized agents running in parallel using LangGraph
- 🏃 **Real-Time Data Integration**: Strava OAuth with automatic activity sync and webhooks
- 🧠 **AI-Powered Analysis**: Training progress analysis, race readiness assessment, and pacing strategy generation
- 📊 **Workout Classification**: Automatic identification of workout types (easy, tempo, interval, long run) using splits and segments
- 📈 **Production Observability**: Comprehensive tracing with Arize for debugging and evaluation
- 🛠️ **Composable Architecture**: Easily adapt for your own race strategy applications

**Perfect for:** Athletes preparing for races who want to know if they're on track and how to pace their race.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Training Data (Strava)                      │
│              (workouts, splits, recovery, nutrition)            │
└──────────────────────┬─────────────────────────────────────────┘
                       │
            ┌──────────▼──────────┐
            │   FastAPI Endpoint  │
            │   + Session Tracking │
            └──────────┬──────────┘
                       │
            ┌──────────▼──────────┐
            │   LangGraph Workflow│
            │   (Parallel Execution)│
            └──────────┬──────────┘
                       │
    ┌──────────────────┼──────────────────┐
    │                  │                  │
┌───▼─────┐       ┌────▼──────┐     ┌────▼─────┐
│Training │       │ Recovery  │     │Nutrition │
│Progress │       │  Agent    │     │ Agent    │
│ Agent   │       │           │     │          │
└───┬─────┘       └────┬──────┘     └────┬─────┘
    │                  │                  │
    │ Tools:           │ Tools:           │ Tools:
    │ • analyze_perf   │ • calc_readiness │ • estimate_nutrition
    │ • trend_analysis│ • hrv_analysis   │ • macro_analysis
    │                  │                  │
    └──────────────────┼──────────────────┘
                        │
                 ┌──────▼─────┐
                 │Race Strategy│
                 │   Agent     │
                 │(Synthesis)  │
                 └──────┬─────┘
                        │
            ┌───────────▼───────────┐
            │   Race Strategy       │
            │   + Pacing Plan       │
            │   + Readiness Score   │
            └───────────────────────┘

All agents, tools, and LLM calls → Arize Observability Platform
```

## Key Features

### 1. Training Progress Analysis
- Determines if you're on track for your race goals
- Compares current fitness to target race pace
- Analyzes training volume and consistency
- Predicts race performance based on recent workouts

### 2. Race Strategy Generation
- Creates mile-by-mile pacing plans
- Adjusts for course elevation and weather
- Incorporates Reddit insights from similar runners
- Provides race day recommendations

### 3. Smart Workout Classification
- Automatically identifies workout types using:
  - Strava splits and laps data
  - Pace variability analysis
  - Activity name keywords
  - Heart rate zones (if available)

### 4. Real-Time Notifications
- Alerts when new activities are synced
- Notifies on training milestones
- Warns about recovery needs
- Updates on race readiness progress

## Quickstart

1. **Requirements**
   - Python 3.10+ (Docker optional)

2. **Configure environment**
   - Copy `backend/.env.example` to `backend/.env`
   - Set one LLM key: `OPENAI_API_KEY=...` or `OPENROUTER_API_KEY=...`
   - Optional: `ARIZE_SPACE_ID` and `ARIZE_API_KEY` for tracing
   - Optional: `STRAVA_CLIENT_ID` and `STRAVA_CLIENT_SECRET` for Strava integration

3. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Initialize database**
   ```bash
   python init_db.py
   ```

5. **Run**
   ```bash
   # Start the race strategy planner server
   cd backend
   python race_strategy_main.py
   # Server runs on http://localhost:8001
   ```

6. **Open**
   - Dashboard: http://localhost:8001/dashboard.html
   - AI Insights: http://localhost:8001/ai-insights.html
   - Upload Data: http://localhost:8001/upload.html
   - Settings: http://localhost:8001/settings.html
   - API Docs: http://localhost:8001/docs

## Project Structure

- `backend/`: FastAPI app (`race_strategy_main.py`), LangGraph agents, tracing hooks
- `frontend/`: Static HTML pages served by backend
- `backend/data/`: Sample data and templates
- `backend/`: Database models, Strava integration, analysis scripts
- Root: `render.yaml`, `README.md`

## Development Commands

- Backend (dev): `python race_strategy_main.py`
- Test API: `curl http://localhost:8001/health`
- Analyze data: `python backend/analyze_my_data.py`
- Convert Strava: `python backend/convert_strava.py`

## API

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/analyze-race-strategy` | POST | Full multi-agent race strategy analysis |
| `/api/workouts/{id}/splits` | GET | Get splits/laps for a workout |
| `/api/nutrition/estimate` | POST | AI nutrition estimation |
| `/api/workouts` | GET | Get recent workouts |
| `/api/nutrition/logs` | GET | Get nutrition entries |
| `/auth/strava/login` | GET | Connect Strava account |
| `/auth/strava/sync` | POST | Sync Strava activities |

### Example: Race Strategy Analysis Request

```bash
curl -X POST http://localhost:8001/api/analyze-race-strategy \
  -H "Content-Type: application/json" \
  -d '{
    "workouts": [
      {
        "date": "2024-10-15",
        "activity_type": "running",
        "duration_min": 30,
        "distance_km": 5.0,
        "avg_pace_min_per_km": 5.5,
        "avg_hr_bpm": 150
      }
    ],
    "recovery": [
      {
        "date": "2024-10-15",
        "sleep_hours": 7.5,
        "hrv_ms": 62,
        "rhr_bpm": 48
      }
    ],
    "nutrition": [
      {
        "date": "2024-10-15",
        "calories": 2200,
        "protein_g": 120,
        "carbs_g": 280,
        "fat_g": 70,
        "method": "manual"
      }
    ]
  }'
```

## Multi-Agent System

Four specialized agents work in parallel:

- **Training Progress Agent**: Analyzes workout data and performance trends relative to race goals
- **Recovery Agent**: Assesses sleep, HRV, and calculates readiness scores  
- **Nutrition Agent**: Evaluates diet patterns and energy balance
- **Race Strategy Agent**: Synthesizes all analyses and generates pacing strategies

## Workout Classification

The system automatically classifies runs into:
- **Easy/Recovery**: Slow pace, low intensity
- **Tempo**: Moderate-fast pace, sustainable effort
- **Interval**: High pace variability, structured repeats
- **Long Run**: Extended distance, slower pace
- **Race**: Marked as race effort

Classification uses multiple signals:
1. Strava's `workout_type` field
2. Activity name keywords
3. Pace analysis relative to user baselines
4. Split/lap pace variability
5. Heart rate zones (if available)

## Database Models

### Race Model
```python
class Race(Base):
    name = Column(String(255))
    date = Column(Date)
    distance_mi = Column(Float)
    goal_time_seconds = Column(Integer)
    goal_pace_min_mi = Column(Float)
    location = Column(String(255))
    course_elevation_gain_ft = Column(Float)
```

### Workout Model
```python
class Workout(Base):
    date = Column(Date)
    type = Column(String(50))  # Run, Ride, Swim, etc.
    duration_min = Column(Float)
    distance_mi = Column(Float)
    pace_min_mi = Column(Float)
    workout_type = Column(String(50))  # easy, tempo, interval, long_run, race
    workout_type_confidence = Column(Float)  # 0.0-1.0
```

### WorkoutSplit Model
```python
class WorkoutSplit(Base):
    workout_id = Column(Integer, ForeignKey("workouts.id"))
    split_number = Column(Integer)
    distance_mi = Column(Float)
    duration_min = Column(Float)
    pace_min_mi = Column(Float)
    heart_rate_avg = Column(Integer)
```

## Environment Variables

### Required (choose one)
- `OPENAI_API_KEY` - OpenAI API key
- `OPENROUTER_API_KEY` + `OPENROUTER_MODEL` - OpenRouter config

### Optional Features
- `ARIZE_SPACE_ID` + `ARIZE_API_KEY` - Observability tracing
- `STRAVA_CLIENT_ID` + `STRAVA_CLIENT_SECRET` - Strava integration
- `TEST_MODE=1` - Use fake LLM for unit tests

## Deploy on Render

- This repo includes `render.yaml`. Connect your GitHub repo in Render and deploy as a Web Service.
- Render will run: `pip install -r backend/requirements.txt` and `python backend/race_strategy_main.py`.
- Set `OPENAI_API_KEY` (or `OPENROUTER_API_KEY`) and optional Arize vars in the Render dashboard.

## Next Steps

1. **🎯 Start Simple**: Get it running, make some requests, view traces
2. **🔍 Explore Code**: Read through `backend/race_strategy_main.py` to understand patterns
3. **🛠️ Modify Prompts**: Change agent behaviors to see what happens
4. **🚀 Connect Data**: Try Strava integration or upload your own data
5. **💡 Build Your Own**: Use Cursor AI to help adapt it for your race strategy needs

## Troubleshooting

- **401/empty results**: Verify `OPENAI_API_KEY` or `OPENROUTER_API_KEY` in `backend/.env`
- **No traces**: Ensure Arize credentials are set and reachable
- **Port conflicts**: Stop existing services on 8001 or change ports
- **Strava not working**: Check client credentials and redirect URI
- **Slow responses**: Web search APIs may timeout; LLM fallback will handle it

## Learning Resources

- LangGraph: https://langchain-ai.github.io/langgraph/
- OpenInference: https://github.com/Arize-ai/openinference
- Strava API: https://developers.strava.com/
- FastAPI: https://fastapi.tiangolo.com/

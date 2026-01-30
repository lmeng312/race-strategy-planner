# AI Health Tracker - Implementation

A production-ready **multi-agent AI system** for comprehensive health and fitness analysis. Built with LangGraph for parallel agent execution, this system analyzes activity, recovery, nutrition data and provides actionable insights.

## 🏗️ Architecture Overview

### Multi-Agent System

This health tracker uses **4 specialized AI agents** that work in parallel:

1. **Activity Agent** - Analyzes workout data and performance trends
2. **Recovery Agent** - Assesses sleep, HRV, and calculates readiness scores
3. **Nutrition Agent** - Evaluates diet patterns and energy balance
4. **Insights Agent** - Synthesizes all analyses and detects correlations

### Execution Flow

```
┌─────────────────────────────────────────────────────────┐
│                     START                               │
└──────────────┬───────────────┬──────────────┬──────────┘
               │               │              │
               ▼               ▼              ▼
        ┌──────────┐    ┌──────────┐   ┌──────────┐
        │ Activity │    │ Recovery │   │ Nutrition│
        │  Agent   │    │  Agent   │   │  Agent   │
        └────┬─────┘    └────┬─────┘   └────┬─────┘
             │               │               │
             └───────────────┼───────────────┘
                             ▼
                      ┌──────────────┐
                      │   Insights   │
                      │    Agent     │
                      └──────────────┘
                             │
                             ▼
                          END
```

**Key Features:**
- Parallel execution (3 agents run simultaneously)
- Fresh state per request (no persistence issues)
- Observability with Arize/OpenInference
- Graceful degradation patterns

## 📦 Installation

### Prerequisites
- Python 3.9+
- pip or conda
- OpenAI API key or OpenRouter API key

### Setup

```bash
# Clone/navigate to project
cd fitness-tracker

# Install dependencies
cd backend
pip install -r requirements.txt

# Create .env file
cp .env.example .env  # Or use template below
```

**Required .env configuration:**
```bash
# Choose one LLM provider
OPENAI_API_KEY=sk-...

# OR use OpenRouter
# OPENROUTER_API_KEY=...
# OPENROUTER_MODEL=openai/gpt-4o-mini
```

**Optional .env configuration:**
```bash
# Observability (optional)
ARIZE_SPACE_ID=your_space_id
ARIZE_API_KEY=your_api_key

# Features (optional)
ENABLE_RAG=1
TEST_MODE=0
```

## 🚀 Running the Server

### Quick Start

```bash
# Using the startup script
cd backend
./start_health_tracker.sh
```

### Manual Start

```bash
cd backend
python race_strategy_main.py
```

Server will start on `http://localhost:8001`

**API Documentation:** `http://localhost:8001/docs` (Interactive Swagger UI)

## 🧪 Testing

### Run Backend Tests

```bash
cd backend
python test_health_tracker.py
```

This will test:
- ✅ AI Nutrition Estimator
- ✅ Readiness Score Calculator
- ✅ Performance Trend Analysis
- ✅ Multi-Agent Workflow (Full System)

### Manual API Testing

#### 1. Health Check
```bash
curl http://localhost:8001/health
```

#### 2. Estimate Nutrition (AI-powered)
```bash
curl -X POST http://localhost:8001/api/nutrition/estimate \
  -H "Content-Type: application/json" \
  -d '{
    "meal_description": "oatmeal with banana for breakfast, chicken salad for lunch, salmon with rice for dinner"
  }'
```

**Response:**
```json
{
  "calories": 2150,
  "protein_g": 135,
  "carbs_g": 270,
  "fat_g": 55,
  "confidence_score": 0.85,
  "method": "ai_estimate"
}
```

#### 3. Full Health Analysis
```bash
curl -X POST http://localhost:8001/api/analyze-health \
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

**Response:**
```json
{
  "readiness_score": 8,
  "activity_summary": "Your training is consistent...",
  "recovery_summary": "Sleep quality is good...",
  "nutrition_summary": "Energy balance is appropriate...",
  "insights": ["You're improving steadily..."],
  "correlations": [],
  "recommendations": [],
  "tool_calls": [...]
}
```

## 🛠️ API Endpoints

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/analyze-health` | POST | Full multi-agent analysis |
| `/api/nutrition/estimate` | POST | AI nutrition estimation |
| `/api/nutrition/log` | POST | Log nutrition entry |
| `/api/upload-data` | POST | Upload CSV/Excel data |

### Request Models

#### HealthRequest
```python
{
  "user_id": "optional_user_id",
  "date_range_start": "2024-10-01",
  "date_range_end": "2024-10-20",
  "workouts": [WorkoutData],
  "recovery": [RecoveryData],
  "nutrition": [NutritionEntry],
  "goals": {"weekly_runs": 3}
}
```

#### WorkoutData
```python
{
  "date": "2024-10-15",
  "activity_type": "running | cycling | swimming | strength | rest",
  "duration_min": 30,
  "distance_km": 5.0,
  "avg_pace_min_per_km": 5.5,
  "avg_hr_bpm": 150,
  "calories_burned": 350
}
```

#### RecoveryData
```python
{
  "date": "2024-10-15",
  "sleep_hours": 7.5,
  "sleep_quality_score": 8,
  "hrv_ms": 62,
  "rhr_bpm": 48,
  "weight_kg": 70.0,
  "perceived_energy": 8
}
```

#### NutritionEntry
```python
{
  "date": "2024-10-15",
  "calories": 2200,
  "protein_g": 120,
  "carbs_g": 280,
  "fat_g": 70,
  "method": "ai_estimate | manual",
  "source_description": "optional meal description"
}
```

## 🔧 Tools & Agents

### Activity Agent Tools
- `analyze_performance_trends()` - Statistical trend analysis over time
  - Detects improvement/decline
  - Calculates best/worst performances
  - Provides percentage changes

### Recovery Agent Tools
- `calculate_readiness_score()` - Computes 1-10 readiness score
  - Factors: sleep, HRV, RHR, training load, recovery time
  - Returns recommendation (rest, light, moderate, high intensity)

### Nutrition Agent Tools
- `estimate_nutrition_from_description()` - AI-powered nutrition estimation
  - Natural language input
  - Returns calories and macros
  - Confidence scoring

### Insights Agent Tools
- `detect_correlations()` - Statistical correlation analysis
  - Sleep ↔ Performance
  - HRV ↔ Performance
  - Nutrition ↔ Performance
  - Pearson correlation coefficients

## 🎯 Key Features

### 1. AI Nutrition Estimator
Users describe meals naturally:
```
"Oatmeal with banana for breakfast, chicken wrap for lunch"
```

AI estimates:
- Calories
- Protein
- Carbohydrates
- Fat
- Confidence score

### 2. Readiness Score (1-10)
Combines multiple factors:
- Sleep duration and quality
- Heart Rate Variability (HRV)
- Resting Heart Rate (RHR)
- Recent training load
- Days since rest

### 3. Performance Trend Analysis
Tracks improvement over time:
- Running pace improvements
- Cycling power trends
- Personal records
- Seasonal patterns

### 4. Correlation Detection
Identifies what drives performance:
- "Sleep duration strongly correlates with pace (r=-0.67)"
- "High HRV days = faster runs"
- "Carb intake impact on endurance"

## 📁 Data Upload

### CSV/Excel File Upload

**Endpoint:** `POST /api/upload-data`

**Supported Formats:**
- CSV (`.csv`)
- Excel (`.xlsx`, `.xls`)

**Required Columns:**
- `date` (YYYY-MM-DD format)

**Optional Columns:**
- Activity: `activity_type`, `duration_min`, `distance_km`, `avg_pace_min_per_km`, `avg_hr_bpm`
- Recovery: `sleep_hours`, `hrv_ms`, `rhr_bpm`
- Nutrition: `calories`, `protein_g`, `carbs_g`, `fat_g`

**Example CSV:**
```csv
date,activity_type,duration_min,distance_km,sleep_hours,calories
2024-10-15,running,30,5.0,7.5,2200
2024-10-16,cycling,45,15.0,8.0,2400
2024-10-17,rest,0,0,7.0,2000
```

**Upload:**
```bash
curl -X POST http://localhost:8001/api/upload-data \
  -F "file=@workouts.csv"
```

## 🔬 Technical Details

### State Management
```python
class HealthState(TypedDict):
    messages: List[BaseMessage]
    health_request: Dict[str, Any]
    activity_analysis: Optional[str]
    recovery_analysis: Optional[str]
    nutrition_analysis: Optional[str]
    final_insights: Optional[str]
    readiness_score: Optional[int]
    correlations: Optional[List[Dict]]
    tool_calls: List[Dict[str, Any]]
```

### Graph Structure
```python
g = StateGraph(HealthState)

# Add agents
g.add_node("activity_node", activity_agent)
g.add_node("recovery_node", recovery_agent)
g.add_node("nutrition_node", nutrition_agent)
g.add_node("insights_node", insights_agent)

# Parallel execution
g.add_edge(START, "activity_node")
g.add_edge(START, "recovery_node")
g.add_edge(START, "nutrition_node")

# Convergence
g.add_edge("activity_node", "insights_node")
g.add_edge("recovery_node", "insights_node")
g.add_edge("nutrition_node", "insights_node")

return g.compile()  # NO checkpointer!
```

### Observability
All agent calls are instrumented with:
- OpenTelemetry tracing
- Arize Phoenix integration
- Prompt template tracking
- Tool call metadata
- Session/user tracking

## 📊 Frontend Prototypes

Interactive HTML prototypes demonstrate the UI:

1. **Unified Dashboard** (`prototypes/unified-dashboard.html`)
   - Today's readiness score
   - Performance trends chart
   - Correlation insights
   - Recent activity feed
   - Nutrition breakdown with macros
   - Weekly summary

2. **Nutrition Logger** (`prototypes/nutrition-logging.html`)
   - AI-powered meal description
   - Automatic calorie/macro estimation
   - Manual entry fallback
   - History view

3. **Performance Trends** (`prototypes/performance-trends.html`)
   - Interactive charts
   - Personal records tracker
   - Period comparisons

4. **File Upload** (`prototypes/file-upload.html`)
   - CSV/Excel drag-and-drop
   - Validation preview
   - Template download

**View prototypes:**
```bash
# Navigate to prototypes
cd prototypes
open index.html  # macOS
# or
python -m http.server 8000  # Then open localhost:8000
```

## 🔄 Data Flow Example

1. **User submits data** (via API or file upload)
2. **Graph invocation** starts with fresh state
3. **Parallel agents execute:**
   - Activity Agent analyzes workouts → calls `analyze_performance_trends()`
   - Recovery Agent calculates readiness → calls `calculate_readiness_score()`
   - Nutrition Agent evaluates diet (no tools in MVP)
4. **Insights Agent synthesizes:**
   - Receives all 3 analyses
   - Calls `detect_correlations()` if enough data
   - Generates unified insights
5. **Response returned** with:
   - Readiness score
   - Summaries from each agent
   - Actionable recommendations
   - Correlation findings

## 🎓 Learning Resources

### Multi-Agent Patterns
- **Parallel Execution**: Activity, Recovery, Nutrition run simultaneously
- **Sequential Synthesis**: Insights agent waits for all 3
- **Tool Binding**: Each agent has domain-specific tools
- **State Accumulation**: Messages and tool calls accumulate in state

### Best Practices Demonstrated
- ✅ Fresh state per request (no checkpointer)
- ✅ Observability from day 1
- ✅ Type safety with Pydantic
- ✅ Graceful degradation (LLM fallbacks)
- ✅ Clear agent responsibilities
- ✅ Comprehensive testing

## 🚧 Future Enhancements

### Phase 2 Features
- [ ] Database persistence (PostgreSQL/MongoDB)
- [ ] User authentication (OAuth 2.0)
- [ ] Real-time API integrations (Strava, Garmin, Apple Health)
- [ ] Weekly/monthly report generation
- [ ] Goal tracking and progress monitoring
- [ ] Advanced ML correlations (XGBoost, SHAP)
- [ ] Real-time notifications
- [ ] Social features (compare with friends)

### Phase 3 Features
- [ ] Mobile app (React Native)
- [ ] Wearable device integrations
- [ ] Personalized training plans
- [ ] Injury risk prediction
- [ ] Nutritionist consultation booking
- [ ] Community challenges

## 📝 Development Notes

### Adding a New Agent
1. Create agent function following pattern
2. Add to `HealthState` TypedDict
3. Register with `g.add_node()`
4. Wire edges (parallel or sequential)
5. Add observability context

### Adding a New Tool
1. Use `@tool` decorator
2. Add detailed docstring (LLM reads this!)
3. Implement logic (consider fallbacks)
4. Add to agent's tools list
5. Test with and without API dependencies

### Common Issues

**Issue:** Agents not executing consistently
**Fix:** Remove any MemorySaver/checkpointer usage

**Issue:** Duplicate traces in Arize
**Fix:** Initialize tracing only once at module level

**Issue:** Tool not being called
**Fix:** Check docstring clarity and parameter descriptions

## 📄 License

This is a learning project demonstrating production patterns for multi-agent AI systems.

## 🤝 Contributing

This project serves as a reference implementation. Key areas to explore:
- Agent design patterns
- LangGraph workflow optimization
- Tool implementation strategies
- Observability best practices
- Production deployment considerations

---

**Questions?** Review the code comments for detailed explanations of WHY each pattern is used, not just HOW.



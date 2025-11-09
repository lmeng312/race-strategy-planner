# Arize AX Observability Setup Guide

This guide shows you how to enable **Arize AX** (not Phoenix) observability for your AI Health Tracker's multi-agent system.

---

## 🎯 What You'll Get

With Arize AX observability enabled, you can visualize and monitor:

✅ **Multi-Agent Workflow** - See all 4 agents (Activity, Recovery, Nutrition, Insights) executing in parallel  
✅ **LLM Calls** - Track every LLM invocation with prompts, responses, and tokens  
✅ **Tool Usage** - Monitor which tools each agent calls and their results  
✅ **Performance Metrics** - Latency, token usage, and cost tracking  
✅ **Correlation Analysis** - See how agents synthesize insights  
✅ **Session Tracking** - Group traces by user sessions

---

## 📋 Prerequisites

1. **Arize Account** - Sign up at [arize.com](https://arize.com)
2. **Python Environment** - Your existing `.venv` (already set up)
3. **Backend Running** - The health tracker backend server

---

## 🔧 Step 1: Get Your Arize Credentials

### From Arize Platform:

1. Log in to [app.arize.com](https://app.arize.com)
2. Navigate to **Settings** → **API Keys**
3. Copy your:
   - **Space ID** (looks like: `SPACE123456`)
   - **API Key** (looks like: `arize-api-key-...`)

---

## 🔐 Step 2: Configure Environment Variables

Add your Arize credentials to your backend `.env` file:

```bash
cd /Users/lmeng/fitness-tracker/backend

# Create or edit .env file
cat >> .env << 'EOF'

# ============================================================================
# ARIZE AX OBSERVABILITY
# ============================================================================
ARIZE_SPACE_ID=your-space-id-here
ARIZE_API_KEY=your-api-key-here

# Optional: Custom project name in Arize
# Default: "ai-health-tracker"
# ARIZE_PROJECT_NAME=my-fitness-tracker
EOF
```

**Replace `your-space-id-here` and `your-api-key-here` with your actual credentials!**

---

## ✅ Step 3: Verify Installation

The required packages are already installed in your `requirements.txt`:

```txt
arize-otel>=0.8.1
opentelemetry-sdk>=1.21.0
opentelemetry-exporter-otlp>=1.21.0
openinference-instrumentation-langchain>=0.1.19
openinference-instrumentation-litellm>=0.1.0
openinference-instrumentation>=0.1.12
```

If you need to reinstall:

```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/pip install -r requirements.txt
```

---

## 🚀 Step 4: Restart the Backend

After adding your credentials, restart the server:

```bash
# Stop the current server (Ctrl+C or pkill)
pkill -f health_main.py

# Start with new credentials
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python health_main.py
```

You should see tracing initialization in the logs:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
# Tracing is now active!
INFO:     Application startup complete.
```

---

## 🧪 Step 5: Generate Test Traces

Run an analysis to send traces to Arize:

```bash
# Using your Strava data
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python analyze_my_data.py
```

Or via the API:

```bash
curl -X POST http://localhost:8001/api/analyze-health \
  -H "Content-Type: application/json" \
  -d @my_strava_data.json
```

Or simply refresh your dashboard:
```bash
open http://localhost:8001/dashboard.html
```

---

## 📊 Step 6: View Traces in Arize

1. Go to [app.arize.com](https://app.arize.com)
2. Select your **Space**
3. Find the **"ai-health-tracker"** project
4. Click on **Traces** in the left sidebar

You'll see:
- **Workflow traces** - The full health analysis pipeline
- **Agent spans** - Activity, Recovery, Nutrition, Insights agents
- **LLM calls** - Every model invocation with prompts
- **Tool calls** - analyze_trends, calculate_readiness, detect_correlations
- **Performance metrics** - Latency, tokens, costs

---

## 🎨 Understanding Your Traces

### Trace Structure

```
📊 Health Analysis Workflow (root span)
├── 🏃 Activity Agent
│   ├── 💬 LLM Call (analyze performance trends)
│   └── 🔧 Tool: analyze_trends
│
├── 😴 Recovery Agent (parallel)
│   ├── 💬 LLM Call (assess readiness)
│   └── 🔧 Tool: calculate_readiness_score
│
├── 🍎 Nutrition Agent (parallel)
│   └── 💬 LLM Call (analyze nutrition)
│
└── 💡 Insights Agent (synthesis)
    ├── 💬 LLM Call (synthesize insights)
    └── 🔧 Tool: detect_correlations
```

### Key Attributes Tracked

**Workflow Level:**
- `workflow.name`: "health_analysis"
- `workflow.type`: "langgraph_parallel"
- `workflow.agents`: "activity,recovery,nutrition,insights"
- `data.workout_count`, `data.recovery_count`, `data.nutrition_count`

**Agent Level:**
- `agent.name`: "activity_agent", "recovery_agent", etc.
- `agent.type`: "activity", "recovery", "nutrition", "insights"
- `agent.role`: "performance_analyzer", "readiness_calculator", etc.
- `session_id`: User ID (for grouping traces)

**LLM Level (Auto-tracked):**
- Prompts and responses
- Token counts (input/output)
- Model name and version
- Latency

**Tool Level (Auto-tracked):**
- Tool name
- Input parameters
- Output results
- Execution time

---

## 🔍 Advanced: Custom Span Attributes

The application is already instrumented with rich attributes. Here's what's tracked:

### Activity Agent
- Workout count
- Activity types (running, cycling, etc.)
- Date ranges
- Performance trends

### Recovery Agent
- Recovery data points
- Sleep averages
- HRV averages
- Readiness scores

### Nutrition Agent
- Nutrition log count
- Average calories
- Macro breakdown (protein, carbs, fat)

### Insights Agent
- Whether each agent provided data
- Number of parallel agents
- Correlation findings

---

## 🛠️ Troubleshooting

### ❌ No Traces Appearing in Arize

**Check 1: Verify credentials are set**
```bash
cd /Users/lmeng/fitness-tracker/backend
cat .env | grep ARIZE
```

Should show your Space ID and API Key (not empty).

**Check 2: Verify tracing is enabled**
```bash
curl http://localhost:8001/health
```

**Check 3: Test API directly**
```bash
.venv/bin/python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print(f'Space ID: {os.getenv(\"ARIZE_SPACE_ID\")}')
print(f'API Key: {os.getenv(\"ARIZE_API_KEY\")[:20]}...')
"
```

**Check 4: Look for errors in server logs**
```bash
# Restart server and watch for tracing errors
.venv/bin/python health_main.py
```

### ❌ Import Errors

If you see: `ModuleNotFoundError: No module named 'arize'`

```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/pip install arize-otel openinference-instrumentation-langchain
```

### ❌ Traces Delayed

Traces may take 30-60 seconds to appear in Arize UI. Refresh the page after running analyses.

---

## 🎯 Best Practices

### 1. **Use Session IDs**
Group related traces by passing `user_id` in your requests:

```json
{
  "user_id": "user_123",
  "workouts": [...],
  "recovery": [...],
  "nutrition": [...]
}
```

### 2. **Tag Your Experiments**
Modify tags in the code to track different experiments:

```python
with using_attributes(
    tags=["health_analysis", "experiment_v2", "high_volume_training"]
):
    ...
```

### 3. **Monitor Production Metrics**

Track in Arize:
- **Latency**: Is analysis taking too long?
- **Token Usage**: Are costs increasing?
- **Error Rates**: Are agents failing?
- **Quality**: Are insights relevant?

### 4. **Compare Versions**

Use `version` in prompt templates to A/B test:

```python
with using_prompt_template(
    template=prompt_t,
    variables=vars_,
    version="v2.0"  # Update this when changing prompts
):
    ...
```

---

## 📈 Key Metrics to Monitor

| Metric | What to Track | Goal |
|--------|---------------|------|
| **Latency** | Time from request to response | < 10 seconds |
| **Token Usage** | Input + output tokens per request | Monitor costs |
| **Readiness Score** | Distribution of scores | Realistic range |
| **Agent Success Rate** | % of agents completing successfully | 100% |
| **Tool Call Rate** | How often tools are used | Agents using tools actively |
| **Correlation Quality** | Relevance of correlations found | Actionable insights |

---

## 🔗 Resources

- **Arize Documentation**: [docs.arize.com](https://docs.arize.com)
- **OpenInference Spec**: [github.com/Arize-ai/openinference](https://github.com/Arize-ai/openinference)
- **LangChain Instrumentation**: [docs.arize.com/langchain](https://docs.arize.com/arize/large-language-models/langchain)
- **Multi-Agent Patterns**: See `HEALTH_TRACKER_PRD.md` in this repo

---

## 🎉 You're All Set!

Your health tracker now sends rich observability data to Arize AX. Every multi-agent workflow, LLM call, and tool invocation is tracked and visualized!

**Next Steps:**
1. Run some analyses (use your Strava data!)
2. View traces in Arize
3. Set up alerts for errors or slow requests
4. Create dashboards for key metrics

Happy tracking! 🏃‍♂️💪📊



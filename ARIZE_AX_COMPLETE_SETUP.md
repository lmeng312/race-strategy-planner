# Arize AX Complete Setup Guide

**Complete guide for adding Arize AX observability to your AI Health Tracker using the [Arize AX MCP Server Tracing Assistant](https://arize.com/docs/ax/tracing-assistant).**

---

## 🎯 What You'll Get

With Arize AX observability, you can:

✅ **Visualize Multi-Agent Workflows** - See all 4 agents (Activity, Recovery, Nutrition, Insights) executing in parallel  
✅ **Track LLM Performance** - Monitor token usage, latency, and costs for every LLM call  
✅ **Monitor Tool Usage** - See which tools each agent calls and their results  
✅ **Session Tracking** - Group traces by user sessions and analyze patterns  
✅ **Performance Analytics** - Identify bottlenecks and optimize agent execution  
✅ **Error Monitoring** - Track failures and exceptions across the system  

---

## 📋 Prerequisites

1. **Arize Account** - Sign up at [arize.com](https://arize.com)
2. **Python Environment** - Your existing `.venv` (already set up)
3. **Backend Running** - The health tracker backend server

---

## 🔧 Step 1: Get Your Arize Credentials

### From Arize Platform:

1. **Sign up/Login**: Go to [app.arize.com](https://app.arize.com)
2. **Create Space**: If new, create a new space for your project
3. **Get Credentials**: Navigate to **Settings** → **API Keys**
4. **Copy Values**:
   - **Space ID** (looks like: `SPACE123456`)
   - **API Key** (looks like: `arize-api-key-...`)

---

## 🔐 Step 2: Configure Environment Variables

Create or update your backend `.env` file:

```bash
cd /Users/lmeng/fitness-tracker/backend

# Create .env file with your credentials
cat > .env << 'EOF'
# ============================================================================
# LLM CONFIGURATION (Required)
# ============================================================================
OPENAI_API_KEY=your-openai-api-key-here

# ============================================================================
# ARIZE AX OBSERVABILITY (Add these)
# ============================================================================
ARIZE_SPACE_ID=your-space-id-here
ARIZE_API_KEY=your-api-key-here

# Optional: Custom project name (default: "ai-health-tracker")
# ARIZE_PROJECT_NAME=my-fitness-tracker

# ============================================================================
# PERFORMANCE SETTINGS
# ============================================================================
LLM_MODEL=openai/gpt-4o-mini
CACHE_ENABLED=1
MAX_WORKOUTS_PER_ANALYSIS=100
EOF
```

**Replace the placeholder values with your actual credentials!**

---

## ✅ Step 3: Verify Installation

The required packages are already in your `requirements.txt`:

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

## 🚀 Step 4: Start the Backend with Arize AX

```bash
# Stop any running server
pkill -f health_main.py

# Start with Arize AX tracing
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python health_main.py
```

**You should see:**
```
✅ Arize AX observability enabled
🔗 Connecting to Arize AX (Space: SPACE123...)
✅ Arize AX instrumentation complete
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8001
```

---

## 🧪 Step 5: Generate Test Traces

### Option 1: Use Your Strava Data
```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python analyze_my_data.py
```

### Option 2: Use the Dashboard
```bash
open http://localhost:8001/dashboard.html
```
Click "🔄 Refresh" to trigger an analysis.

### Option 3: Direct API Call
```bash
curl -X POST http://localhost:8001/api/analyze-health \
  -H "Content-Type: application/json" \
  -d @my_strava_data.json
```

---

## 📊 Step 6: View Traces in Arize

1. **Go to Arize**: [app.arize.com](https://app.arize.com)
2. **Select Your Space**: Choose the space with your credentials
3. **Navigate to Traces**: Click **"Traces"** in the left sidebar
4. **Find Your Project**: Look for **"ai-health-tracker"** project
5. **Explore Traces**: Click on individual traces to see details

---

## 🎨 Understanding Your Traces

### Trace Structure in Arize

```
📊 Health Analysis Workflow (Root Span)
├── 🏃 Activity Agent
│   ├── 💬 LLM Call (analyze performance trends)
│   └── 🔧 Tool: analyze_trends
│
├── 😴 Recovery Agent (parallel execution)
│   ├── 💬 LLM Call (assess readiness)
│   └── 🔧 Tool: calculate_readiness_score
│
├── 🍎 Nutrition Agent (parallel execution)
│   └── 💬 LLM Call (analyze nutrition)
│
└── 💡 Insights Agent (synthesis)
    ├── 💬 LLM Call (synthesize insights)
    └── 🔧 Tool: detect_correlations
```

### Key Attributes Tracked

| Attribute | Description | Example |
|-----------|-------------|---------|
| `agent.name` | Agent identifier | "activity_agent" |
| `agent.type` | Agent category | "activity", "recovery" |
| `agent.role` | Agent function | "performance_analyzer" |
| `data.workout_count` | Number of workouts analyzed | 100 |
| `data.sleep_avg` | Average sleep hours | 7.5 |
| `session_id` | User session ID | "user_123" |
| `workflow.parallel_agents` | Number of parallel agents | 3 |

### OpenInference Semantic Attributes

The system uses proper OpenInference semantic conventions:

- **`openinference.span.kind`**: "AGENT", "LLM", "TOOL"
- **`input.value`**: Input data for each span
- **`output.value`**: Output data from each span
- **`llm.model_name`**: LLM model used
- **`llm.token_count_*`**: Token usage metrics

---

## 🔍 Advanced Features

### 1. Session Tracking
Group related traces by passing `user_id` in requests:

```json
{
  "user_id": "user_123",
  "workouts": [...],
  "recovery": [...],
  "nutrition": [...]
}
```

### 2. Custom Tags
The system automatically tags traces with:
- `["activity", "performance_analysis"]` - Activity agent
- `["recovery", "readiness"]` - Recovery agent  
- `["nutrition", "energy_balance"]` - Nutrition agent
- `["insights", "synthesis", "final"]` - Insights agent

### 3. Error Tracking
All agents include proper error handling:
- Exceptions are recorded in spans
- Error status is set on failed operations
- Stack traces are preserved for debugging

### 4. Performance Monitoring
Track key metrics:
- **Latency**: Time for each agent to complete
- **Token Usage**: Input/output tokens per LLM call
- **Tool Usage**: Which tools are called and how often
- **Success Rate**: Percentage of successful agent executions

---

## 🛠️ Troubleshooting

### ❌ No Traces Appearing

**Check 1: Verify credentials**
```bash
cd /Users/lmeng/fitness-tracker/backend
cat .env | grep ARIZE
```

**Check 2: Test API connection**
```bash
curl -s http://localhost:8001/health
```

**Check 3: Check server logs**
Look for:
- `✅ Arize AX observability enabled`
- `🔗 Connecting to Arize AX`
- `✅ Arize AX instrumentation complete`

### ❌ Import Errors

If you see: `ModuleNotFoundError: No module named 'arize'`

```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/pip install arize-otel openinference-instrumentation-langchain
```

### ❌ Traces Delayed

- Traces may take 30-60 seconds to appear in Arize UI
- Refresh the Arize page after running analyses
- Check that your Space ID and API Key are correct

### ❌ "Overriding TracerProvider" Error

This means tracing is being initialized multiple times. The code is designed to prevent this, but if you see it:

```bash
# Restart the server cleanly
pkill -f health_main.py
sleep 2
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python health_main.py
```

---

## 📈 Key Metrics to Monitor

| Metric | What to Track | Goal |
|--------|---------------|------|
| **Latency** | Time from request to response | < 10 seconds |
| **Token Usage** | Input + output tokens per request | Monitor costs |
| **Agent Success Rate** | % of agents completing successfully | 100% |
| **Tool Call Rate** | How often tools are used | Active tool usage |
| **Error Rate** | % of failed operations | < 1% |
| **Readiness Score** | Distribution of readiness scores | Realistic range |

---

## 🎯 Best Practices

### 1. **Use Session IDs**
Always pass `user_id` in your requests to group related traces.

### 2. **Monitor Performance**
Set up alerts in Arize for:
- High latency (> 10 seconds)
- High error rates (> 5%)
- Unusual token usage patterns

### 3. **Version Your Prompts**
The system uses `version="v1.0"` in prompt templates. Update this when changing prompts.

### 4. **Track Experiments**
Use different project names for different experiments:
```bash
ARIZE_PROJECT_NAME=health-tracker-experiment-v2
```

### 5. **Monitor Costs**
Track token usage to understand LLM costs:
- Input tokens (prompts)
- Output tokens (responses)
- Total cost per analysis

---

## 🔗 Resources

- **Arize Platform**: [app.arize.com](https://app.arize.com)
- **Arize Documentation**: [docs.arize.com](https://docs.arize.com)
- **MCP Server**: [Arize AX MCP Server Tracing Assistant](https://arize.com/docs/ax/tracing-assistant)
- **OpenInference Spec**: [github.com/Arize-ai/openinference](https://github.com/Arize-ai/openinference)
- **Your Project**: ai-health-tracker

---

## 🎉 You're All Set!

Your AI Health Tracker now sends comprehensive observability data to Arize AX. Every multi-agent workflow, LLM call, and tool invocation is tracked and visualized!

**Next Steps:**
1. **Run analyses** with your Strava data
2. **View traces** in Arize platform
3. **Set up alerts** for performance monitoring
4. **Create dashboards** for key metrics
5. **Analyze patterns** in your fitness data

**Happy tracking!** 🏃‍♂️💪📊

---

## 📞 Support

- **Arize Support**: [support@arize.com](mailto:support@arize.com)
- **Arize Slack**: [Join the community](https://arize.com/slack)
- **Documentation**: [docs.arize.com](https://docs.arize.com)



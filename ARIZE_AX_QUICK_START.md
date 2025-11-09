# Arize AX Quick Start

**Get Arize AX observability running in 3 steps using the [Arize AX MCP Server Tracing Assistant](https://arize.com/docs/ax/tracing-assistant).**

---

## ⚡ Quick Setup (3 Steps)

### 1. Get Arize Credentials
- Login to [app.arize.com](https://app.arize.com)
- Go to **Settings** → **API Keys**
- Copy your **Space ID** and **API Key**

### 2. Add to Environment
```bash
cd /Users/lmeng/fitness-tracker/backend

# Add to .env file
echo "ARIZE_SPACE_ID=your-space-id" >> .env
echo "ARIZE_API_KEY=your-api-key" >> .env
```

### 3. Restart Server
```bash
pkill -f health_main.py
.venv/bin/python health_main.py
```

**Look for:**
```
✅ Arize AX observability enabled
🔗 Connecting to Arize AX (Space: SPACE123...)
✅ Arize AX instrumentation complete
```

---

## 🧪 Test It

```bash
# Generate traces
cd backend
.venv/bin/python analyze_my_data.py

# Or refresh dashboard
open http://localhost:8001/dashboard.html
```

**View traces:** [app.arize.com](https://app.arize.com) → **ai-health-tracker** project

---

## 📊 What Gets Tracked

| Component | Details |
|-----------|---------|
| **Multi-Agent Workflow** | Activity, Recovery, Nutrition, Insights agents |
| **LLM Calls** | All prompts, responses, tokens, costs |
| **Tool Usage** | analyze_trends, calculate_readiness, detect_correlations |
| **Performance** | Latency, token usage, error rates |
| **Sessions** | Grouped by user_id |

---

## 🎨 Trace Structure

```
Health Analysis Workflow
├── Activity Agent (parallel)
│   ├── LLM Call
│   └── Tool: analyze_trends
├── Recovery Agent (parallel)
│   ├── LLM Call
│   └── Tool: calculate_readiness
├── Nutrition Agent (parallel)
│   └── LLM Call
└── Insights Agent (synthesis)
    ├── LLM Call
    └── Tool: detect_correlations
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| **No traces** | Check `.env` has valid ARIZE_SPACE_ID and ARIZE_API_KEY |
| **Import errors** | Run: `.venv/bin/pip install arize-otel` |
| **Traces delayed** | Wait 30-60 seconds, refresh Arize UI |
| **Server won't start** | Check credentials are correct |

---

## 📈 Key Metrics

- **Latency**: < 10 seconds per analysis
- **Token Usage**: Monitor LLM costs
- **Success Rate**: 100% agent completion
- **Error Rate**: < 1% failures

---

## 📚 Full Documentation

See **`ARIZE_AX_COMPLETE_SETUP.md`** for comprehensive setup guide.

---

## 🔗 Links

- **Arize Platform**: [app.arize.com](https://app.arize.com)
- **MCP Server**: [Arize AX MCP Server Tracing Assistant](https://arize.com/docs/ax/tracing-assistant)
- **Your Project**: ai-health-tracker

---

**Need Help?** Check the complete setup guide or Arize documentation.



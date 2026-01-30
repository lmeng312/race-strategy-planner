# Arize AX Quick Reference

**Fast setup guide for adding Arize observability to Race Strategy Planner.**

---

## ⚡ Quick Setup (3 Steps)

### 1. Get Credentials
- Login to [app.arize.com](https://app.arize.com)
- Go to **Settings** → **API Keys**
- Copy your **Space ID** and **API Key**

### 2. Add to `.env`
```bash
cd backend
echo "ARIZE_SPACE_ID=your-space-id" >> .env
echo "ARIZE_API_KEY=your-api-key" >> .env
```

### 3. Restart Server
```bash
pkill -f race_strategy_main.py
python race_strategy_main.py
```

**Done!** Traces are now flowing to Arize AX.

---

## 🧪 Test It

```bash
# Generate a trace
cd backend
.venv/bin/python analyze_my_data.py

# Or refresh the dashboard
open http://localhost:8001/dashboard.html
```

View traces: [app.arize.com](https://app.arize.com) → **race-strategy-planner** project

---

## 📊 What Gets Tracked

| Item | Details |
|------|---------|
| **Workflows** | Full health analysis pipeline |
| **Agents** | Activity, Recovery, Nutrition, Insights |
| **LLM Calls** | All prompts, responses, tokens |
| **Tools** | analyze_trends, calculate_readiness, detect_correlations |
| **Performance** | Latency, token usage, costs |
| **Sessions** | Grouped by user_id |

---

## 🔍 Trace Structure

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
└── Insights Agent (sequential)
    ├── LLM Call
    └── Tool: detect_correlations
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| **No traces** | Check `.env` has valid credentials |
| **Import errors** | Run: `.venv/bin/pip install arize-otel` |
| **Traces delayed** | Wait 30-60 seconds, then refresh Arize UI |
| **Credentials not loaded** | Restart server after adding to `.env` |

---

## 📈 Key Attributes

**Workflow:**
- `workflow.name`: "health_analysis"
- `workflow.agents`: List of agents executed

**Agent:**
- `agent.name`: "activity_agent", etc.
- `agent.role`: "performance_analyzer", etc.
- `data.*`: Workout counts, averages, etc.

**Session:**
- `session_id`: User ID (from request)
- `user_id`: Same as session_id

---

## 🎯 Best Practices

1. **Use session IDs** - Pass `user_id` in requests
2. **Monitor latency** - Keep < 10 seconds
3. **Track costs** - Monitor token usage
4. **Version prompts** - Update `version` in `using_prompt_template`
5. **Tag experiments** - Add custom tags to `using_attributes`

---

## 📚 Full Documentation

See **`ARIZE_AX_SETUP.md`** for comprehensive setup guide.

---

## 🔗 Useful Links

- **Arize Platform**: [app.arize.com](https://app.arize.com)
- **Arize Docs**: [docs.arize.com](https://docs.arize.com)
- **Your Project**: race-strategy-planner

---

**Need Help?** Check `ARIZE_AX_SETUP.md` or Arize documentation.



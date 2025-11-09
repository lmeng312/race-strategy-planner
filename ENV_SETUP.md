# Environment Variables Setup

Create a `.env` file in `/Users/lmeng/fitness-tracker/backend/` with the following:

```bash
# ============================================================================
# LLM CONFIGURATION (Required - Choose ONE)
# ============================================================================

# Option 1: OpenAI
OPENAI_API_KEY=your-openai-api-key-here

# Option 2: OpenRouter (for multiple LLM providers)
# OPENROUTER_API_KEY=your-openrouter-api-key-here
# OPENROUTER_MODEL=openai/gpt-4o-mini

# ============================================================================
# ARIZE AX OBSERVABILITY (Optional but Recommended)
# ============================================================================

# Get these from https://app.arize.com → Settings → API Keys
ARIZE_SPACE_ID=your-arize-space-id-here
ARIZE_API_KEY=your-arize-api-key-here

# Optional: Custom project name in Arize (default: "ai-health-tracker")
# ARIZE_PROJECT_NAME=my-fitness-tracker

# ============================================================================
# PERFORMANCE OPTIMIZATION
# ============================================================================

# LLM Performance Settings
LLM_MODEL=openai/gpt-4o-mini
LLM_MAX_TOKENS=1500
LLM_TEMPERATURE=0.5

# Response Caching
CACHE_ENABLED=1
CACHE_MAX_AGE=3600

# Data Limits
MAX_WORKOUTS_PER_ANALYSIS=100

# ============================================================================
# OPTIONAL FEATURES
# ============================================================================

# Web Search for Enhanced Insights (Optional)
# TAVILY_API_KEY=your-tavily-api-key-here
# SERPAPI_API_KEY=your-serpapi-api-key-here
```

## Quick Setup

```bash
cd /Users/lmeng/fitness-tracker/backend

# Create .env file
cat > .env << 'EOF'
# Your LLM key
OPENAI_API_KEY=sk-...

# Arize credentials (from app.arize.com)
ARIZE_SPACE_ID=your-space-id
ARIZE_API_KEY=your-api-key
EOF

# Restart server
pkill -f health_main.py
.venv/bin/python health_main.py
```

See **ARIZE_AX_SETUP.md** for detailed Arize configuration.



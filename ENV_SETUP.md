# Environment Variables Setup

Create a `.env` file in the `backend/` directory with the following:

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

# Optional: Custom project name in Arize (default: "race-strategy-planner")
# ARIZE_PROJECT_NAME=race-strategy-planner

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

# ============================================================================
# REDDIT API (Optional - for race insights from Reddit)
# ============================================================================

# Get these from https://www.reddit.com/prefs/apps
# 1. Create a new app (choose "script" type)
# 2. Copy the client ID (under app name) and secret
REDDIT_CLIENT_ID=your-reddit-client-id-here
REDDIT_CLIENT_SECRET=your-reddit-client-secret-here
REDDIT_USER_AGENT=race-strategy-planner/1.0

# Optional: For authenticated access (higher rate limits)
# REDDIT_USERNAME=your-reddit-username
# REDDIT_PASSWORD=your-reddit-password

# Reddit cache duration (default: 7 days = 604800 seconds)
# REDDIT_CACHE_MAX_AGE_SECONDS=604800
```

## Quick Setup

```bash
cd backend

# Create .env file
cat > .env << 'EOF'
# Your LLM key
OPENAI_API_KEY=sk-...

# Arize credentials (from app.arize.com)
ARIZE_SPACE_ID=your-space-id
ARIZE_API_KEY=your-api-key
EOF

# Restart server
pkill -f race_strategy_main.py
python race_strategy_main.py
```

See **ARIZE_AX_SETUP.md** for detailed Arize configuration.



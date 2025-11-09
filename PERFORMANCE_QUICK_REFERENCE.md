# ⚡ Performance Quick Reference

## 🎯 Your Current Performance

```bash
curl http://localhost:8001/api/cache/stats
```

**Current Settings:**
```json
{
  "cache_enabled": true,
  "cached_entries": 0,
  "max_age_seconds": 3600,
  "model": "openai/gpt-4o-mini",
  "max_tokens": "1500"
}
```

**Expected Performance:**
- First analysis: **5-8 seconds**
- Cached analysis: **0.1 seconds** ⚡
- Nutrition estimate: **2-3 seconds**

---

## 🚀 Make It Faster (3 Steps)

### 1. Edit Your `.env` File

```bash
cd /Users/lmeng/fitness-tracker/backend
nano .env
```

### 2. Add Speed Settings

```bash
# Choose ONE profile:

# ⚡ FASTEST (2-3 seconds)
LLM_MODEL=google/gemini-2.0-flash-exp
LLM_MAX_TOKENS=1000
LLM_TEMPERATURE=0.3
MAX_WORKOUTS_PER_ANALYSIS=50

# ⚡⚡ BALANCED (5-8 seconds) - Current ✅
LLM_MODEL=openai/gpt-4o-mini
LLM_MAX_TOKENS=1500
LLM_TEMPERATURE=0.5
MAX_WORKOUTS_PER_ANALYSIS=100

# ⚡⚡⚡ QUALITY (15-20 seconds)
LLM_MODEL=anthropic/claude-3.5-sonnet
LLM_MAX_TOKENS=2500
LLM_TEMPERATURE=0.7
MAX_WORKOUTS_PER_ANALYSIS=200
```

### 3. Restart Server

```bash
lsof -ti:8001 | xargs kill -9
.venv/bin/python health_main.py &
```

---

## 🔧 Quick Commands

```bash
# Check current settings
curl http://localhost:8001/api/cache/stats | python3 -m json.tool

# Clear cache (force fresh analysis)
curl -X POST http://localhost:8001/api/cache/clear

# Test speed
time curl -X POST http://localhost:8001/api/analyze-health \
  -H "Content-Type: application/json" \
  -d @sample_data.json > /dev/null 2>&1
```

---

## 💡 What Makes It Fast?

1. **✅ Caching** - 2nd request is instant
2. **✅ Data limiting** - Only 100 most recent workouts
3. **✅ Reduced tokens** - 1500 vs 2000 default
4. **✅ Lower temperature** - 0.5 = faster
5. **✅ Parallel agents** - 3 run at once
6. **✅ Request timeout** - 30 sec max

---

## 🎯 Recommendations

**For Daily Use:** Keep current settings ✅
- Fast enough (5-8 sec)
- High quality
- Good balance

**For Demos:** Use Gemini Flash
- Ultra-fast (2-3 sec)
- Free tier available
- Slightly lower quality

**For Deep Analysis:** Use Claude
- Highest quality
- Slower (15-20 sec)
- Best insights

---

**See `PERFORMANCE_OPTIMIZATION.md` for full details!**



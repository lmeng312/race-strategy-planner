# 🏃 AI Health Tracker - Your Personal Setup

## 🎉 Your Data is Ready!

You've successfully imported **1,165 activities** from Strava covering **6 years** of training!

### 📊 Your Stats at a Glance:
- **Total Distance**: 4,771.8 miles
- **Total Time**: 1,019 hours
- **675 runs** @ avg 8:40/mile pace
- **Best pace**: 4:54/mile 🔥
- **Improvement**: 1.7% faster in 2024-2025!

---

## 🚀 How to Use Your Health Tracker

### 1. **View Your Dashboard**

Open in browser:
```
http://localhost:8001/dashboard.html
```

Features:
- 📈 Performance trends (now with MM:SS pace formatting!)
- 🎯 Readiness score (1-10)
- 💡 AI-generated insights
- 🔗 Correlation analysis
- 🍽️ Nutrition tracking

### 2. **Get AI Insights on Your Data**

Run this anytime to get fresh insights:
```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python analyze_my_data.py
```

This analyzes your last 6 months and gives you:
- Readiness score
- Training volume analysis
- Performance trends
- Recovery recommendations
- Nutrition optimization tips

### 3. **Ask Nutrition Questions**

```bash
curl -X POST http://localhost:8001/api/nutrition/estimate \
  -H "Content-Type: application/json" \
  -d '{"meal_description": "2 eggs, toast with avocado, coffee"}'
```

The AI will estimate:
- Calories
- Protein, Carbs, Fat
- Confidence score

### 4. **Upload New Data**

When you export more Strava activities:

```bash
cd /Users/lmeng/fitness-tracker/backend

# Convert new Strava export
.venv/bin/python convert_strava.py

# Upload to system
curl -X POST http://localhost:8001/api/upload-data \
  -F "file=@strava_converted.csv"
```

---

## 📁 Your Files

### Data Files:
- `strava_converted.csv` - Your 1,165 activities (Imperial units!)
- `analysis_result.json` - Latest AI analysis
- `my_health_data.csv` - Template for manual entry

### Scripts:
- `convert_strava.py` - Convert Strava exports to Imperial
- `analyze_my_data.py` - Get AI insights
- `health_main.py` - The backend server

---

## 🎯 Next Steps

### Add Sleep & HRV Data

If you have Apple Watch, Garmin, or Oura data, add it to get better insights!

Edit `strava_converted.csv` to add:
- `sleep_hours` - Hours of sleep
- `hrv_ms` - Heart Rate Variability
- `rhr_bpm` - Resting Heart Rate
- `weight_lbs` - Daily weight

### Track Nutrition

Use the AI estimator:
```bash
curl -X POST http://localhost:8001/api/nutrition/estimate \
  -H "Content-Type: application/json" \
  -d '{"meal_description": "YOUR MEALS HERE"}'
```

Or add to CSV manually:
- `calories_intake`
- `protein_g`
- `carbs_g`
- `fat_g`

### Set Goals

Add goals to your analysis requests:
```json
{
  "goals": {
    "weekly_runs": 4,
    "target_pace_min_per_mile": 8.0,
    "target_weekly_miles": 25
  }
}
```

---

## 💡 Pro Tips

### 1. **Track Consistently**
The more data, the better the correlations! Try to log:
- Sleep (even rough estimates)
- Nutrition (use AI estimator)
- How you feel (perceived energy)

### 2. **Look for Patterns**
After 20+ workouts with recovery data, the system can detect:
- Sleep → Performance correlations
- HRV → Readiness patterns
- Nutrition → Energy correlations

### 3. **Use Readiness Score**
- **8-10**: Great day for hard workouts
- **6-7**: Moderate training
- **4-5**: Easy/recovery day
- **1-3**: Rest recommended

### 4. **Pace Display**
- Data stored as decimal (7.91 min/mile)
- Dashboard shows MM:SS (7:54 /mile)
- Both are correct - just different formats!

---

## 🔧 Troubleshooting

### Server Not Running?
```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python health_main.py
```

### Port 8001 In Use?
```bash
lsof -ti:8001 | xargs kill -9
```

### Need to Reconvert Strava Data?
```bash
cd backend
.venv/bin/python convert_strava.py
```

### Want Fresh Analysis?
```bash
.venv/bin/python analyze_my_data.py
```

---

## 📊 Your Training Highlights

### Overall (2020-2025):
- **1,165 activities** across 6 years
- **4,771.8 total miles**
- **1,019 hours** of training

### Running:
- **675 runs** = 3,415.3 miles
- **Average**: 8:40 /mile
- **Best**: 4:54 /mile
- **2024-2025**: 1.7% faster than before! 📈

### Other:
- **134 cycling rides** = 1,103.5 mi
- **171 strength sessions**
- **45 walks** = 247 mi

---

## 🎉 You're All Set!

Your AI Health Tracker is fully operational with:
- ✅ 6 years of Strava data imported
- ✅ Imperial units (miles, min/mile, mph)
- ✅ AI-powered insights
- ✅ Performance trend analysis
- ✅ Dashboard with proper pace formatting
- ✅ Nutrition estimation
- ✅ OpenRouter API configured

**Start exploring your data at:**
http://localhost:8001/dashboard.html

Questions? Check `HEALTH_TRACKER_README.md` for full documentation!

---

**Keep training hard! 🏃‍♂️💪**



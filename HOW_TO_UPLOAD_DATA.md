# 📁 How to Upload Your Data (No API Required!)

## 🎯 Three Easy Ways to Add Your Data

### 1. **📁 Upload a File** (Bulk Import)

**Best for:** Importing lots of activities at once (Strava exports, historical data)

**Steps:**
1. Open http://localhost:8001/upload.html
2. Click the **"Upload File"** tab
3. Drag & drop your CSV or Excel file, or click to browse
4. Wait for upload confirmation
5. Go to dashboard to see your data!

**Supported formats:**
- `.csv` files
- `.xlsx` (Excel)
- `.xls` (Old Excel)

**CSV Format Example:**
```csv
date,activity_type,duration_min,distance_miles,avg_pace_min_per_mile,avg_hr_bpm,calories_burned
2024-10-20,running,30,3.1,9.68,155,350
2024-10-21,cycling,60,12.4,,145,500
```

**Pro Tip:** Already have Strava data? Use the converter:
```bash
cd /Users/lmeng/fitness-tracker/backend
.venv/bin/python convert_strava.py
```

---

### 2. **🏃 Log a Single Workout** (Manual Entry)

**Best for:** Adding today's workout, one-off activities

**Steps:**
1. Open http://localhost:8001/upload.html
2. Click the **"Add Activity"** tab
3. Fill in the form:
   - Date (defaults to today)
   - Activity type (running, cycling, etc.)
   - Duration in minutes
   - Distance (optional)
   - Heart rate (optional)
   - Notes (optional)
4. Click "Save Activity"
5. Done! ✅

**Activity Types Available:**
- 🏃 Running
- 🚴 Cycling
- 🏊 Swimming
- 🚶 Walking
- 💪 Strength
- 🧘 Yoga
- Other

---

### 3. **🍽️ Log Your Nutrition** (AI or Manual)

**Best for:** Daily food tracking with AI help!

#### Option A: AI Estimator (Recommended!)

**Steps:**
1. Open http://localhost:8001/upload.html
2. Click the **"Log Nutrition"** tab
3. Select the date
4. Describe your meals naturally in the text box:
   ```
   Oatmeal with banana for breakfast, 
   grilled chicken caesar salad for lunch, 
   salmon with quinoa and vegetables for dinner,
   protein shake after workout
   ```
5. Click "🤖 Estimate with AI"
6. Review the AI's estimate (calories, protein, carbs, fat)
7. Click "💾 Save This Entry"

**How it works:**
- Uses OpenAI/OpenRouter to analyze your description
- Estimates realistic portion sizes
- Provides confidence score
- You can adjust if needed

**Example Results:**
```
Calories: 2,150 kcal
Protein: 135g
Carbs: 270g
Fat: 55g
Confidence: 85%
```

#### Option B: Manual Entry

If you already know the exact numbers:
1. Click "✏️ Enter Manually Instead"
2. Enter calories and macros directly
3. Click "Save Manually"

---

## 🌟 Quick Start Examples

### Example 1: Log Today's Run
1. Go to http://localhost:8001/upload.html
2. Click "Add Activity"
3. Fill in:
   - Date: (today)
   - Type: Running
   - Duration: 30 minutes
   - Distance: 3.1 miles
   - Heart Rate: 155 bpm
4. Save!

### Example 2: Track Your Meals with AI
1. Go to http://localhost:8001/upload.html
2. Click "Log Nutrition"
3. Describe: "Large coffee with milk, bagel with cream cheese, mixed green salad with chicken breast and olive oil dressing, apple, pasta with marinara sauce and meatballs, glass of wine"
4. Click "Estimate with AI"
5. Review and save!

### Example 3: Import Your Strava History
1. Export from Strava (all activities)
2. Run converter:
   ```bash
   cd /Users/lmeng/fitness-tracker/backend
   .venv/bin/python convert_strava.py
   ```
3. Go to http://localhost:8001/upload.html
4. Drag `strava_converted.csv` onto the upload zone
5. Wait for "✓ Success!" message
6. Check dashboard for all your data!

---

## 💡 Pro Tips

### For File Uploads:
- ✅ **CSV is preferred** - faster and more reliable
- ✅ **Include headers** - first row should be column names
- ✅ **Date format**: YYYY-MM-DD (e.g., 2024-10-20)
- ✅ **Missing data?** Leave cells empty or use `null`
- ⚠️ **Large files?** Upload in batches (500 rows at a time)

### For Activity Tracking:
- 📝 **Add notes!** "Felt great", "Tired legs", etc. - helps spot patterns
- ⏱️ **Don't have a watch?** Estimate duration - it's better than nothing
- 🎯 **Consistency > Perfection** - log regularly, even if some data is missing

### For Nutrition:
- 🤖 **Use AI estimator first** - it's surprisingly accurate!
- 📝 **Be specific** - "large chicken breast" vs "chicken"
- 🍽️ **Include snacks** - they add up!
- 📊 **Track for 2-3 days** then see patterns
- 🎯 **Don't stress perfection** - rough estimates are fine

---

## 🔗 Access Links

- **Upload Page**: http://localhost:8001/upload.html
- **Dashboard**: http://localhost:8001/dashboard.html
- **API Docs**: http://localhost:8001/docs
- **Main Page**: http://localhost:8001

---

## ❓ Common Questions

**Q: Can I edit data after uploading?**
A: Currently, you'd need to re-upload a corrected CSV. Full edit features coming in Phase 2!

**Q: How accurate is the AI nutrition estimator?**
A: Typically 80-90% accurate. It uses realistic portion sizes and standard recipes.

**Q: Can I upload from my phone?**
A: Yes! Just open the upload page on your phone browser (works on mobile Safari/Chrome).

**Q: What if I don't have heart rate data?**
A: That's fine! Leave it empty. The system works with whatever data you have.

**Q: How much data should I have for insights?**
A: For basic analysis: 5-10 workouts. For correlations: 20+ workouts with recovery data.

**Q: Can I import from Apple Health / Garmin / Fitbit?**
A: Export to CSV first, then upload. Phase 2 will have direct integrations!

---

## 🎉 You're Ready!

Start uploading your data now:
👉 http://localhost:8001/upload.html

Then check out your personalized insights:
👉 http://localhost:8001/dashboard.html

**Happy tracking!** 🏃‍♂️💪📊



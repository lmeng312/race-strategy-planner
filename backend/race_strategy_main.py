"""
Race Strategy Planner - Backend
Multi-agent system for race strategy planning and training progress analysis

Analyzes training data to determine race readiness and generates personalized race pacing strategies.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from pathlib import Path
import os
import json
import pandas as pd
from dotenv import load_dotenv, find_dotenv
from sqlalchemy.orm import Session
from sqlalchemy import and_

load_dotenv(find_dotenv())

# Database imports
from database import init_db, get_db_session
from models import User, Workout, UserPreferences, InfluencerSource, WorkoutSplit, Race, TrainingPlan, TrainingPlanDay
from strava_client import StravaClient, STRAVA_WEBHOOK_VERIFY_TOKEN
from reddit_client import RedditClient
from workout_classifier import classify_run_type_with_splits

# Observability (Arize AX - OpenInference)
try:
    from arize.otel import register
    from openinference.instrumentation.langchain import LangChainInstrumentor
    from openinference.instrumentation.litellm import LiteLLMInstrumentor
    from openinference.instrumentation import using_prompt_template, using_attributes
    from openinference.semconv.trace import SpanAttributes, OpenInferenceSpanKindValues
    from opentelemetry import trace
    from opentelemetry.trace import Status, StatusCode
    _TRACING = True
    print("✅ Arize AX observability enabled")
except Exception as e:
    print(f"⚠️  Arize AX not available: {e}")
    def using_prompt_template(**kwargs):
        from contextlib import contextmanager
        @contextmanager
        def _noop():
            yield
        return _noop()
    def using_attributes(*args, **kwargs):
        from contextlib import contextmanager
        @contextmanager
        def _noop():
            yield
        return _noop()
    _TRACING = False

# LangGraph + LangChain
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from typing_extensions import TypedDict, Annotated
import operator
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from functools import lru_cache
import hashlib
import httpx


# ============================================================================
# CACHING & PERFORMANCE
# ============================================================================

def hash_data(data: dict) -> str:
    """Create hash of data for caching"""
    # Custom JSON encoder to handle date objects
    def default_encoder(obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
    
    return hashlib.md5(json.dumps(data, sort_keys=True, default=default_encoder).encode()).hexdigest()


# Simple in-memory cache for analysis results
_analysis_cache = {}
_reddit_cache = {}  # Cache for Reddit insights
CACHE_ENABLED = os.getenv("ENABLE_CACHE", "1").lower() not in {"0", "false", "no"}
CACHE_MAX_AGE = int(os.getenv("CACHE_MAX_AGE_SECONDS", "3600"))  # 1 hour default
REDDIT_CACHE_MAX_AGE = int(os.getenv("REDDIT_CACHE_MAX_AGE_SECONDS", "604800"))  # 7 days default
LITE_MODE = os.getenv("LITE_MODE", "0").lower() not in {"0", "false", "no"}  # Skip expensive correlations
COACH_MODE = os.getenv("COACH_MODE", "0").lower() not in {"0", "false", "no"}

# Initialize Reddit client
reddit_client = RedditClient()


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class WorkoutData(BaseModel):
    """Single workout entry"""
    date: date
    activity_type: str = Field(description="running, cycling, swimming, strength, rest, etc.")
    duration_min: Optional[int] = None
    distance_km: Optional[float] = None
    avg_pace_min_per_km: Optional[float] = None
    avg_speed_kph: Optional[float] = None
    avg_power_watts: Optional[int] = None
    avg_hr_bpm: Optional[int] = Field(None, ge=30, le=220)
    max_hr_bpm: Optional[int] = Field(None, ge=30, le=220)
    calories_burned: Optional[int] = None
    workout_type: Optional[str] = Field(None, description="Classified workout type: easy, tempo, interval, long_run, race, etc.")
    elevation_gain_ft: Optional[float] = Field(None, description="Total elevation gain in feet")
    notes: Optional[str] = None


class RecoveryData(BaseModel):
    """Daily recovery metrics"""
    date: date
    sleep_hours: Optional[float] = Field(None, ge=0, le=14)
    sleep_quality_score: Optional[int] = Field(None, ge=1, le=10)
    hrv_ms: Optional[int] = Field(None, ge=10, le=200, description="Heart Rate Variability")
    rhr_bpm: Optional[int] = Field(None, ge=30, le=100, description="Resting Heart Rate")
    weight_kg: Optional[float] = None
    perceived_energy: Optional[int] = Field(None, ge=1, le=10)
    notes: Optional[str] = None


class RaceGoals(BaseModel):
    """Race goals and context for strategy analysis"""
    goal_pace_min_mi: Optional[float] = None
    goal_time_seconds: Optional[int] = None


class TrainingPlanPreferences(BaseModel):
    """Preferences for training plan generation"""
    include_cross_training: bool = False
    preferred_workout_days: Optional[List[str]] = None


class RaceStrategyRequest(BaseModel):
    """Request for race strategy analysis"""
    user_id: Optional[str] = "default_user"
    date_range_start: Optional[date] = None
    date_range_end: Optional[date] = None
    workouts: List[WorkoutData] = []
    recovery: List[RecoveryData] = []
    goals: Optional[Dict[str, Any]] = None
    race_goals: Optional[RaceGoals] = None  # Race context for comparison
    session_id: Optional[str] = None


# ------------------------------
# Coach Mode: Pydantic models
# ------------------------------

class PreferencesUpsert(BaseModel):
    equipment: List[str] = []
    dietary_prefs: List[str] = []


class InfluencerEntry(BaseModel):
    platform: Optional[str] = None
    handle: Optional[str] = None
    url: Optional[str] = None
    tags: List[str] = []


class InfluencersUpsert(BaseModel):
    sources: List[InfluencerEntry]


class SuggestWorkoutRequest(BaseModel):
    request: str = Field(description="Natural language intent, e.g., '45 min strength for knee strengthening'")
    equipment: Optional[List[str]] = None
    focus: Optional[str] = None
    duration_min: Optional[int] = None


class WorkoutBlock(BaseModel):
    name: str
    duration_min: int
    instructions: str
    exercises: Optional[List[Dict[str, Any]]] = None  # [{name, sets, reps, tempo, rest_sec, rpe, cues}]


class WorkoutPlanResponse(BaseModel):
    title: str
    total_duration_min: int
    focus: Optional[str] = None
    equipment: List[str] = []
    blocks: List[WorkoutBlock] = []
    rationale: Optional[str] = None
    more_about_this_plan: List[str] = []
    readiness_score: Optional[int] = None
    recommended_intensity: Optional[str] = None
    pace_zones: Optional[Dict[str, Any]] = None


class SuggestMealsRequest(BaseModel):
    workout_type: str
    duration_min: int
    timing: str = Field(description="pre or post")
    dietary_prefs: List[str] = []


class MealSuggestion(BaseModel):
    name: str
    calories: int
    protein_g: int
    carbs_g: int
    fat_g: int
    notes: Optional[str] = None


class MealSuggestionsResponse(BaseModel):
    pre: List[MealSuggestion] = []
    post: List[MealSuggestion] = []
    rationale: Optional[str] = None
    more_about_this_plan: List[str] = []


class RedditInsights(BaseModel):
    """Reddit insights for a race"""
    summary: str
    course_tips: List[str] = []
    weather_patterns: List[str] = []
    pacing_strategies: List[str] = []
    common_mistakes: List[str] = []
    source_count: int = 0
    subreddits_searched: List[str] = []
    cached_until: Optional[datetime] = None


class RaceStrategyResponse(BaseModel):
    """Response with race strategy and training analysis"""
    readiness_score: int = Field(ge=1, le=10)
    activity_summary: str
    recovery_summary: str
    insights: List[str]
    correlations: List[Dict[str, Any]] = []
    recommendations: List[str] = []
    tool_calls: List[Dict[str, Any]] = []
    reddit_insights: Optional[RedditInsights] = None



# ============================================================================
# LLM INITIALIZATION
# ============================================================================

def _init_llm():
    """Initialize LLM (OpenAI or OpenRouter)"""
    class _Fake:
        def __init__(self):
            pass
        def bind_tools(self, tools):
            return self
        def invoke(self, messages):
            class _Msg:
                content = "Test health analysis"
                tool_calls: List[Dict[str, Any]] = []
            return _Msg()

    if os.getenv("TEST_MODE"):
        return _Fake()
    
    # Get model settings from env (allows easy switching)
    model_name = os.getenv("LLM_MODEL", "openai/gpt-4o-mini")
    max_tokens = int(os.getenv("LLM_MAX_TOKENS", "1500"))  # Reduced from 2000
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.5"))  # Reduced for faster, focused responses
    
    if os.getenv("OPENAI_API_KEY"):
        return ChatOpenAI(
            model=model_name.replace("openai/", ""),  # Remove openrouter prefix
            temperature=temperature,
            max_tokens=max_tokens,
            request_timeout=30  # 30 second timeout
        )
    elif os.getenv("OPENROUTER_API_KEY"):
        return ChatOpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            request_timeout=30
        )
    else:
        raise ValueError("Please set OPENAI_API_KEY or OPENROUTER_API_KEY in your .env")


llm = _init_llm()


# ============================================================================
# HEALTH-SPECIFIC TOOLS
# ============================================================================

# Nutrition functionality removed - not needed for race strategy planner

@tool
def calculate_readiness_score(sleep_hours: float, hrv_ms: int, rhr_bpm: int, 
                              training_load: str, days_since_rest: int) -> dict:
    """
    Calculate daily readiness score (1-10) based on recovery metrics.
    
    Args:
        sleep_hours: Hours of sleep last night
        hrv_ms: Heart Rate Variability in milliseconds
        rhr_bpm: Resting Heart Rate in beats per minute
        training_load: Training load level (low, moderate, high)
        days_since_rest: Number of consecutive training days
    
    Returns:
        Dict with readiness_score and explanation
    """
    score = 5.0  # Start at middle
    factors = []
    
    # Sleep impact (0-3 points)
    if sleep_hours >= 8:
        score += 2.5
        factors.append("Excellent sleep (8+ hours)")
    elif sleep_hours >= 7:
        score += 1.5
        factors.append("Good sleep (7+ hours)")
    elif sleep_hours >= 6:
        score += 0.5
        factors.append("Adequate sleep (6+ hours)")
    else:
        score -= 1
        factors.append("Insufficient sleep (<6 hours)")
    
    # HRV impact (0-2 points)
    # Assuming 60ms is baseline for active adult
    if hrv_ms >= 70:
        score += 2
        factors.append("High HRV (excellent recovery)")
    elif hrv_ms >= 55:
        score += 1
        factors.append("Normal HRV (good recovery)")
    elif hrv_ms >= 45:
        score += 0
        factors.append("Below average HRV")
    else:
        score -= 1
        factors.append("Low HRV (poor recovery)")
    
    # RHR impact (0-1 points)
    # Lower RHR typically better for athletes
    if rhr_bpm <= 50:
        score += 1
        factors.append("Excellent resting heart rate")
    elif rhr_bpm <= 60:
        score += 0.5
        factors.append("Good resting heart rate")
    
    # Training load impact (-2 to 0 points)
    if training_load == "high" and days_since_rest >= 4:
        score -= 2
        factors.append("High training load without adequate rest")
    elif training_load == "high":
        score -= 1
        factors.append("High training load")
    elif training_load == "moderate":
        score -= 0.5
        factors.append("Moderate training load")
    
    # Days since rest impact
    if days_since_rest >= 5:
        score -= 1.5
        factors.append(f"{days_since_rest} days without rest (fatigue risk)")
    elif days_since_rest >= 3:
        score -= 0.5
        factors.append(f"{days_since_rest} consecutive training days")
    
    # Clamp to 1-10 range
    final_score = max(1, min(10, round(score)))
    
    # Generate recommendation
    if final_score >= 8:
        recommendation = "Excellent readiness - good day for high-intensity training"
    elif final_score >= 6:
        recommendation = "Good readiness - suitable for moderate training"
    elif final_score >= 4:
        recommendation = "Below optimal - consider light/active recovery"
    else:
        recommendation = "Low readiness - rest day recommended"
    
    return {
        "readiness_score": final_score,
        "recommendation": recommendation,
        "factors": factors
    }


@tool
def analyze_performance_trends(workouts: Optional[List[dict]] = None, metric: str = "pace") -> dict:
    """
    Analyze performance trends over time for a specific metric.
    
    Args:
        workouts: Optional list of workout dictionaries with date, activity_type, and metrics.
                  If not provided or empty, returns insufficient_data message.
        metric: Metric to analyze (pace, power, distance, etc.)
    
    Returns:
        Dict with trend analysis including improvement percentage, best/worst, patterns
    """
    if workouts is None:
        workouts = []
    if not workouts:
        return {"trend": "insufficient_data", "message": "Not enough data for trend analysis"}
    
    # Convert to DataFrame for analysis
    df = pd.DataFrame(workouts)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    
    # Filter by activity type if analyzing pace/power
    if metric == "pace":
        df = df[df['activity_type'] == 'running']
        metric_col = 'avg_pace_min_per_km'
    elif metric == "power":
        df = df[df['activity_type'] == 'cycling']
        metric_col = 'avg_power_watts'
    else:
        metric_col = metric
    
    if metric_col not in df.columns or df[metric_col].isna().all():
        return {"trend": "no_data", "message": f"No data available for {metric}"}
    
    # Remove NaN values
    df_clean = df[df[metric_col].notna()]
    
    if len(df_clean) < 3:
        return {"trend": "insufficient_data", "message": "Need at least 3 data points"}
    
    # Calculate statistics
    first_value = df_clean[metric_col].iloc[0]
    last_value = df_clean[metric_col].iloc[-1]
    best_value = df_clean[metric_col].min() if metric == "pace" else df_clean[metric_col].max()
    worst_value = df_clean[metric_col].max() if metric == "pace" else df_clean[metric_col].min()
    
    # Calculate improvement (pace: lower is better, power: higher is better)
    if metric == "pace":
        improvement_pct = ((first_value - last_value) / first_value) * 100
        improving = last_value < first_value
    else:
        improvement_pct = ((last_value - first_value) / first_value) * 100
        improving = last_value > first_value
    
    return {
        "metric": metric,
        "trend": "improving" if improving else "declining",
        "improvement_percentage": round(improvement_pct, 1),
        "current_value": round(last_value, 2),
        "starting_value": round(first_value, 2),
        "best_value": round(best_value, 2),
        "data_points": len(df_clean),
        "date_range": f"{df_clean['date'].min().strftime('%Y-%m-%d')} to {df_clean['date'].max().strftime('%Y-%m-%d')}"
    }


@tool
def detect_correlations(performance_data: List[dict], recovery_data: List[dict], 
                        nutrition_data: List[dict]) -> List[dict]:
    """
    Detect statistical correlations between recovery/nutrition factors and performance.
    
    Args:
        performance_data: List of workout performance metrics
        recovery_data: List of sleep/HRV data
        nutrition_data: List of nutrition logs
    
    Returns:
        List of correlation findings with strength and insights
    """
    if len(performance_data) < 20:
        return [{
            "factor": "insufficient_data",
            "correlation": 0,
            "message": "Need at least 20 workouts for reliable correlation analysis"
        }]
    
    try:
        # Create DataFrames
        perf_df = pd.DataFrame(performance_data)
        rec_df = pd.DataFrame(recovery_data)
        nutr_df = pd.DataFrame(nutrition_data)
        
        # Merge on date
        perf_df['date'] = pd.to_datetime(perf_df['date'])
        rec_df['date'] = pd.to_datetime(rec_df['date'])
        nutr_df['date'] = pd.to_datetime(nutr_df['date'])
        
        # Merge recovery with performance (use previous night's data)
        rec_df['next_date'] = rec_df['date'] + pd.Timedelta(days=1)
        merged = pd.merge(perf_df, rec_df, left_on='date', right_on='next_date', how='inner', suffixes=('', '_rec'))
        merged = pd.merge(merged, nutr_df, on='date', how='left', suffixes=('', '_nutr'))
        
        if len(merged) < 10:
            return [{"factor": "insufficient_overlap", "correlation": 0, 
                    "message": "Not enough overlapping data points"}]
        
        correlations = []
        
        # Analyze sleep → performance
        if 'sleep_hours' in merged.columns and 'avg_pace_min_per_km' in merged.columns:
            sleep_pace = merged[['sleep_hours', 'avg_pace_min_per_km']].dropna()
            if len(sleep_pace) >= 10:
                corr = sleep_pace.corr().iloc[0, 1]
                correlations.append({
                    "factor": "Sleep Duration",
                    "correlation": round(corr, 3),
                    "strength": "strong" if abs(corr) > 0.6 else "moderate" if abs(corr) > 0.4 else "weak",
                    "insight": f"Sleep hours correlates with running pace (r={corr:.2f})",
                    "sample_size": len(sleep_pace)
                })
        
        # Analyze HRV → performance
        if 'hrv_ms' in merged.columns and 'avg_pace_min_per_km' in merged.columns:
            hrv_pace = merged[['hrv_ms', 'avg_pace_min_per_km']].dropna()
            if len(hrv_pace) >= 10:
                corr = hrv_pace.corr().iloc[0, 1]
                correlations.append({
                    "factor": "Heart Rate Variability",
                    "correlation": round(corr, 3),
                    "strength": "strong" if abs(corr) > 0.6 else "moderate" if abs(corr) > 0.4 else "weak",
                    "insight": f"HRV correlates with running pace (r={corr:.2f})",
                    "sample_size": len(hrv_pace)
                })
        
        # Analyze carbs → performance
        if 'carbs_g' in merged.columns and 'avg_pace_min_per_km' in merged.columns:
            carbs_pace = merged[['carbs_g', 'avg_pace_min_per_km']].dropna()
            if len(carbs_pace) >= 10:
                corr = carbs_pace.corr().iloc[0, 1]
                correlations.append({
                    "factor": "Carbohydrate Intake",
                    "correlation": round(corr, 3),
                    "strength": "strong" if abs(corr) > 0.6 else "moderate" if abs(corr) > 0.4 else "weak",
                    "insight": f"Carb intake correlates with running pace (r={corr:.2f})",
                    "sample_size": len(carbs_pace)
                })
        
        # Sort by correlation strength
        correlations.sort(key=lambda x: abs(x['correlation']), reverse=True)
        
        return correlations[:5]  # Return top 5
    
    except Exception as e:
        return [{"error": str(e), "correlation": 0}]


# ------------------------------
# Coach Mode Tools
# ------------------------------

@tool
def generate_workout_plan(intent: str, equipment: List[str], focus: Optional[str] = None, duration_min: Optional[int] = None) -> dict:
    """Generate a structured workout plan from a natural-language intent, tailored to available equipment.
    Returns a dict with title, total_duration_min, focus, equipment, blocks[{name,duration_min,instructions,exercises[]}], rationale.
    """
    try:
        duration_hint = f"Target duration: {duration_min} minutes." if duration_min else ""
        eq = ", ".join(equipment) if equipment else "bodyweight"
        prompt = f"""
You are a certified strength coach. Create a time-boxed, safe and progressive workout.

Intent: {intent}
Focus: {focus or 'general strength'}
Equipment available: {eq}
{duration_hint}

Rules:
- Keep total time within ±5 minutes of target if provided
- Use only available equipment; default to bodyweight otherwise
- Include warm-up, main sets (with reps/tempo), and cooldown/mobility
- Emphasize joint-friendly progressions if knee focus is requested
 - For Main Set, provide 3–5 exercises each with: sets, reps, tempo, rest_sec, target RPE, and 1–2 coaching cues

Return ONLY valid JSON with keys: title,total_duration_min,focus,equipment,blocks(name,duration_min,instructions,exercises[{name,sets,reps,tempo,rest_sec,rpe,cues}]),rationale
"""
        response = llm.invoke([
            SystemMessage(content="You return JSON only."),
            HumanMessage(content=prompt)
        ])
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        plan = json.loads(content)
        return plan
    except Exception:
        # Simple fallback template
        total = duration_min or 45
        warm = max(5, int(total * 0.15))
        cool = max(5, int(total * 0.15))
        main = max(10, total - warm - cool)
        return {
            "title": "Structured Strength Session",
            "total_duration_min": total,
            "focus": focus or "strength",
            "equipment": equipment or ["bodyweight"],
            "blocks": [
                {
                    "name": "Warm-up",
                    "duration_min": warm,
                    "instructions": "Light cardio + dynamic mobility (hips, knees, ankles)",
                    "exercises": [
                        {"name":"Bike/Easy Cardio","sets":1,"reps":warm*60,"tempo":"steady","rest_sec":0,"rpe":3,"cues":"Nasal breathing, light sweat"},
                        {"name":"Leg Swings + Ankle Rocks","sets":1,"reps":10,"tempo":"controlled","rest_sec":0,"rpe":2,"cues":"Tall posture, smooth range"}
                    ]
                },
                {
                    "name": "Main Set",
                    "duration_min": main,
                    "instructions": "3 rounds, rest 60–90s between exercises",
                    "exercises": [
                        {"name":"Split Squat (DB)","sets":3,"reps":8,"tempo":"3-1-1","rest_sec":60,"rpe":7,"cues":"Slow down, knee tracks toes"},
                        {"name":"Romanian Deadlift (DB/KB)","sets":3,"reps":10,"tempo":"3-0-1","rest_sec":60,"rpe":7,"cues":"Hinge at hips, long spine"},
                        {"name":"Step-up (knee-friendly)","sets":3,"reps":10,"tempo":"2-1-1","rest_sec":45,"rpe":6,"cues":"Soft landing, drive through mid-foot"},
                        {"name":"Side Plank","sets":3,"reps":30,"tempo":"hold","rest_sec":30,"rpe":6,"cues":"Ribs down, glutes on"}
                    ]
                },
                {
                    "name": "Cooldown",
                    "duration_min": cool,
                    "instructions": "Easy walk + quad/hamstring/calf stretches and breathing",
                    "exercises": [
                        {"name":"Quad/Calf Stretch","sets":1,"reps":60,"tempo":"hold","rest_sec":0,"rpe":2,"cues":"Gentle, no pain"}
                    ]
                }
            ],
            "rationale": "Fallback template respecting equipment and duration."
        }


@tool
def suggest_meals(workout_type: str, duration_min: int, dietary_prefs: List[str]) -> dict:
    """Suggest pre and post-workout meals tailored to workout type, duration, and dietary preferences.
    Returns dict with pre[], post[], rationale. Each meal has name, calories, protein_g, carbs_g, fat_g, notes.
    """
    try:
        prefs = ", ".join(dietary_prefs) if dietary_prefs else "none"
        prompt = f"""
You are a sports nutritionist. Propose 2 pre-workout and 2 post-workout meal options.

Workout: {workout_type}, Duration: {duration_min} min
Dietary preferences: {prefs}

Guidelines:
- Pre: focus carbs + some protein, light fat; easy to digest, 60–90 min before
- Post: prioritize protein 25–40g + carbs 0.8–1.2 g/kg
- Keep options simple and common foods; include calories and macros

Return JSON with pre[], post[], rationale (no extra text).
"""
        response = llm.invoke([
            SystemMessage(content="You return JSON only."),
            HumanMessage(content=prompt)
        ])
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        return json.loads(content)
    except Exception:
        # Fallback simple suggestions
        pre = [
            {"name": "Banana + Greek yogurt", "calories": 250, "protein_g": 15, "carbs_g": 38, "fat_g": 4, "notes": "Easy digesting pre-workout"},
            {"name": "Toast with jam + whey shake", "calories": 300, "protein_g": 20, "carbs_g": 45, "fat_g": 4}
        ]
        post = [
            {"name": "Chicken rice bowl", "calories": 600, "protein_g": 40, "carbs_g": 80, "fat_g": 12},
            {"name": "Tofu stir-fry + noodles", "calories": 550, "protein_g": 35, "carbs_g": 75, "fat_g": 14}
        ]
        return {"pre": pre, "post": post, "rationale": "Fallback balanced options."}


@tool
def search_reddit_race_insights(race_name: str, location: Optional[str], goal_time_seconds: Optional[int]) -> dict:
    """
    Search Reddit for race insights from runners with similar goal times (±5 minutes).
    Returns structured insights including course tips, weather patterns, pacing strategies, and common mistakes.
    
    Args:
        race_name: Name of the race (e.g., "Chicago Marathon")
        location: Location of the race (e.g., "Chicago, IL")
        goal_time_seconds: Goal finish time in seconds (e.g., 10800 for 3:00:00)
    
    Returns:
        Dict with summary, course_tips, weather_patterns, pacing_strategies, common_mistakes, source_count
    """
    if not reddit_client.is_configured():
        return {
            "summary": "Reddit API not configured. Please set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in environment variables.",
            "course_tips": [],
            "weather_patterns": [],
            "pacing_strategies": [],
            "common_mistakes": [],
            "source_count": 0,
            "subreddits_searched": []
        }
    
    try:
        # Check cache first
        cache_key = f"reddit_{race_name}_{location}_{goal_time_seconds}"
        if cache_key in _reddit_cache:
            cached_time, cached_data = _reddit_cache[cache_key]
            if (datetime.now().timestamp() - cached_time) < REDDIT_CACHE_MAX_AGE:
                return cached_data
        
        # Search Reddit
        posts = reddit_client.search_race_discussions(
            race_name=race_name,
            location=location,
            goal_time_seconds=goal_time_seconds,
            tolerance_minutes=5
        )
        
        if not posts:
            return {
                "summary": f"No Reddit discussions found for {race_name} with similar goal times.",
                "course_tips": [],
                "weather_patterns": [],
                "pacing_strategies": [],
                "common_mistakes": [],
                "source_count": 0,
                "subreddits_searched": []
            }
        
        # Extract raw data
        raw_data = reddit_client.extract_insights(posts)
        
        # Use LLM to structure the insights
        prompt = f"""Analyze the following Reddit discussions about {race_name} ({location}) and extract structured insights.
        
Goal time: {goal_time_seconds // 3600}:{(goal_time_seconds % 3600) // 60:02d}:{goal_time_seconds % 60:02d}

Reddit discussions:
{raw_data.get('raw_text', '')[:4000]}

Extract and categorize the following:
1. Course tips (elevation, turns, aid stations, course conditions)
2. Weather patterns (typical conditions, what to expect)
3. Pacing strategies (how runners with similar times paced the race)
4. Common mistakes (what to avoid)

Return JSON with this structure:
{{
    "summary": "Brief summary of findings",
    "course_tips": ["tip1", "tip2", ...],
    "weather_patterns": ["pattern1", "pattern2", ...],
    "pacing_strategies": ["strategy1", "strategy2", ...],
    "common_mistakes": ["mistake1", "mistake2", ...]
}}

Return only valid JSON, no markdown formatting."""
        
        try:
            response = llm.invoke([
                SystemMessage(content="You are a race strategy analyst. Return only valid JSON."),
                HumanMessage(content=prompt)
            ])
            content = response.content.strip()
            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            content = content.strip()
            
            insights = json.loads(content)
            
            # Add metadata
            insights["source_count"] = raw_data.get("source_count", 0)
            insights["subreddits_searched"] = raw_data.get("subreddits_searched", [])
            
            # Cache the result
            _reddit_cache[cache_key] = (datetime.now().timestamp(), insights)
            
            return insights
        except Exception as e:
            print(f"⚠️  Error parsing Reddit insights: {e}")
            # Return basic summary
            return {
                "summary": f"Found {raw_data.get('source_count', 0)} Reddit discussions about {race_name}, but unable to extract structured insights.",
                "course_tips": [],
                "weather_patterns": [],
                "pacing_strategies": [],
                "common_mistakes": [],
                "source_count": raw_data.get("source_count", 0),
                "subreddits_searched": raw_data.get("subreddits_searched", [])
            }
    except Exception as e:
        print(f"⚠️  Error fetching Reddit insights: {e}")
        return {
            "summary": f"Error fetching Reddit insights: {str(e)}",
            "course_tips": [],
            "weather_patterns": [],
            "pacing_strategies": [],
            "common_mistakes": [],
            "source_count": 0,
            "subreddits_searched": []
        }


@tool
def fetch_influencer_content(handles_or_urls: List[str], tags: Optional[List[str]] = None) -> List[dict]:
    """Fetch or summarize influencer content from provided handles/URLs. If no API keys, generate short summaries via LLM.
    Returns list of {source, title, url, summary}.
    """
    try:
        # No external API keys in this project; summarize inputs
        items = []
        for src in handles_or_urls:
            prompt = f"Summarize why this source is relevant to training or recovery in 2 sentences: {src}"
            res = llm.invoke([HumanMessage(content=prompt)])
            items.append({"source": src, "title": "Recommended source", "url": src if src.startswith("http") else None, "summary": res.content[:200]})
        return items
    except Exception:
        return [{"source": s, "title": "Source", "url": s if s.startswith("http") else None, "summary": "User-provided source."} for s in handles_or_urls]


def search_youtube_videos(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Search YouTube for workout videos using Data API v3.
    Returns list of {video_id, title, description, thumbnail_url, channel_title, duration, view_count, url}.
    """
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        return []
    
    try:
        # Build search query
        search_url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": max_results,
            "key": api_key,
            "order": "relevance"
        }
        
        with httpx.Client(timeout=10.0) as client:
            response = client.get(search_url, params=params)
            response.raise_for_status()
            data = response.json()
        
        video_ids = [item["id"]["videoId"] for item in data.get("items", [])]
        if not video_ids:
            return []
        
        # Get detailed info (duration, view count)
        details_url = "https://www.googleapis.com/youtube/v3/videos"
        details_params = {
            "part": "contentDetails,statistics,snippet",
            "id": ",".join(video_ids),
            "key": api_key
        }
        
        with httpx.Client(timeout=10.0) as client:
            details_response = client.get(details_url, params=details_params)
            details_response.raise_for_status()
            details_data = details_response.json()
        
        videos = []
        for item in details_data.get("items", []):
            # Parse duration (ISO 8601 format like PT45M30S)
            duration_str = item.get("contentDetails", {}).get("duration", "PT0M")
            duration_min = 0
            if "H" in duration_str:
                hours = int(duration_str.split("H")[0].replace("PT", ""))
                duration_min += hours * 60
            if "M" in duration_str:
                minutes_part = duration_str.split("M")[0]
                if "H" in minutes_part:
                    minutes = int(minutes_part.split("H")[1])
                else:
                    minutes = int(minutes_part.replace("PT", ""))
                duration_min += minutes
            
            videos.append({
                "video_id": item["id"],
                "title": item["snippet"]["title"],
                "description": item["snippet"]["description"][:500],  # First 500 chars
                "thumbnail_url": item["snippet"]["thumbnails"].get("medium", {}).get("url", ""),
                "channel_title": item["snippet"]["channelTitle"],
                "duration_min": duration_min,
                "view_count": int(item.get("statistics", {}).get("viewCount", 0)),
                "url": f"https://www.youtube.com/watch?v={item['id']}"
            })
        
        return videos
    except Exception as e:
        print(f"YouTube search error: {e}")
        return []


def extract_workout_from_description(description: str, title: str) -> Optional[Dict[str, Any]]:
    """Use LLM to extract structured workout plan from YouTube video description/title.
    Returns dict with blocks/exercises if successful, None otherwise.
    """
    try:
        prompt = f"""Extract a structured workout plan from this YouTube video information.

Title: {title}
Description: {description[:1000]}

Return ONLY valid JSON with this structure (or null if not a workout video):
{{
  "title": "extracted workout title",
  "total_duration_min": <int>,
  "blocks": [
    {{
      "name": "Warm-up",
      "duration_min": <int>,
      "instructions": "brief description",
      "exercises": [{{"name": "...", "sets": <int>, "reps": <int>, "tempo": "...", "rest_sec": <int>, "rpe": <int>, "cues": "..."}}]
    }},
    {{
      "name": "Main Set",
      "duration_min": <int>,
      "instructions": "brief description",
      "exercises": [...]
    }},
    {{
      "name": "Cool-down",
      "duration_min": <int>,
      "instructions": "brief description",
      "exercises": [...]
    }}
  ]
}}

If this is not a structured workout video, return null."""
        
        response = llm.invoke([
            SystemMessage(content="You are a workout extraction expert. Return only valid JSON."),
            HumanMessage(content=prompt)
        ])
        
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        
        plan = json.loads(content)
        if plan and isinstance(plan, dict) and "blocks" in plan:
            return plan
        return None
    except Exception:
        return None

# ============================================================================
# RACE STRATEGY STATE (LangGraph State)
# ============================================================================

class RaceStrategyState(TypedDict):
    """State for race strategy analysis workflow"""
    messages: Annotated[List[BaseMessage], operator.add]
    race_strategy_request: Dict[str, Any]
    activity_analysis: Optional[str]
    recovery_analysis: Optional[str]
    final_insights: Optional[str]
    pacing_strategy: Optional[str]  # Agent-generated pacing strategy recommendations
    readiness_score: Optional[int]
    correlations: Optional[List[Dict[str, Any]]]
    tool_calls: Annotated[List[Dict[str, Any]], operator.add]
    # Coach Mode additions
    suggested_workout_plan: Optional[Dict[str, Any]]
    suggested_meals_pre: Optional[List[Dict[str, Any]]]
    suggested_meals_post: Optional[List[Dict[str, Any]]]
    influencer_refs: Annotated[List[Dict[str, Any]], operator.add]


# ============================================================================
# MULTI-AGENT SYSTEM
# ============================================================================

def training_progress_agent(state: RaceStrategyState) -> RaceStrategyState:
    """
    Training Progress Agent - Analyzes workouts and performance trends.
    Determines if user is on track for their race goals.
    """
    req = state["race_strategy_request"]
    workouts = req.get("workouts", [])
    
    prompt_t = """You are a race strategy coach analyzing training progress.

Analyze the workout data and provide insights on:
- Training progress toward race goals
- Performance trends (are they improving?)
- Training volume and consistency
- Pace analysis relative to goal race pace
- Whether the athlete is on track for their race

{race_context}

IMPORTANT: You have access to detailed workout data below. Use this data directly in your analysis. 
You can also use the analyze_performance_trends tool for statistical trend analysis.

WORKOUT DATA SUMMARY:
- Total workouts: {workout_count}
- Date range: {date_range}
- Activity types: {activity_types}

RECENT WORKOUTS WITH PACES (Use these specific workouts in your analysis):
{recent_workouts_summary}

KEY METRICS (Calculated from actual workout data):
{key_metrics}

{pace_comparison}

Analyze the workout data above directly. Reference specific workouts, paces, and distances in your response. 
Do not say data is missing - you have access to the workout details listed above.
"""
    
    # Prepare workout summary
    workout_count = len(workouts)
    activity_types = list(set([w.get('activity_type', 'unknown') for w in workouts]))
    dates = [w.get('date') for w in workouts if w.get('date')]
    date_range = f"{min(dates)} to {max(dates)}" if dates else "No dates"
    
    # Prepare recent workouts with paces (last 10 workouts, most recent first)
    running_workouts = [w for w in workouts if w.get('activity_type') == 'running' and w.get('date')]
    running_workouts.sort(key=lambda x: x.get('date', ''), reverse=True)
    recent_workouts = running_workouts[:10]
    
    recent_workouts_summary = ""
    if recent_workouts:
        workout_lines = []
        for w in recent_workouts:
            date_str = w.get('date', 'Unknown date')
            distance_km = w.get('distance_km')
            distance_mi = distance_km / 1.60934 if distance_km else None
            pace_km = w.get('avg_pace_min_per_km')
            pace_mi = pace_km * 1.60934 if pace_km else None
            duration = w.get('duration_min')
            hr = w.get('avg_hr_bpm')
            
            # Format pace in MM:SS
            pace_str = "N/A"
            if pace_mi:
                minutes = int(pace_mi)
                seconds = int((pace_mi % 1) * 60)
                pace_str = f"{minutes}:{seconds:02d}/mi"
            
            distance_str = f"{distance_mi:.1f} mi" if distance_mi else "N/A"
            duration_str = f"{int(duration)} min" if duration else "N/A"
            hr_str = f"{int(hr)} bpm" if hr else "N/A"
            
            workout_lines.append(f"  • {date_str}: {distance_str} @ {pace_str} ({duration_str}, HR: {hr_str})")
        
        recent_workouts_summary = "\n".join(workout_lines)
    else:
        recent_workouts_summary = "  No recent running workouts with pace data available."
    
    # Calculate key metrics
    paces_mi = []
    distances_mi = []
    for w in running_workouts:
        pace_km = w.get('avg_pace_min_per_km')
        if pace_km:
            pace_mi = pace_km * 1.60934
            paces_mi.append(pace_mi)
        distance_km = w.get('distance_km')
        if distance_km:
            distances_mi.append(distance_km / 1.60934)
    
    key_metrics = ""
    if paces_mi:
        avg_pace = sum(paces_mi) / len(paces_mi)
        best_pace = min(paces_mi)
        worst_pace = max(paces_mi)
        avg_min = int(avg_pace)
        avg_sec = int((avg_pace % 1) * 60)
        best_min = int(best_pace)
        best_sec = int((best_pace % 1) * 60)
        worst_min = int(worst_pace)
        worst_sec = int((worst_pace % 1) * 60)
        
        avg_distance = sum(distances_mi) / len(distances_mi) if distances_mi else 0
        longest_run = max(distances_mi) if distances_mi else 0
        
        key_metrics = f"""- Average Pace: {avg_min}:{avg_sec:02d}/mi (from {len(paces_mi)} workouts)
- Best Pace: {best_min}:{best_sec:02d}/mi
- Slowest Pace: {worst_min}:{worst_sec:02d}/mi
- Average Distance: {avg_distance:.1f} mi
- Longest Run: {longest_run:.1f} mi"""
    else:
        key_metrics = "- No pace data available for analysis"
    
    # Prepare race context and pace comparison
    race_goals = req.get("race_goals")
    race_context = ""
    pace_comparison = ""
    if race_goals:
        race_name = race_goals.get("race_name", "your race")
        goal_pace = race_goals.get("goal_pace_min_mi")
        distance = race_goals.get("distance_mi")
        race_date = race_goals.get("race_date")
        elevation = race_goals.get("course_elevation_gain_ft")
        
        pace_str = ""
        if goal_pace:
            minutes = int(goal_pace)
            seconds = int((goal_pace % 1) * 60)
            pace_str = f"{goal_pace:.2f} min/mile ({minutes}:{seconds:02d} per mile)"
        else:
            pace_str = "Not set"
        
        distance_str = f"{distance} miles" if distance else "Not set"
        date_str = str(race_date) if race_date else "Not set"
        elevation_str = f"{elevation:.0f} ft total" if elevation else "Not available"
        
        race_context = f"""
RACE CONTEXT:
- Race: {race_name}
- Goal Pace: {pace_str}
- Distance: {distance_str}
- Race Date: {date_str}
- Course Elevation: {elevation_str}
"""
        
        # Add pace comparison if we have both goal pace and training paces
        if goal_pace and paces_mi:
            avg_training_pace = sum(paces_mi) / len(paces_mi)
            pace_gap = avg_training_pace - goal_pace
            pace_gap_percent = (pace_gap / goal_pace) * 100
            
            gap_min = int(abs(pace_gap))
            gap_sec = int((abs(pace_gap) % 1) * 60)
            
            if pace_gap > 0:
                status = "SLOWER than goal"
                recommendation = "Need to improve pace to meet goal"
            elif pace_gap < -0.1:  # More than 6 seconds faster
                status = "FASTER than goal"
                recommendation = "On track or ahead of goal pace"
            else:
                status = "ON TARGET"
                recommendation = "Training pace aligns with goal"
            
            pace_comparison = f"""
PACE COMPARISON:
- Goal Race Pace: {int(goal_pace)}:{int((goal_pace % 1) * 60):02d}/mi
- Average Training Pace: {int(avg_training_pace)}:{int((avg_training_pace % 1) * 60):02d}/mi
- Gap: {gap_min}:{gap_sec:02d}/mi ({abs(pace_gap_percent):.1f}%) - {status}
- Assessment: {recommendation}

Your task: Compare the athlete's current training pace and fitness to their goal race pace. 
Determine if they are on track to achieve their goal. Be specific about pace gaps and what needs to improve.
"""
        else:
            pace_comparison = "\nYour task: Compare the athlete's current training pace and fitness to their goal race pace. Determine if they are on track to achieve their goal.\n"
    else:
        race_context = "\nNote: No race goals provided. Analyze training progress generally without specific race comparison.\n"
        pace_comparison = ""
    
    vars_ = {
        "workout_count": workout_count,
        "date_range": date_range,
        "activity_types": ", ".join(activity_types),
        "race_context": race_context,
        "recent_workouts_summary": recent_workouts_summary,
        "key_metrics": key_metrics,
        "pace_comparison": pace_comparison
    }
    
    messages = [SystemMessage(content=prompt_t.format(**vars_))]
    tools = [analyze_performance_trends]
    agent = llm.bind_tools(tools)
    
    # Pre-compute trend analysis to ensure data is available
    trend_analysis = ""
    if workouts and len([w for w in workouts if w.get('avg_pace_min_per_km')]) > 0:
        try:
            trend_result = analyze_performance_trends.invoke({"workouts": workouts, "metric": "pace"})
            if trend_result.get("trend") not in ["insufficient_data", "no_data"]:
                current_pace_km = trend_result.get("current_value", 0)
                current_pace_mi = current_pace_km * 1.60934 if current_pace_km else 0
                improvement = trend_result.get("improvement_percentage", 0)
                trend_direction = trend_result.get("trend", "unknown")
                
                pace_min = int(current_pace_mi) if current_pace_mi else 0
                pace_sec = int((current_pace_mi % 1) * 60) if current_pace_mi else 0
                
                trend_analysis = f"""
PRE-COMPUTED TREND ANALYSIS:
- Current average pace: {pace_min}:{pace_sec:02d}/mi ({current_pace_km:.2f} min/km)
- Trend: {trend_direction} ({improvement:+.1f}% change)
- Data points: {trend_result.get('data_points', 0)} workouts analyzed
- Date range: {trend_result.get('date_range', 'N/A')}

Use this trend data in your analysis. The athlete's current pace is {pace_min}:{pace_sec:02d}/mi.
"""
                messages.append(SystemMessage(content=trend_analysis))
        except Exception as e:
            pass  # Continue even if pre-computation fails
    
    calls: List[Dict[str, Any]] = []
    
    # Agent execution with Arize AX observability
    with using_attributes(
        tags=["activity", "performance_analysis"],
        session_id=req.get("user_id", "default"),
        user_id=req.get("user_id", "default"),
        metadata={
            "agent_name": "training_progress_agent",
            "agent_type": "activity",
            "workout_count": workout_count,
            "activity_types": activity_types,
            "langgraph_node_name": "training_progress_node"
        }
    ):
        if _TRACING:
            current_span = trace.get_current_span()
            if current_span:
                # OpenInference semantic attributes
                current_span.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.AGENT.value)
                current_span.set_attribute("agent.name", "training_progress_agent")
                current_span.set_attribute("langgraph.node_name", "training_progress_node")
                current_span.set_attribute("langgraph.workflow_name", "race_strategy_analysis")
                current_span.set_attribute("agent.type", "activity")
                current_span.set_attribute("agent.role", "performance_analyzer")
                current_span.set_attribute("data.workout_count", workout_count)
                current_span.set_attribute("data.activity_types", activity_types)
                current_span.set_attribute(SpanAttributes.INPUT_VALUE, f"Analyzing {workout_count} workouts")
        
        with using_prompt_template(template=prompt_t, variables=vars_, version="v1.0"):
            try:
                res = agent.invoke(messages)
                if _TRACING and trace.get_current_span():
                    trace.get_current_span().set_attribute(SpanAttributes.OUTPUT_VALUE, res.content[:200])
                    trace.get_current_span().set_status(Status(StatusCode.OK))
            except Exception as e:
                if _TRACING and trace.get_current_span():
                    trace.get_current_span().record_exception(e)
                    trace.get_current_span().set_status(Status(StatusCode.ERROR))
                raise
    
    # Execute tools if called
    if getattr(res, "tool_calls", None):
        # Create modified tool_calls with workouts injected for analyze_performance_trends
        modified_tool_calls = []
        for c in res.tool_calls:
            # Handle both dict and object formats for tool_calls
            if isinstance(c, dict):
                tool_name = c.get("name", "")
                tool_args = dict(c.get("args", {}))
                tool_id = c.get("id") if "id" in c else None
            else:
                # Handle object format (e.g., ToolCall objects)
                tool_name = getattr(c, "name", "")
                args_val = getattr(c, "args", None)
                if args_val is None:
                    tool_args = {}
                elif isinstance(args_val, dict):
                    tool_args = dict(args_val)
                else:
                    # Try to convert to dict if it's some other type
                    tool_args = dict(args_val) if hasattr(args_val, "__iter__") and not isinstance(args_val, str) else {}
                tool_id = getattr(c, "id", None)
            
            calls.append({"agent": "activity", "tool": tool_name, "args": tool_args.copy()})
            
            # Ensure tool is called with full workout data if it's analyze_performance_trends
            if tool_name == "analyze_performance_trends":
                # Always pass the full workout data to the tool
                if "workouts" not in tool_args or not tool_args.get("workouts"):
                    tool_args["workouts"] = workouts
            
            tool_call_dict = {"name": tool_name, "args": tool_args}
            if tool_id:
                tool_call_dict["id"] = tool_id
            modified_tool_calls.append(tool_call_dict)
        
        # Create a new AIMessage with modified tool_calls
        modified_res = AIMessage(
            content=res.content,
            tool_calls=modified_tool_calls,
            id=getattr(res, "id", None)
        )
        
        tool_node = ToolNode(tools)
        try:
            tr = tool_node.invoke({"messages": [modified_res]})
            messages.append(res)  # Keep original message for conversation history
            messages.extend(tr["messages"])
        except Exception as e:
            # Log error but continue - tool failure shouldn't break the agent
            if _TRACING and trace.get_current_span():
                trace.get_current_span().record_exception(e)
            # Add error message to conversation
            error_msg = SystemMessage(content=f"Tool execution error: {str(e)}. Continuing without tool results.")
            messages.append(res)
            messages.append(error_msg)
        
        synthesis_prompt = """Based on the analysis above and the workout data provided, provide a comprehensive activity summary with actionable recommendations. 
        
IMPORTANT: Reference the specific workouts, paces, and distances from the workout data provided earlier. 
Do not say data is missing - use the actual workout details (dates, distances, paces) that were provided in the prompt.
Be specific: mention actual dates, distances, and paces from the workouts listed above."""
        messages.append(SystemMessage(content=synthesis_prompt))
        
        final_res = llm.invoke(messages)
        out = final_res.content
    else:
        # Even without tool calls, we have workout data in the prompt
        # Add a reminder to use the data
        reminder = HumanMessage(content="Remember to analyze the workout data (dates, distances, paces) that was provided in the initial prompt. Reference specific workouts in your analysis. Do not say data is missing.")
        messages.append(reminder)
        final_res = llm.invoke(messages)
        out = final_res.content
    
    return {
        "messages": [SystemMessage(content=out)],
        "activity_analysis": out,
        "tool_calls": calls
    }


def recovery_agent(state: RaceStrategyState) -> RaceStrategyState:
    """
    Recovery Agent - Analyzes sleep, HRV, and calculates readiness score.
    Determines recovery status for race preparation.
    """
    req = state["race_strategy_request"]
    recovery_data = req.get("recovery", [])
    workouts = req.get("workouts", [])
    
    prompt_t = """You are a recovery and sleep analysis expert.

Analyze the recovery metrics and calculate today's readiness score:
- Sleep quality and duration patterns
- Heart Rate Variability (HRV) trends
- Resting Heart Rate patterns
- Signs of overtraining or good recovery
- Recovery recommendations

Use the calculate_readiness_score tool to assess today's readiness.

Recovery data summary:
- Data points: {recovery_count}
- Recent sleep average: {sleep_avg}h
- Recent HRV average: {hrv_avg}ms
"""
    
    # Calculate averages
    recovery_count = len(recovery_data)
    sleep_values = [r.get('sleep_hours') for r in recovery_data if r.get('sleep_hours')]
    hrv_values = [r.get('hrv_ms') for r in recovery_data if r.get('hrv_ms')]
    
    sleep_avg = round(sum(sleep_values) / len(sleep_values), 1) if sleep_values else 0
    hrv_avg = round(sum(hrv_values) / len(hrv_values)) if hrv_values else 0
    
    vars_ = {
        "recovery_count": recovery_count,
        "sleep_avg": sleep_avg,
        "hrv_avg": hrv_avg
    }
    
    messages = [SystemMessage(content=prompt_t.format(**vars_))]
    tools = [calculate_readiness_score]
    agent = llm.bind_tools(tools)
    
    calls: List[Dict[str, Any]] = []
    
    with using_attributes(
        tags=["recovery", "readiness"],
        session_id=req.get("user_id", "default"),
        user_id=req.get("user_id", "default"),
        metadata={
            "agent_name": "recovery_agent",
            "agent_type": "recovery",
            "recovery_count": recovery_count,
            "sleep_avg": sleep_avg,
            "hrv_avg": hrv_avg
        }
    ):
        if _TRACING:
            current_span = trace.get_current_span()
            if current_span:
                current_span.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.AGENT.value)
                current_span.set_attribute("agent.name", "recovery_agent")
                current_span.set_attribute("agent.type", "recovery")
                current_span.set_attribute("agent.role", "readiness_calculator")
                current_span.set_attribute("langgraph.node_name", "recovery_node")
                current_span.set_attribute("langgraph.workflow_name", "race_strategy_analysis")
                current_span.set_attribute("data.recovery_count", recovery_count)
                current_span.set_attribute("data.sleep_avg", sleep_avg)
                current_span.set_attribute("data.hrv_avg", hrv_avg)
                current_span.set_attribute(SpanAttributes.INPUT_VALUE, f"Assessing {recovery_count} recovery data points")
        
        with using_prompt_template(template=prompt_t, variables=vars_, version="v1.0"):
            try:
                res = agent.invoke(messages)
                if _TRACING and trace.get_current_span():
                    trace.get_current_span().set_attribute(SpanAttributes.OUTPUT_VALUE, res.content[:200])
                    trace.get_current_span().set_status(Status(StatusCode.OK))
            except Exception as e:
                if _TRACING and trace.get_current_span():
                    trace.get_current_span().record_exception(e)
                    trace.get_current_span().set_status(Status(StatusCode.ERROR))
                raise
    
    if getattr(res, "tool_calls", None):
        for c in res.tool_calls:
            calls.append({"agent": "recovery", "tool": c["name"], "args": c.get("args", {})})
        
        tool_node = ToolNode(tools)
        tr = tool_node.invoke({"messages": [res]})
        
        messages.append(res)
        messages.extend(tr["messages"])
        
        synthesis_prompt = "Provide a recovery summary with specific recommendations for today."
        messages.append(SystemMessage(content=synthesis_prompt))
        
        final_res = llm.invoke(messages)
        out = final_res.content
    else:
        out = res.content
    
    # Extract readiness score from tool calls
    readiness_score = 7  # Default
    for call in calls:
        if call["tool"] == "calculate_readiness_score":
            # Tool was called, result should be in messages
            pass
    
    return {
        "messages": [SystemMessage(content=out)],
        "recovery_analysis": out,
        "readiness_score": readiness_score,
        "tool_calls": calls
    }


def coach_workout_agent(state: RaceStrategyState) -> RaceStrategyState:
    """
    Coach Workout Agent - Generates suggested workout plan from natural language intent
    """
    req = state["race_strategy_request"]
    coach_req = req.get("coach_request", {})
    intent = coach_req.get("request", "45 min full-body strength")
    equipment = coach_req.get("equipment", [])
    focus = coach_req.get("focus")
    duration = coach_req.get("duration_min")

    tools = [generate_workout_plan]
    agent = llm.bind_tools(tools)
    calls: List[Dict[str, Any]] = []

    prompt = f"Create a structured plan for: {intent}."
    with using_attributes(tags=["coach","workout"], metadata={"agent_name":"coach_workout_agent"}):
        res = agent.invoke([HumanMessage(content=prompt)])

    if getattr(res, "tool_calls", None):
        for c in res.tool_calls:
            calls.append({"agent":"coach_workout","tool":c["name"],"args":c.get("args",{})})
        tool_node = ToolNode(tools)
        tr = tool_node.invoke({"messages":[res]})
        messages = [res] + tr["messages"]
        final = llm.invoke(messages)
        out_text = final.content
    else:
        # Direct tool invocation fallback
        plan = generate_workout_plan.invoke({
            "intent": intent,
            "equipment": equipment,
            "focus": focus,
            "duration_min": duration
        })
        out_text = json.dumps(plan)

    # Try to parse plan from last tool output if available
    try:
        plan = json.loads(out_text)
    except Exception:
        plan = {
            "title": "Suggested Workout",
            "total_duration_min": duration or 45,
            "focus": focus,
            "equipment": equipment,
            "blocks": [],
            "rationale": out_text[:200]
        }

    return {
        "messages": [SystemMessage(content="coach_workout_plan_ready")],
        "suggested_workout_plan": plan,
        "tool_calls": calls
    }


def coach_meal_agent(state: RaceStrategyState) -> RaceStrategyState:
    """
    Coach Meal Agent - Suggests pre/post-workout meals based on context and prefs
    """
    req = state["race_strategy_request"]
    coach_req = req.get("coach_request", {})
    workout_type = coach_req.get("workout_type", "strength")
    duration = coach_req.get("duration_min", 45)
    dietary_prefs = coach_req.get("dietary_prefs", [])

    tools = [suggest_meals]
    agent = llm.bind_tools(tools)
    calls: List[Dict[str, Any]] = []

    prompt = f"Suggest pre and post-workout meals for a {duration} min {workout_type} session."
    with using_attributes(tags=["coach","meals"], metadata={"agent_name":"coach_meal_agent"}):
        res = agent.invoke([HumanMessage(content=prompt)])

    suggestions = suggest_meals.invoke({
        "workout_type": workout_type,
        "duration_min": duration,
        "dietary_prefs": dietary_prefs
    })

    return {
        "messages": [SystemMessage(content="coach_meals_ready")],
        "suggested_meals_pre": suggestions.get("pre", []),
        "suggested_meals_post": suggestions.get("post", []),
        "tool_calls": calls
    }

def race_strategy_agent(state: RaceStrategyState) -> RaceStrategyState:
    """
    Race Strategy Agent - Synthesizes all analyses and generates race strategy.
    Creates personalized pacing plans and race day recommendations.
    """
    req = state["race_strategy_request"]
    
    prompt_t = """You are a race strategy coach synthesizing training analysis.

Combine all analyses to provide comprehensive race strategy:

Activity Analysis:
{activity_analysis}

Recovery Analysis:
{recovery_analysis}

{race_context}

{workout_context}

Create a unified race strategy summary with:
1. Overall assessment (including race readiness)
2. Key insights and patterns
3. Specific actionable recommendations for race preparation
4. Correlation findings (use detect_correlations tool if enough data)
5. What to focus on for improvement before race day
6. **Pacing Strategy Recommendations**: Provide specific guidance on which miles/sections to push harder, where to conserve energy, and overall pacing approach. Format as: "Miles X-Y: [strategy]" or "Early miles: [strategy]", "Middle miles: [strategy]", "Final miles: [strategy]"

{reddit_context}

Reference specific workouts and paces when making recommendations. If Reddit insights are available, incorporate them into your analysis and recommendations.
"""
    
    # Prepare race context and workout context for synthesis
    race_goals = req.get("race_goals")
    workouts = req.get("workouts", [])
    
    race_context = ""
    if race_goals:
        race_name = race_goals.get("race_name", "the race")
        goal_pace = race_goals.get("goal_pace_min_mi")
        distance = race_goals.get("distance_mi")
        race_date = race_goals.get("race_date")
        elevation = race_goals.get("course_elevation_gain_ft")
        location = race_goals.get("location")
        
        pace_str = ""
        if goal_pace:
            minutes = int(goal_pace)
            seconds = int((goal_pace % 1) * 60)
            pace_str = f"{goal_pace:.2f} min/mile ({minutes}:{seconds:02d} per mile)"
        else:
            pace_str = "Not set"
        
        distance_str = f"{distance} miles" if distance else "Not set"
        date_str = str(race_date) if race_date else "Not set"
        location_str = location if location else "Not set"
        
        elevation_str = ""
        if elevation and distance:
            elevation_str = f"{elevation:.0f} ft total ({elevation/distance:.0f} ft/mile average)"
        elif elevation:
            elevation_str = f"{elevation:.0f} ft total"
        else:
            elevation_str = "Not available"
        
        race_context = f"""
RACE CONTEXT FOR STRATEGY:
- Race: {race_name}
- Goal Pace: {pace_str}
- Distance: {distance_str}
- Race Date: {date_str}
- Location: {location_str}
- Course Elevation: {elevation_str}

Provide race-specific recommendations considering:
- Course difficulty (elevation profile)
- Time until race
- Current fitness vs goal pace
- Race day strategy adjustments
"""
    else:
        race_context = "\nNote: No race goals provided. Provide general training recommendations.\n"
    
    # Prepare workout context for synthesis
    running_workouts = [w for w in workouts if w.get('activity_type') == 'running' and w.get('date')]
    # Prepare detailed workout context (same level of detail as training progress agent)
    workout_context = ""
    if running_workouts:
        # Get recent workouts with detailed information (last 10, same as training progress agent)
        running_workouts.sort(key=lambda x: x.get('date', ''), reverse=True)
        recent_workouts = running_workouts[:10]  # Match training progress agent (10 workouts)
        
        workout_lines = []
        for w in recent_workouts:
            date_str = w.get('date', 'Unknown date')
            distance_km = w.get('distance_km')
            distance_mi = distance_km / 1.60934 if distance_km else None
            pace_km = w.get('avg_pace_min_per_km')
            pace_mi = pace_km * 1.60934 if pace_km else None
            duration = w.get('duration_min')
            hr = w.get('avg_hr_bpm')
            workout_type = w.get('workout_type', 'run')  # Include workout type
            elevation_ft = w.get('elevation_gain_ft')
            
            # Format pace in MM:SS
            pace_str = "N/A"
            if pace_mi:
                minutes = int(pace_mi)
                seconds = int((pace_mi % 1) * 60)
                pace_str = f"{minutes}:{seconds:02d}/mi"
            
            distance_str = f"{distance_mi:.1f} mi" if distance_mi else "N/A"
            duration_str = f"{int(duration)} min" if duration else "N/A"
            hr_str = f"{int(hr)} bpm" if hr else "N/A"
            
            # Format workout type (capitalize, replace underscores)
            workout_type_str = workout_type.replace('_', ' ').title() if workout_type else 'Run'
            
            # Build workout line with all details
            workout_line = f"  • {date_str}: {distance_str} @ {pace_str} ({duration_str}, HR: {hr_str}, Type: {workout_type_str}"
            if elevation_ft:
                workout_line += f", Elevation: {elevation_ft:.0f}ft"
            workout_line += ")"
            workout_lines.append(workout_line)
        
        # Calculate comprehensive metrics (same as training progress agent)
        paces_mi = []
        distances_mi = []
        for w in running_workouts:
            pace_km = w.get('avg_pace_min_per_km')
            if pace_km:
                paces_mi.append(pace_km * 1.60934)
            distance_km = w.get('distance_km')
            if distance_km:
                distances_mi.append(distance_km / 1.60934)
        
        if paces_mi:
            avg_pace = sum(paces_mi) / len(paces_mi)
            best_pace = min(paces_mi)
            worst_pace = max(paces_mi)
            avg_min = int(avg_pace)
            avg_sec = int((avg_pace % 1) * 60)
            best_min = int(best_pace)
            best_sec = int((best_pace % 1) * 60)
            worst_min = int(worst_pace)
            worst_sec = int((worst_pace % 1) * 60)
            
            avg_distance = sum(distances_mi) / len(distances_mi) if distances_mi else 0
            longest_run = max(distances_mi) if distances_mi else 0
            
            # Calculate weekly volume
            from datetime import datetime, timedelta
            today = datetime.now().date()
            recent_30_days = [w for w in running_workouts if w.get('date') and (today - datetime.fromisoformat(w.get('date')).date()).days <= 30]
            weekly_volume = sum([(w.get('distance_km', 0) / 1.60934) for w in recent_30_days]) / 4.3 if recent_30_days else 0
            
            # Pace comparison with goal if available
            pace_comparison = ""
            if race_goals and race_goals.get('goal_pace_min_mi'):
                goal_pace = race_goals.get('goal_pace_min_mi')
                pace_diff = avg_pace - goal_pace
                pace_diff_pct = (pace_diff / goal_pace) * 100
                
                if abs(pace_diff) <= 0.1:
                    pace_status = "ON TARGET"
                elif pace_diff < 0:
                    pace_status = f"FASTER by {abs(pace_diff):.2f} min/mi ({abs(pace_diff_pct):.1f}%)"
                else:
                    pace_status = f"SLOWER by {pace_diff:.2f} min/mi ({pace_diff_pct:.1f}%)"
                
                pace_comparison = f"""
Pace Comparison vs Goal:
- Goal Pace: {int(goal_pace)}:{int((goal_pace % 1) * 60):02d}/mi
- Average Training Pace: {avg_min}:{avg_sec:02d}/mi
- Status: {pace_status}
"""
            
            workout_context = f"""
DETAILED TRAINING CONTEXT:
Recent workouts (last 10):
{chr(10).join(workout_lines)}

KEY METRICS (Calculated from actual workout data):
- Average Pace: {avg_min}:{avg_sec:02d}/mi (from {len(paces_mi)} workouts)
- Best Pace: {best_min}:{best_sec:02d}/mi
- Slowest Pace: {worst_min}:{worst_sec:02d}/mi
- Average Distance: {avg_distance:.1f} mi
- Longest Run: {longest_run:.1f} mi
- Weekly Volume (last 30 days): {weekly_volume:.1f} mi/week
{pace_comparison}

Use this detailed workout data directly in your race strategy analysis. Reference specific workouts, paces, distances, and workout types when making recommendations.
"""
        else:
            workout_context = f"""
DETAILED TRAINING CONTEXT:
Recent workouts:
{chr(10).join(workout_lines)}

Note: Limited pace data available for detailed analysis.
"""
    else:
        workout_context = "\nNote: Limited workout data available for context.\n"
    
    # Prepare Reddit context if race goals are available
    reddit_context = ""
    if race_goals and reddit_client.is_configured():
        race_name = race_goals.get("race_name")
        location = race_goals.get("location")
        goal_time_seconds = race_goals.get("goal_time_seconds")
        
        if race_name and goal_time_seconds:
            # Try to get cached Reddit insights or fetch them
            cache_key = f"reddit_{race_name}_{location}_{goal_time_seconds}"
            reddit_insights = None
            
            if cache_key in _reddit_cache:
                cached_time, cached_data = _reddit_cache[cache_key]
                if (datetime.now().timestamp() - cached_time) < REDDIT_CACHE_MAX_AGE:
                    reddit_insights = cached_data
            
            if reddit_insights:
                reddit_context = f"""
REDDIT INSIGHTS FROM RUNNERS WITH SIMILAR GOAL TIMES:
Summary: {reddit_insights.get('summary', 'No summary available')}

Course Tips:
{chr(10).join(f"  • {tip}" for tip in reddit_insights.get('course_tips', [])[:5])}

Weather Patterns:
{chr(10).join(f"  • {pattern}" for pattern in reddit_insights.get('weather_patterns', [])[:5])}

Pacing Strategies:
{chr(10).join(f"  • {strategy}" for strategy in reddit_insights.get('pacing_strategies', [])[:5])}

Common Mistakes:
{chr(10).join(f"  • {mistake}" for mistake in reddit_insights.get('common_mistakes', [])[:5])}

Source: {reddit_insights.get('source_count', 0)} Reddit discussions from r/{', r/'.join(reddit_insights.get('subreddits_searched', [])[:3])}

Use these insights to inform your race strategy recommendations.
"""
            else:
                reddit_context = "\nNote: Reddit insights tool is available. Use search_reddit_race_insights tool to gather insights from runners with similar goal times.\n"
    else:
        reddit_context = ""
    
    vars_ = {
        "activity_analysis": state.get("activity_analysis", "No activity data")[:500],
        "recovery_analysis": state.get("recovery_analysis", "No recovery data")[:500],
        "race_context": race_context,
        "workout_context": workout_context,
        "reddit_context": reddit_context
    }
    
    messages = [SystemMessage(content=prompt_t.format(**vars_))]
    # Skip correlations in lite mode for faster analysis
    # Add Reddit insights tool if race goals are provided
    tools = [detect_correlations] if not LITE_MODE else []
    race_goals = req.get("race_goals")
    if race_goals and reddit_client.is_configured():
        tools.append(search_reddit_race_insights)
    agent = llm.bind_tools(tools) if tools else llm
    
    calls: List[Dict[str, Any]] = []
    correlations_found = []
    
    with using_attributes(
        tags=["insights", "synthesis", "final"],
        session_id=req.get("user_id", "default"),
        user_id=req.get("user_id", "default"),
        metadata={
            "agent_name": "race_strategy_agent",
            "langgraph_node_name": "race_strategy_node",
            "agent_type": "insights",
            "has_activity": bool(state.get("activity_analysis")),
            "has_recovery": bool(state.get("recovery_analysis"))
        }
    ):
        if _TRACING:
            current_span = trace.get_current_span()
            if current_span:
                current_span.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.AGENT.value)
                current_span.set_attribute("agent.name", "race_strategy_agent")
                current_span.set_attribute("agent.type", "insights")
                current_span.set_attribute("agent.role", "synthesis")
                current_span.set_attribute("langgraph.node_name", "race_strategy_node")
                current_span.set_attribute("langgraph.workflow_name", "race_strategy_analysis")
                current_span.set_attribute("workflow.parallel_agents", 2)
                current_span.set_attribute("workflow.has_activity", bool(state.get("activity_analysis")))
                current_span.set_attribute("workflow.has_recovery", bool(state.get("recovery_analysis")))
                current_span.set_attribute(SpanAttributes.INPUT_VALUE, "Synthesizing multi-agent insights")
        
        with using_prompt_template(template=prompt_t, variables=vars_, version="v1.0"):
            try:
                res = agent.invoke(messages)
                if _TRACING and trace.get_current_span():
                    trace.get_current_span().set_attribute(SpanAttributes.OUTPUT_VALUE, res.content[:200])
                    trace.get_current_span().set_status(Status(StatusCode.OK))
            except Exception as e:
                if _TRACING and trace.get_current_span():
                    trace.get_current_span().record_exception(e)
                    trace.get_current_span().set_status(Status(StatusCode.ERROR))
                raise
    
    if getattr(res, "tool_calls", None) and tools:
        for c in res.tool_calls:
            calls.append({"agent": "insights", "tool": c["name"], "args": c.get("args", {})})
        
        tool_node = ToolNode(tools)
        tr = tool_node.invoke({"messages": [res]})
        
        messages.append(res)
        messages.extend(tr["messages"])
        
        synthesis_prompt = "Synthesize all findings into actionable insights."
        messages.append(SystemMessage(content=synthesis_prompt))
        
        final_res = llm.invoke(messages)
        out = final_res.content
    else:
        out = res.content
    
    # Extract pacing strategy from the response if present
    pacing_strategy = None
    if "pacing strategy" in out.lower() or "miles" in out.lower():
        # Try to extract pacing strategy section
        lines = out.split('\n')
        pacing_lines = []
        in_pacing_section = False
        for line in lines:
            if "pacing strategy" in line.lower() or "pacing recommendations" in line.lower():
                in_pacing_section = True
            if in_pacing_section:
                pacing_lines.append(line)
                # Stop at next major section (### header)
                if line.startswith('###') and len(pacing_lines) > 1:
                    break
        if pacing_lines:
            pacing_strategy = '\n'.join(pacing_lines)
    
    return {
        "messages": [SystemMessage(content=out)],
        "final_insights": out,
        "pacing_strategy": pacing_strategy,  # Agent-generated pacing strategy
        "correlations": correlations_found,
        "tool_calls": calls
    }


# ============================================================================
# TRAINING PLAN AGENTS
# ============================================================================

def training_plan_generator_agent(race: Race, workouts: List[Workout], db: Session, include_cross_training: bool = False, preferred_workout_days: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Training Plan Generator Agent - Creates initial full training plan from today to race day.
    Considers existing training plans for other races to avoid conflicts and factor in current training.
    
    Args:
        race: Race object with goals
        workouts: Recent workouts for fitness assessment
        db: Database session
        include_cross_training: Whether to include strength/cross-training days
        preferred_workout_days: List of preferred workout days (e.g., ["Monday", "Wednesday", "Friday"])
    
    Returns:
        Dict with full training plan structure
    """
    from datetime import datetime, timedelta
    import calendar
    import json
    
    today = datetime.now().date()
    days_until_race = (race.date - today).days
    
    if days_until_race <= 0:
        return {"error": "Race date has passed or is today"}
    
    # Check for existing training plans for other races
    existing_plans = db.query(TrainingPlan).filter(
        TrainingPlan.user_id == race.user_id,
        TrainingPlan.race_id != race.id
    ).all()
    
    existing_races_context = ""
    plan_start_date = today
    overlapping_races = []
    
    if existing_plans:
        for plan in existing_plans:
            existing_race = db.query(Race).filter(Race.id == plan.race_id).first()
            if existing_race:
                # Check if plans would overlap
                existing_race_date = existing_race.date
                days_between = (race.date - existing_race_date).days
                
                if abs(days_between) < 30:  # Races within 30 days
                    overlapping_races.append({
                        "name": existing_race.name,
                        "date": existing_race_date.isoformat(),
                        "days_between": days_between
                    })
                
                # If there's a race before this one, start plan after that race + recovery
                if existing_race_date < race.date:
                    recovery_period_end = existing_race_date + timedelta(days=7)  # 1 week recovery
                    if recovery_period_end > plan_start_date:
                        plan_start_date = recovery_period_end
        
        existing_races_context = f"""
EXISTING RACE TRAINING PLANS:
"""
        for plan in existing_plans:
            existing_race = db.query(Race).filter(Race.id == plan.race_id).first()
            if existing_race:
                plan_structure = json.loads(plan.plan_data) if plan.plan_data else {}
                weeks_count = len(plan_structure.get("weeks", []))
                existing_races_context += f"""
- {existing_race.name} ({existing_race.date}): {weeks_count} week plan, {existing_race.distance_mi} mi, goal pace {existing_race.goal_pace_min_mi:.2f} min/mi
"""
        
        if overlapping_races:
            existing_races_context += f"""
IMPORTANT: This race is close to other races. Consider:
- If this race is AFTER another race: Start training plan after previous race + 1 week recovery
- If this race is BEFORE another race: This plan should build fitness that will benefit the later race
- Ensure adequate recovery between races (minimum 1 week, ideally 2-3 weeks)
"""
    
    # Adjust days until race based on plan start date
    actual_days_until_race = (race.date - plan_start_date).days
    if actual_days_until_race < 7:
        return {"error": f"Not enough time between existing race training and this race. Need at least 7 days, have {actual_days_until_race} days."}
    
    # Assess current fitness from recent workouts
    recent_workouts = [w for w in workouts if w.type == "Run" and w.pace_min_mi and w.distance_mi]
    recent_workouts.sort(key=lambda x: x.date, reverse=True)
    
    fitness_assessment = ""
    if recent_workouts:
        avg_pace = sum([w.pace_min_mi for w in recent_workouts[:10] if w.pace_min_mi]) / len([w for w in recent_workouts[:10] if w.pace_min_mi])
        longest_run = max([w.distance_mi for w in recent_workouts if w.distance_mi])
        weekly_volume = sum([w.distance_mi for w in recent_workouts[:14] if w.distance_mi]) / 2  # Last 2 weeks
        
        fitness_assessment = f"""
CURRENT FITNESS ASSESSMENT:
- Average pace: {avg_pace:.2f} min/mi (from {len(recent_workouts[:10])} recent workouts)
- Longest recent run: {longest_run:.1f} mi
- Recent weekly volume: {weekly_volume:.1f} mi/week
- Goal race pace: {race.goal_pace_min_mi:.2f} min/mi
- Race distance: {race.distance_mi} mi
"""
    else:
        fitness_assessment = "\nNote: Limited workout history. Plan will be conservative.\n"
    
    # Build race context
    elevation_str = f"{race.course_elevation_gain_ft:.0f} ft total ({race.course_elevation_gain_ft / race.distance_mi:.0f} ft/mile average)" if race.course_elevation_gain_ft else "Not specified"
    race_context = f"""
RACE INFORMATION:
- Race: {race.name}
- Date: {race.date}
- Distance: {race.distance_mi} miles
- Goal Time: {race.goal_time_seconds // 3600}:{(race.goal_time_seconds % 3600) // 60:02d}:{race.goal_time_seconds % 60:02d}
- Goal Pace: {race.goal_pace_min_mi:.2f} min/mi ({int(race.goal_pace_min_mi)}:{int((race.goal_pace_min_mi % 1) * 60):02d} per mile)
- Days until race: {days_until_race}
- Course elevation: {elevation_str}
- Location: {race.location or "Not specified"}
"""
    
    # Determine training phases based on actual plan start date
    weeks_total = actual_days_until_race // 7
    taper_weeks = 2 if weeks_total >= 8 else 1 if weeks_total >= 4 else 0
    base_weeks = max(2, weeks_total // 3)
    build_weeks = weeks_total - base_weeks - taper_weeks
    
    # Build prompt for LLM
    prompt = f"""You are an expert running coach creating a personalized training plan.

{fitness_assessment}

{race_context}

{existing_races_context}

PLAN TIMING:
- Plan start date: {plan_start_date} (adjusted to account for existing race training)
- Race date: {race.date}
- Actual training days available: {actual_days_until_race} days ({weeks_total} weeks)
- Note: Plan starts on {plan_start_date} to allow recovery from previous race training

TRAINING PLAN REQUIREMENTS:
1. Create a full plan from {plan_start_date} to race day ({race.date}) - {actual_days_until_race} days total
2. Plan should be structured in weeks with daily workouts
3. Include these workout types: easy, tempo, interval, long_run, rest, cross_training
4. Each day should have: workout_type, distance_mi, pace_min_mi (min and max), instructions
5. IMPORTANT: Start plan on {plan_start_date} (not today) to account for existing race training
"""
    
    # Add cross-training preference if enabled
    if include_cross_training:
        prompt += """
6. CROSS-TRAINING: Include 1-2 cross-training/strength training days per week
   - These should be scheduled on non-running days or as active recovery
   - Examples: strength training, yoga, cycling, swimming, core work
   - Mark workout_type as "cross_training" for these days
"""
    
    # Add preferred workout days if specified
    if preferred_workout_days and len(preferred_workout_days) > 0:
        days_str = ", ".join(preferred_workout_days)
        other_days = [day for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"] if day not in preferred_workout_days]
        other_days_str = ", ".join(other_days)
        
        prompt += f"""
7. **MANDATORY SCHEDULING CONSTRAINT - PREFERRED WORKOUT DAYS:**
   
   ✅ ALLOWED WORKOUT DAYS: {days_str}
   ❌ FORBIDDEN WORKOUT DAYS FOR RUNNING: {other_days_str}
   
   **STRICT RULES:**
   - You MUST schedule ALL running workouts (easy, tempo, interval, long_run) ONLY on: {days_str}
   - You MUST schedule REST days on: {other_days_str}
   - VIOLATION: If you schedule any run on {other_days_str}, the plan is INVALID
   - Cross-training (if enabled) can be on rest days
   - Do NOT deviate from this constraint under ANY circumstances
   - The user has explicitly chosen these days due to their personal schedule/availability
   
   **Example for clarity:**
   - User selected: {days_str}
   - Week structure: Monday through Sunday
   - Your plan MUST have:
     * Running workouts ONLY on {days_str}
     * Rest days on {other_days_str}
"""
    
    # Determine race-specific guidelines based on distance
    race_type = ""
    long_run_definition = ""
    weekly_structure = ""
    race_emphasis = ""
    
    if race.distance_mi <= 3.2:  # 5K (3.1 miles)
        race_type = "5K"
        long_run_definition = "4-6 miles maximum (no more than 2x race distance)"
        weekly_structure = "3-5 running days per week, focus on speed and tempo work"
        race_emphasis = """
- PRIMARY FOCUS: Speed work and intervals (400m, 800m, 1200m repeats at 5K pace or faster)
- Include 1-2 interval/speed sessions per week
- Long runs: 4-6 miles max (shorter than marathon training!)
- Tempo runs: 20-30 minutes at threshold pace (slightly slower than 5K pace)
- Easy runs: 3-5 miles for recovery
- Weekly mileage: 15-30 miles total (don't over-train for a 5K)
- IMPORTANT: For 5K, a "long run" is 4-6 miles, NOT 10+ miles
- More emphasis on quality (speed) over quantity (mileage)"""
    elif race.distance_mi <= 6.5:  # 10K (6.2 miles)
        race_type = "10K"
        long_run_definition = "8-10 miles maximum (1.3-1.6x race distance)"
        weekly_structure = "4-5 running days per week, balance speed and endurance"
        race_emphasis = """
- PRIMARY FOCUS: Balance of speed work and tempo runs
- Include 1-2 quality sessions per week (intervals or tempo)
- Long runs: 8-10 miles max
- Interval work: 800m-1600m repeats at 10K pace
- Tempo runs: 30-40 minutes at threshold pace
- Easy runs: 4-6 miles for recovery
- Weekly mileage: 25-40 miles total
- IMPORTANT: For 10K, a "long run" is 8-10 miles, NOT 15+ miles"""
    elif race.distance_mi <= 13.5:  # Half Marathon (13.1 miles)
        race_type = "Half Marathon"
        long_run_definition = "10-14 miles (75-110% of race distance)"
        weekly_structure = "4-6 running days per week, build endurance with speed"
        race_emphasis = """
- PRIMARY FOCUS: Endurance building with goal pace work
- Include 1 long run per week (10-14 miles max)
- Include 1 tempo or interval session per week
- Long runs: Build to 10-14 miles
- Goal pace runs: 6-8 miles at half marathon pace
- Tempo runs: 40-60 minutes at threshold pace
- Easy runs: 5-8 miles for recovery
- Weekly mileage: 30-50 miles total
- IMPORTANT: For Half Marathon, a "long run" is 10-14 miles"""
    else:  # Marathon (26.2 miles)
        race_type = "Marathon"
        long_run_definition = "18-22 miles (70-85% of race distance)"
        weekly_structure = "5-6 running days per week, endurance is key"
        race_emphasis = """
- PRIMARY FOCUS: Building endurance and weekly mileage
- Include 1 long run per week (build to 18-22 miles)
- Include 1 quality session per week (tempo or marathon pace)
- Long runs: Build gradually to 18-22 miles
- Goal pace runs: 10-16 miles at marathon pace
- Tempo runs: 60-90 minutes at threshold pace
- Easy runs: 6-10 miles for recovery
- Weekly mileage: 40-70+ miles total
- IMPORTANT: For Marathon, a "long run" is 18-22 miles"""
    
    prompt += f"""

RACE-SPECIFIC TRAINING GUIDELINES FOR {race_type}:
{race_emphasis}

LONG RUN DEFINITION FOR THIS RACE:
- For this {race_type} race, "long_run" workouts should be: {long_run_definition}
- Any run BELOW this threshold should be marked as "easy", "tempo", or "interval" - NOT "long_run"
- Weekly Structure: {weekly_structure}

RACE-SPECIFIC CONSIDERATIONS:
"""
    
    if race.course_elevation_gain_ft and race.course_elevation_gain_ft > 500:
        elevation_per_mile = race.course_elevation_gain_ft / race.distance_mi
        prompt += f"""
- Race has significant elevation ({race.course_elevation_gain_ft:.0f} ft total, {elevation_per_mile:.0f} ft/mile)
- Include weekly hill workouts (hill repeats or hilly long runs)
- If elevation > 1000ft: Include dedicated hill repeat sessions
- Match elevation profile in training when possible
"""
    
    prompt += f"""
- Progress workouts gradually following the 10% rule for volume increases
- Include goal pace practice appropriate for {race_type}
- Taper in final {taper_weeks} weeks (reduce volume by 20-30% each week)

TRAINING PHASES:
- Base building: First {base_weeks} weeks (build aerobic base, easy runs, gradual volume increase)
- Build phase: Next {build_weeks} weeks (add intensity appropriate for {race_type})
- Taper: Final {taper_weeks} weeks (reduce volume, maintain intensity, race prep)

Return a JSON structure with this exact format:
{{
  "weeks": [
    {{
      "week_number": 1,
      "start_date": "YYYY-MM-DD",
      "total_planned_miles": 35,
      "days": [
        {{
          "date": "YYYY-MM-DD",
          "day_of_week": "Monday",
          "workout_type": "easy",
          "distance_mi": 5,
          "pace_min_mi": {{"min": 8.0, "max": 8.5}},
          "elevation_ft": 0,
          "instructions": "Easy conversational pace. Focus on form and breathing."
        }}
      ]
    }}
  ],
  "rationale": "Brief explanation of plan approach",
  "key_focus_areas": ["focus1", "focus2", "focus3"]
}}

IMPORTANT:
- Start plan from {plan_start_date} (NOT today - adjusted for existing race training)
- End plan on race day ({race.date})
- Include ALL days from {plan_start_date} to race day (no gaps)
- Be specific with pace ranges and distances
- Make instructions actionable and clear
- Ensure plan is progressive and builds toward race
- If starting after another race, begin with easy recovery runs for first few days
"""
    
    # Add final reminder about workout days if specified
    if preferred_workout_days and len(preferred_workout_days) > 0:
        prompt += f"""

**FINAL REMINDER - WORKOUT DAY CONSTRAINT:**
Before returning your JSON, verify that EVERY single running workout (easy, tempo, interval, long_run) 
falls on one of these days: {days_str}

If you see any running workout on {other_days_str}, you MUST move it to a valid day or change it to "rest".
"""
    
    try:
        response = llm.invoke([
            SystemMessage(content="You are an expert running coach. Return only valid JSON for the training plan."),
            HumanMessage(content=prompt)
        ])
        
        content = response.content.strip()
        # Remove markdown code blocks if present
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        content = content.strip()
        
        plan_data = json.loads(content)
        
        # Enforce preferred workout days if specified
        if preferred_workout_days and len(preferred_workout_days) > 0:
            print(f"🔧 Enforcing preferred workout days: {preferred_workout_days}")
            violations_fixed = 0
            for week in plan_data.get("weeks", []):
                for day in week.get("days", []):
                    day_of_week = day.get("day_of_week")
                    workout_type = day.get("workout_type")
                    
                    # Check if it's a running workout on a non-preferred day
                    if workout_type in ["easy", "tempo", "interval", "long_run"] and day_of_week not in preferred_workout_days:
                        print(f"  ⚠️  Found {workout_type} workout on {day_of_week} (not in preferred days) - changing to rest")
                        day["workout_type"] = "rest"
                        day["distance_mi"] = None
                        day["pace_min_mi"] = None
                        day["elevation_ft"] = None
                        day["instructions"] = f"Rest day (originally scheduled as {workout_type} but moved to respect your preferred workout days)"
                        violations_fixed += 1
            
            if violations_fixed > 0:
                print(f"  ✅ Fixed {violations_fixed} workout day violations")
        
        # Validate and add metadata
        plan_data["generated_date"] = today.isoformat()
        plan_data["plan_start_date"] = plan_start_date.isoformat()
        plan_data["race_id"] = race.id
        plan_data["days_until_race"] = actual_days_until_race
        plan_data["has_existing_races"] = len(existing_plans) > 0
        
        return plan_data
    except Exception as e:
        print(f"⚠️  Error generating training plan: {e}")
        # Return a basic fallback plan
        return _generate_fallback_plan(race, actual_days_until_race, plan_start_date)


def _generate_fallback_plan(race: Race, days_until_race: int, plan_start_date: date) -> Dict[str, Any]:
    """Generate a simple fallback plan if LLM generation fails"""
    import calendar
    from datetime import timedelta
    
    weeks = []
    current_date = plan_start_date
    
    weeks_total = days_until_race // 7
    for week_num in range(1, weeks_total + 1):
        week_days = []
        week_miles = 0
        
        for day_offset in range(7):
            if current_date > race.date:
                break
            
            day_name = calendar.day_name[current_date.weekday()]
            
            if day_offset == 0:  # Monday - Easy
                workout_type = "easy"
                distance = 4
                pace_min = race.goal_pace_min_mi * 1.2
                pace_max = race.goal_pace_min_mi * 1.3
            elif day_offset == 2:  # Wednesday - Tempo
                workout_type = "tempo"
                distance = 5
                pace_min = race.goal_pace_min_mi * 1.05
                pace_max = race.goal_pace_min_mi * 1.10
            elif day_offset == 4:  # Friday - Easy
                workout_type = "easy"
                distance = 3
                pace_min = race.goal_pace_min_mi * 1.2
                pace_max = race.goal_pace_min_mi * 1.3
            elif day_offset == 6:  # Sunday - Long run
                workout_type = "long_run"
                distance = min(8 + week_num, race.distance_mi * 0.9)
                pace_min = race.goal_pace_min_mi * 1.15
                pace_max = race.goal_pace_min_mi * 1.25
            else:
                workout_type = "rest"
                distance = 0
                pace_min = None
                pace_max = None
            
            week_days.append({
                "date": current_date.isoformat(),
                "day_of_week": day_name,
                "workout_type": workout_type,
                "distance_mi": distance if distance > 0 else None,
                "pace_min_mi": {"min": pace_min, "max": pace_max} if pace_min else None,
                "elevation_ft": race.course_elevation_gain_ft / race.distance_mi * distance if (race.course_elevation_gain_ft and distance) else 0,
                "instructions": f"{workout_type.replace('_', ' ').title()} run" if workout_type != "rest" else "Rest day"
            })
            
            if distance:
                week_miles += distance
            
            current_date += timedelta(days=1)
        
        weeks.append({
            "week_number": week_num,
            "start_date": (plan_start_date + timedelta(days=(week_num - 1) * 7)).isoformat(),
            "total_planned_miles": week_miles,
            "days": week_days
        })
    
    return {
        "weeks": weeks,
        "rationale": "Basic progressive training plan",
        "key_focus_areas": ["base building", "gradual progression", "race preparation"]
    }


def training_plan_adjustment_agent(plan: TrainingPlan, recent_workouts: List[Workout], race: Race, db: Session) -> Dict[str, Any]:
    """
    Training Plan Adjustment Agent - Assesses if plan needs adjustment and updates if necessary.
    
    Only adjusts when:
    - User is consistently faster/slower than planned
    - Missing workouts frequently
    - Showing signs of overtraining
    - Significant fitness improvement detected
    
    Returns plan unchanged if user is on track.
    
    Args:
        plan: Current TrainingPlan object
        recent_workouts: Recent completed workouts (last 7-14 days)
        race: Race object
        db: Database session
    
    Returns:
        Dict with adjustment status and updated plan (if adjustments made)
    """
    from datetime import datetime, timedelta
    import json
    
    today = datetime.now().date()
    
    # Load plan data
    try:
        plan_structure = json.loads(plan.plan_data) if plan.plan_data else {}
    except:
        return {"error": "Invalid plan data", "status": "error"}
    
    # Get plan days that should have been completed
    completed_plan_days = db.query(TrainingPlanDay).filter(
        TrainingPlanDay.plan_id == plan.id,
        TrainingPlanDay.date <= today,
        TrainingPlanDay.workout_type != "rest"
    ).all()
    
    # Match completed workouts to plan days
    plan_day_by_date = {day.date: day for day in completed_plan_days}
    
    # Analyze performance
    analysis = {
        "total_planned": len(completed_plan_days),
        "total_completed": 0,
        "pace_deviations": [],
        "distance_deviations": [],
        "completion_rate": 0.0,
        "pace_trend": "consistent",  # faster, slower, consistent
        "on_track": True
    }
    
    for plan_day in completed_plan_days:
        if plan_day.completed and plan_day.actual_workout_id:
            analysis["total_completed"] += 1
            actual_workout = db.query(Workout).filter(Workout.id == plan_day.actual_workout_id).first()
            
            if actual_workout and plan_day.planned_pace_min_mi_min:
                # Compare pace
                if actual_workout.pace_min_mi:
                    planned_pace_avg = (plan_day.planned_pace_min_mi_min + plan_day.planned_pace_min_mi_max) / 2
                    pace_diff_pct = ((actual_workout.pace_min_mi - planned_pace_avg) / planned_pace_avg) * 100
                    analysis["pace_deviations"].append(pace_diff_pct)
                
                # Compare distance
                if actual_workout.distance_mi and plan_day.planned_distance_mi:
                    distance_diff_pct = ((actual_workout.distance_mi - plan_day.planned_distance_mi) / plan_day.planned_distance_mi) * 100
                    analysis["distance_deviations"].append(distance_diff_pct)
    
    if analysis["total_planned"] > 0:
        analysis["completion_rate"] = analysis["total_completed"] / analysis["total_planned"]
    
    # Determine if adjustments are needed
    adjustments_needed = False
    adjustment_reasons = []
    
    # Check completion rate
    if analysis["completion_rate"] < 0.70:  # Less than 70% completion
        adjustments_needed = True
        adjustment_reasons.append(f"Low completion rate ({analysis['completion_rate']*100:.0f}%) - adjusting schedule")
    
    # Check pace consistency
    if len(analysis["pace_deviations"]) >= 3:
        avg_pace_dev = sum(analysis["pace_deviations"]) / len(analysis["pace_deviations"])
        if avg_pace_dev < -10:  # Consistently >10% faster
            adjustments_needed = True
            adjustment_reasons.append(f"Consistently running faster than planned ({abs(avg_pace_dev):.1f}% faster)")
        elif avg_pace_dev > 15:  # Consistently >15% slower
            adjustments_needed = True
            adjustment_reasons.append(f"Consistently running slower than planned ({avg_pace_dev:.1f}% slower)")
    
    # Check for overtraining indicators
    if recent_workouts:
        recent_paces = [w.pace_min_mi for w in recent_workouts[:7] if w.pace_min_mi]
        if len(recent_paces) >= 5:
            # Check if pace is declining (getting slower = overtraining)
            if recent_paces[0] > recent_paces[-1] * 1.10:  # First workout >10% faster than last
                adjustments_needed = True
                adjustment_reasons.append("Declining performance detected - adding recovery")
    
    # If on track, return unchanged
    if not adjustments_needed:
        return {
            "status": "on_track",
            "message": f"Training is on track! Completion rate: {analysis['completion_rate']*100:.0f}%. No adjustments needed.",
            "plan_unchanged": True,
            "analysis": analysis
        }
    
    # Generate adjustment prompt
    plan_summary = f"Plan has {len(plan_structure.get('weeks', []))} weeks, {len(completed_plan_days)} planned workout days"
    
    performance_summary = f"""
PERFORMANCE ANALYSIS:
- Completion rate: {analysis['completion_rate']*100:.0f}% ({analysis['total_completed']}/{analysis['total_planned']} workouts)
- Average pace deviation: {sum(analysis['pace_deviations'])/len(analysis['pace_deviations']):.1f}%" if analysis['pace_deviations'] else "N/A"
- Adjustment reasons: {', '.join(adjustment_reasons)}
"""
    
    prompt = f"""You are an expert running coach adjusting a training plan based on actual performance.

CURRENT PLAN:
{plan_summary}

{performance_summary}

ADJUSTMENT REQUIREMENTS:
- Only adjust upcoming workouts (from tomorrow onward)
- Preserve overall plan structure
- Maintain race-specific focus (elevation training, goal pace work)
- Never adjust taper period (last 2-3 weeks) unless absolutely necessary
- Document all adjustments with reasoning

ADJUSTMENT RULES:
- If consistently faster: Gradually increase intensity/distance (max 10% per week)
- If consistently slower: Reduce intensity, add recovery days
- If missing workouts: Adjust schedule, don't try to "catch up"
- If overtraining signs: Add rest days, reduce volume

Return JSON with adjusted plan weeks (same structure as original) and adjustment_summary explaining changes.
Only adjust what's necessary - keep most of the plan unchanged.
"""
    
    try:
        response = llm.invoke([
            SystemMessage(content="You are an expert running coach. Return only valid JSON with adjusted plan."),
            HumanMessage(content=prompt)
        ])
        
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        content = content.strip()
        
        adjusted_data = json.loads(content)
        
        return {
            "status": "adjusted",
            "message": f"Plan adjusted: {', '.join(adjustment_reasons)}",
            "plan_unchanged": False,
            "adjusted_plan": adjusted_data,
            "adjustment_reasons": adjustment_reasons,
            "analysis": analysis
        }
    except Exception as e:
        print(f"⚠️  Error adjusting training plan: {e}")
        return {
            "status": "error",
            "message": f"Error adjusting plan: {str(e)}",
            "plan_unchanged": True
        }


# ============================================================================
# LANGGRAPH WORKFLOW
# ============================================================================

def build_race_strategy_graph():
    """Build LangGraph workflow for race strategy analysis"""
    g = StateGraph(RaceStrategyState)
    
    # Add agent nodes
    g.add_node("training_progress_node", training_progress_agent)
    g.add_node("recovery_node", recovery_agent)
    g.add_node("race_strategy_node", race_strategy_agent)
    if COACH_MODE:
        g.add_node("coach_workout_node", coach_workout_agent)
        g.add_node("coach_meal_node", coach_meal_agent)
    
    # Parallel execution: Training Progress and Recovery run simultaneously
    g.add_edge(START, "training_progress_node")
    g.add_edge(START, "recovery_node")
    if COACH_MODE:
        g.add_edge(START, "coach_workout_node")
        g.add_edge(START, "coach_meal_node")
    
    # Both feed into Race Strategy agent
    g.add_edge("training_progress_node", "race_strategy_node")
    g.add_edge("recovery_node", "race_strategy_node")
    if COACH_MODE:
        g.add_edge("coach_workout_node", "race_strategy_node")
        g.add_edge("coach_meal_node", "race_strategy_node")
    
    g.add_edge("race_strategy_node", END)
    
    # Compile without checkpointer (fresh state per request)
    return g.compile()


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(title="Race Strategy Planner API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup event to initialize database
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    print("🚀 Initializing database...")
    init_db()
    print("✅ Database ready")


# Initialize Arize AX tracing once at startup
if _TRACING:
    try:
        space_id = os.getenv("ARIZE_SPACE_ID")
        api_key = os.getenv("ARIZE_API_KEY")
        if space_id and api_key:
            print(f"🔗 Connecting to Arize AX (Space: {space_id[:8]}...)")
            tp = register(
                space_id=space_id, 
                api_key=api_key, 
                project_name="race-strategy-planner"
            )
            # Auto-instrument LangChain and LiteLLM
            LangChainInstrumentor().instrument(
                tracer_provider=tp, 
                include_chains=True, 
                include_agents=True, 
                include_tools=True
            )
            LiteLLMInstrumentor().instrument(
                tracer_provider=tp, 
                skip_dep_check=True
            )
            print("✅ Arize AX instrumentation complete")
        else:
            print("⚠️  Arize credentials not found - tracing disabled")
            _TRACING = False
    except Exception as e:
        print(f"❌ Arize AX setup failed: {e}")
        _TRACING = False


@app.get("/")
def root():
    """API root endpoint - redirect to training progress"""
    return RedirectResponse(url="/training-progress.html")




@app.get("/upload.html")
def upload_page():
    """Serve upload page"""
    upload_path = Path(__file__).parent.parent / "frontend" / "upload.html"
    if upload_path.exists():
        return FileResponse(upload_path)
    return {"error": "Upload page not found"}


@app.get("/ai-insights.html")
def ai_insights():
    """Serve AI insights page"""
    insights_path = Path(__file__).parent.parent / "frontend" / "ai-insights.html"
    if insights_path.exists():
        return FileResponse(insights_path)
    return {"error": "AI insights page not found"}


@app.get("/settings.html")
def settings_page():
    """Serve settings page"""
    settings_path = Path(__file__).parent.parent / "frontend" / "settings.html"
    if settings_path.exists():
        return FileResponse(settings_path)
    return {"error": "Settings page not found"}


@app.get("/training-progress.html")
def training_progress_page():
    """Serve training progress page"""
    training_progress_path = Path(__file__).parent.parent / "frontend" / "training-progress.html"
    if training_progress_path.exists():
        return FileResponse(training_progress_path)
    return {"error": "Training progress page not found"}


@app.get("/race-strategy.html")
def race_strategy_page():
    """Serve race strategy page"""
    race_strategy_path = Path(__file__).parent.parent / "frontend" / "race-strategy.html"
    if race_strategy_path.exists():
        return FileResponse(race_strategy_path)
    return {"error": "Race strategy page not found"}


@app.get("/backend/sample_data.json")
def sample_data():
    """Serve sample data for frontend testing"""
    sample_path = Path(__file__).parent / "sample_data.json"
    if sample_path.exists():
        return FileResponse(sample_path)
    return {"error": "Sample data not found"}


@app.get("/backend/my_strava_data.json")
def my_strava_data():
    """Serve user's Strava data from database or sample data"""
    # Try to get data from database first
    try:
        from database import get_db_session
        from models import Workout
        from datetime import datetime, timedelta
        
        db = next(get_db_session())
        cutoff_date = datetime.now().date() - timedelta(days=90)
        
        workouts = db.query(Workout).filter(
            Workout.user_id == 1,
            Workout.date >= cutoff_date
        ).order_by(Workout.date.desc()).limit(100).all()
        
        if workouts:
            workouts_list = []
            for workout in workouts:
                workouts_list.append({
                    "date": workout.date.isoformat(),
                    "activity_type": workout.type.lower(),
                    "duration_min": workout.duration_min,
                    "distance_miles": workout.distance_mi,
                    "avg_pace_min_per_mile": workout.pace_min_mi,
                    "avg_hr_bpm": workout.heart_rate_avg,
                    "calories_burned": workout.calories_burned
                })
            
            return {
                "description": f"Your Strava data - {len(workouts_list)} recent workouts",
                "user_id": "database_user",
                "workouts": workouts_list
            }
    except Exception:
        pass
    
    # Fall back to sample data
    sample_path = Path(__file__).parent / "sample_data.json"
    if sample_path.exists():
        return FileResponse(sample_path)
    return {"error": "No data found"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "race-strategy-planner"}


@app.post("/api/cache/clear")
def clear_cache():
    """Clear the analysis cache"""
    global _analysis_cache
    cache_size = len(_analysis_cache)
    _analysis_cache.clear()
    return {
        "status": "success",
        "message": f"Cleared {cache_size} cached entries",
        "cache_enabled": CACHE_ENABLED
    }


@app.get("/api/cache/stats")
def cache_stats():
    """Get cache statistics"""
    return {
        "cache_enabled": CACHE_ENABLED,
        "cached_entries": len(_analysis_cache),
        "max_age_seconds": CACHE_MAX_AGE,
        "lite_mode": LITE_MODE,
        "max_workouts": os.getenv("MAX_WORKOUTS_PER_ANALYSIS", "30"),
        "model": os.getenv("LLM_MODEL", "openai/gpt-4o-mini"),
        "max_tokens": os.getenv("LLM_MAX_TOKENS", "1500")
    }


# =========================================================================
# COACH MODE: Preferences & Influencers API
# =========================================================================

def _csv_to_list(value: Optional[str]) -> List[str]:
    if not value:
        return []
    return [s.strip() for s in value.split(",") if s.strip()]


def _list_to_csv(values: Optional[List[str]]) -> Optional[str]:
    if not values:
        return None
    return ", ".join([v.strip() for v in values if v and v.strip()])


@app.get("/api/preferences")
def get_preferences(db: Session = Depends(get_db_session)):
    if not COACH_MODE:
        return {"enabled": False}
    pref = db.query(UserPreferences).filter(UserPreferences.user_id == 1).first()
    return {
        "equipment": _csv_to_list(pref.equipment_csv) if pref else [],
        "dietary_prefs": _csv_to_list(pref.dietary_prefs_csv) if pref else []
    }


@app.post("/api/preferences")
def upsert_preferences(req: PreferencesUpsert, db: Session = Depends(get_db_session)):
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    pref = db.query(UserPreferences).filter(UserPreferences.user_id == 1).first()
    if not pref:
        pref = UserPreferences(user_id=1)
        db.add(pref)
    pref.equipment_csv = _list_to_csv(req.equipment)
    pref.dietary_prefs_csv = _list_to_csv(req.dietary_prefs)
    db.commit()
    db.refresh(pref)
    return {"status": "success"}


@app.get("/api/influencers")
def get_influencers(db: Session = Depends(get_db_session)):
    if not COACH_MODE:
        return {"enabled": False}
    rows = db.query(InfluencerSource).filter(InfluencerSource.user_id == 1).all()
    out = []
    for r in rows:
        out.append({
            "platform": r.platform,
            "handle": r.handle,
            "url": r.url,
            "tags": _csv_to_list(r.tags_csv)
        })
    return {"sources": out}


@app.post("/api/influencers")
def upsert_influencers(req: InfluencersUpsert, db: Session = Depends(get_db_session)):
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    # Replace current list for simplicity
    db.query(InfluencerSource).filter(InfluencerSource.user_id == 1).delete()
    for s in req.sources:
        row = InfluencerSource(
            user_id=1,
            platform=s.platform,
            handle=s.handle,
            url=s.url,
            tags_csv=_list_to_csv(s.tags)
        )
        db.add(row)
    db.commit()
    return {"status": "success", "count": len(req.sources)}


# =========================================================================
# COACH MODE: Suggestion Endpoints
# =========================================================================

@app.post("/api/coach/workouts/suggest", response_model=WorkoutPlanResponse)
def coach_suggest_workout(req: SuggestWorkoutRequest, db: Session = Depends(get_db_session)):
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    # Load stored equipment as default
    if not req.equipment:
        pref = db.query(UserPreferences).filter(UserPreferences.user_id == 1).first()
        req.equipment = _csv_to_list(pref.equipment_csv) if pref else []
    plan = generate_workout_plan.invoke({
        "intent": req.request,
        "equipment": req.equipment or [],
        "focus": req.focus,
        "duration_min": req.duration_min
    })
    # Build contextual bullets from recent workouts
    bullets = _build_more_about_plan(db)
    
    # Calculate readiness and pace zones
    readiness = calculate_readiness_from_strava(db)
    pace_zones_data = None
    
    # Include pace zones for endurance goals
    focus_str = str(req.focus or "").lower()
    request_str = str(req.request or "").lower()
    if "endurance" in focus_str or "endurance" in request_str:
        pace_zones_data = identify_pace_zones(db)
    
    # Adjust workout intensity based on readiness
    if readiness["recommended_intensity"] == "recovery" and req.duration_min:
        # Reduce duration for recovery days
        req.duration_min = max(20, int(req.duration_min * 0.7))
    elif readiness["recommended_intensity"] == "low":
        # Slightly reduce intensity cues
        req.duration_min = max(30, int(req.duration_min * 0.85))
    
    # Map to response model constraints
    blocks = []
    for b in plan.get("blocks", [])[:10]:
        try:
            exercises = []
            for ex in b.get("exercises", []):
                exercises.append({
                    "name": ex.get("name", "Exercise"),
                    "sets": ex.get("sets", 1),
                    "reps": ex.get("reps", ""),
                    "tempo": ex.get("tempo"),
                    "rest_sec": ex.get("rest_sec"),
                    "rpe": ex.get("rpe"),
                    "cues": ex.get("cues")
                })
            blocks.append(WorkoutBlock(
                name=b.get("name","Block"),
                duration_min=int(b.get("duration_min", 10)),
                instructions=b.get("instructions",""),
                exercises=exercises
            ))
        except Exception:
            continue
    # Guard: ensure blocks exist (LLM may omit). Synthesize defaults based on total duration
    if not blocks:
        total_minutes = int(plan.get("total_duration_min", req.duration_min or 45))
        warm = max(5, int(round(total_minutes * 0.15)))
        cool = max(5, int(round(total_minutes * 0.15)))
        main = max(10, total_minutes - warm - cool)
        blocks = [
            WorkoutBlock(
                name="Warm-up",
                duration_min=warm,
                instructions="5–10 min easy cardio + dynamic knee/ankle/hip mobility"
            ),
            WorkoutBlock(
                name="Main Set",
                duration_min=main,
                instructions="3–4 rounds: split squats (controlled eccentrics), hip hinge (RDL), step-ups, core bracing. Use available equipment."
            ),
            WorkoutBlock(
                name="Cool-down",
                duration_min=cool,
                instructions="Easy walk + quad/hamstring/calf stretches and breathing to lower HR"
            )
        ]
    
    # Include readiness info in bullets
    if readiness.get("intensity_note"):
        bullets.insert(0, readiness["intensity_note"])
    
    return WorkoutPlanResponse(
        title=plan.get("title", "Suggested Workout"),
        total_duration_min=int(plan.get("total_duration_min", req.duration_min or 45)),
        focus=plan.get("focus"),
        equipment=plan.get("equipment", req.equipment or []),
        blocks=blocks,
        rationale=plan.get("rationale"),
        more_about_this_plan=bullets,
        readiness_score=readiness.get("readiness_score"),
        recommended_intensity=readiness.get("recommended_intensity"),
        pace_zones=pace_zones_data if pace_zones_data and pace_zones_data.get("has_zones") else None
    )


@app.post("/api/coach/meals/suggest", response_model=MealSuggestionsResponse)
def coach_suggest_meals(req: SuggestMealsRequest, db: Session = Depends(get_db_session)):
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    # Merge stored dietary prefs
    if not req.dietary_prefs:
        pref = db.query(UserPreferences).filter(UserPreferences.user_id == 1).first()
        req.dietary_prefs = _csv_to_list(pref.dietary_prefs_csv) if pref else []
    sug = suggest_meals.invoke({
        "workout_type": req.workout_type,
        "duration_min": req.duration_min,
        "dietary_prefs": req.dietary_prefs
    })
    bullets = _build_more_about_plan(db)
    def _map_list(lst):
        out = []
        for m in lst[:5]:
            try:
                out.append(MealSuggestion(
                    name=m.get("name","Meal"),
                    calories=int(m.get("calories", 400)),
                    protein_g=int(m.get("protein_g", 25)),
                    carbs_g=int(m.get("carbs_g", 50)),
                    fat_g=int(m.get("fat_g", 10)),
                    notes=m.get("notes")
                ))
            except Exception:
                continue
        return out
    return MealSuggestionsResponse(
        pre=_map_list(sug.get("pre", [])),
        post=_map_list(sug.get("post", [])),
        rationale=sug.get("rationale"),
        more_about_this_plan=bullets
    )


class YouTubeSearchRequest(BaseModel):
    goal: str
    equipment: List[str] = []
    duration_min: int


class YouTubeExtractRequest(BaseModel):
    video_id: str
    title: str
    description: str


@app.post("/api/coach/youtube/search")
def coach_search_youtube(req: YouTubeSearchRequest):
    """Search YouTube for workout videos matching goal/equipment/duration."""
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    
    # Build search query
    goal_map = {
        "strength_building": "strength training",
        "endurance": "endurance workout",
        "recovery_mobility": "recovery mobility",
        "general_fitness": "full body workout",
        "weight_loss": "fat burning workout"
    }
    goal_term = goal_map.get(req.goal, "workout")
    
    equipment_str = " ".join(req.equipment[:3]) if req.equipment else ""
    query = f"{req.duration_min} minute {goal_term} {equipment_str}".strip()
    
    videos = search_youtube_videos(query, max_results=5)
    return {"videos": videos}


@app.get("/api/coach/readiness")
def coach_get_readiness(db: Session = Depends(get_db_session)):
    """Get readiness score and recommended intensity based on recent Strava data."""
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    return calculate_readiness_from_strava(db)


@app.get("/api/coach/pace-zones")
def coach_get_pace_zones(db: Session = Depends(get_db_session)):
    """Get pace zones calculated from recent running workouts."""
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    return identify_pace_zones(db)


@app.post("/api/coach/youtube/extract", response_model=WorkoutPlanResponse)
def coach_extract_workout(req: YouTubeExtractRequest):
    """Extract structured workout plan from YouTube video description."""
    if not COACH_MODE:
        raise HTTPException(status_code=400, detail="Coach mode is disabled")
    
    plan = extract_workout_from_description(req.description, req.title)
    if not plan:
        raise HTTPException(status_code=400, detail="Could not extract workout structure from video")
    
    # Map to response model
    blocks = []
    for b in plan.get("blocks", [])[:10]:
        try:
            exercises = []
            for ex in b.get("exercises", []):
                exercises.append({
                    "name": ex.get("name", "Exercise"),
                    "sets": ex.get("sets", 1),
                    "reps": ex.get("reps", ""),
                    "tempo": ex.get("tempo"),
                    "rest_sec": ex.get("rest_sec"),
                    "rpe": ex.get("rpe"),
                    "cues": ex.get("cues")
                })
            blocks.append(WorkoutBlock(
                name=b.get("name", "Block"),
                duration_min=int(b.get("duration_min", 10)),
                instructions=b.get("instructions", ""),
                exercises=exercises
            ))
        except Exception:
            continue
    
    return WorkoutPlanResponse(
        title=plan.get("title", "YouTube Workout"),
        total_duration_min=int(plan.get("total_duration_min", 45)),
        focus=None,
        equipment=[],
        blocks=blocks,
        rationale="Extracted from YouTube video",
        more_about_this_plan=[]
    )


def calculate_readiness_from_strava(db: Session) -> Dict[str, Any]:
    """Calculate readiness score (1-10) and recommended intensity based on recent Strava workouts.
    Returns dict with readiness_score, recommended_intensity, and factors.
    """
    try:
        from sqlalchemy import desc
        today = datetime.now().date()
        cutoff_14 = today - timedelta(days=14)
        
        workouts = db.query(Workout).filter(
            and_(Workout.user_id == 1, Workout.date >= cutoff_14)
        ).order_by(desc(Workout.date)).all()
        
        if not workouts or len(workouts) < 3:
            return {
                "readiness_score": 7,
                "recommended_intensity": "moderate",
                "factors": ["Limited recent data: using moderate intensity"],
                "days_since_last_workout": None,
                "days_since_hard_workout": None,
                "weekly_load_change": None
            }
        
        # Calculate metrics
        last_workout_days = (today - workouts[0].date).days if workouts else None
        
        # Find last "hard" workout (long duration or high HR)
        last_hard_days = None
        for w in workouts:
            is_hard = (w.duration_min and w.duration_min >= 60) or (w.heart_rate_avg and w.heart_rate_avg >= 155)
            if is_hard:
                last_hard_days = (today - w.date).days
                break
        
        # Calculate 7-day vs prior 7-day load
        def sum_duration_for_range(start_offset: int, end_offset: int) -> float:
            start = today - timedelta(days=start_offset)
            end = today - timedelta(days=end_offset)
            total = 0.0
            for w in workouts:
                if end <= w.date <= start and w.duration_min:
                    total += w.duration_min
            return total
        
        last7 = sum_duration_for_range(0, 7)
        prev7 = sum_duration_for_range(7, 14)
        load_change = ((last7 - prev7) / prev7 * 100) if prev7 > 0 else None
        
        # Calculate readiness score (1-10)
        score = 7.0  # Start at neutral
        factors = []
        
        # Days since last workout
        if last_workout_days == 0:
            score -= 0.5
            factors.append("Workout today: consider lighter intensity")
        elif last_workout_days >= 3:
            score += 1.0
            factors.append(f"Rest day: {last_workout_days}d since last workout")
        
        # Days since hard workout
        if last_hard_days is not None:
            if last_hard_days == 0:
                score -= 1.5
                factors.append("Hard workout today: recovery recommended")
            elif last_hard_days == 1:
                score -= 1.0
                factors.append("Hard workout yesterday: easier day suggested")
            elif last_hard_days >= 3:
                score += 0.5
                factors.append(f"Recovered: {last_hard_days}d since last hard session")
        
        # Weekly load change
        if load_change is not None:
            if load_change > 20:
                score -= 1.0
                factors.append(f"High load increase: {load_change:.0f}% (risk of overtraining)")
            elif load_change < -30:
                score += 0.5
                factors.append(f"Reduced load: {load_change:.0f}% (good for recovery)")
        
        # Determine recommended intensity
        score = max(1, min(10, round(score)))
        if score >= 8:
            intensity = "high"
            intensity_note = "Ready for high-intensity training"
        elif score >= 6:
            intensity = "moderate"
            intensity_note = "Good for moderate training"
        elif score >= 4:
            intensity = "low"
            intensity_note = "Consider lighter intensity or active recovery"
        else:
            intensity = "recovery"
            intensity_note = "Recovery day recommended"
        
        return {
            "readiness_score": score,
            "recommended_intensity": intensity,
            "intensity_note": intensity_note,
            "factors": factors[:3],
            "days_since_last_workout": last_workout_days,
            "days_since_hard_workout": last_hard_days,
            "weekly_load_change": round(load_change, 1) if load_change else None
        }
    except Exception as e:
        print(f"Readiness calculation error: {e}")
        return {
            "readiness_score": 7,
            "recommended_intensity": "moderate",
            "factors": ["Unable to calculate readiness"],
            "days_since_last_workout": None,
            "days_since_hard_workout": None,
            "weekly_load_change": None
        }


def identify_pace_zones(db: Session) -> Dict[str, Any]:
    """Identify pace zones from recent running workouts.
    Returns dict with easy, tempo, threshold, and interval paces.
    """
    try:
        from sqlalchemy import desc
        today = datetime.now().date()
        cutoff_90 = today - timedelta(days=90)
        
        # Get running workouts with pace data
        runs = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_90,
                Workout.type.in_(["Run", "run", "Running", "running"]),
                Workout.pace_min_mi.isnot(None)
            )
        ).order_by(desc(Workout.date)).all()
        
        if not runs or len(runs) < 5:
            return {
                "has_zones": False,
                "message": "Need at least 5 recent runs to estimate pace zones"
            }
        
        # Extract paces (convert to min/mile if needed)
        paces = [r.pace_min_mi for r in runs if r.pace_min_mi and r.pace_min_mi > 0]
        if not paces:
            return {
                "has_zones": False,
                "message": "No pace data available in recent runs"
            }
        
        # Find best (fastest) pace (most recent 30 days preferred)
        recent_runs = [r for r in runs if (today - r.date).days <= 30]
        if recent_runs:
            best_pace = min([r.pace_min_mi for r in recent_runs if r.pace_min_mi and r.pace_min_mi > 0])
        else:
            best_pace = min(paces)
        
        # Estimate zones using common formulas
        # Easy pace: ~20-30% slower than 5K pace (best pace)
        # Tempo: ~10-15% slower than 5K pace
        # Threshold: ~5-8% slower than 5K pace
        # Interval: ~0-3% slower than 5K pace (close to best)
        
        easy_pace = round(best_pace * 1.25, 1)  # 25% slower
        tempo_pace = round(best_pace * 1.12, 1)  # 12% slower
        threshold_pace = round(best_pace * 1.06, 1)  # 6% slower
        interval_pace = round(best_pace * 1.02, 1)  # 2% slower
        
        # Calculate average pace for reference
        avg_pace = round(sum(paces) / len(paces), 1)
        
        return {
            "has_zones": True,
            "best_pace_min_mi": round(best_pace, 1),
            "avg_pace_min_mi": avg_pace,
            "zones": {
                "easy": {"min": easy_pace, "max": round(easy_pace * 1.1, 1), "description": "Conversational pace, aerobic base"},
                "tempo": {"min": tempo_pace, "max": round(tempo_pace * 1.05, 1), "description": "Comfortably hard, sustainable 20-30min"},
                "threshold": {"min": threshold_pace, "max": round(threshold_pace * 1.03, 1), "description": "Lactate threshold, sustainable 10-20min"},
                "interval": {"min": interval_pace, "max": round(best_pace * 0.98, 1), "description": "Hard effort, 3-5min intervals"}
            },
            "sample_size": len(paces),
            "data_range_days": (today - runs[-1].date).days
        }
    except Exception as e:
        print(f"Pace zone calculation error: {e}")
        return {
            "has_zones": False,
            "message": "Error calculating pace zones"
        }


def _build_more_about_plan(db: Session) -> List[str]:
    """Compute concise bullets explaining why this plan fits today's context.
    Uses recent workouts to create up to 3 actionable lines.
    """
    try:
        from sqlalchemy import desc
        # Last 28 days workouts
        cutoff_28 = datetime.now().date() - timedelta(days=28)
        ws = db.query(Workout).filter(
            and_(Workout.user_id == 1, Workout.date >= cutoff_28)
        ).order_by(desc(Workout.date)).all()
        if not ws:
            return [
                "Limited recent data: using conservative volume and knee-friendly progressions."
            ]

        # Aggregate durations by day
        by_day: Dict[str, float] = {}
        types: Dict[str, int] = {}
        last_hard_day_delta = None
        today = datetime.now().date()
        for w in ws:
            key = w.date.isoformat()
            by_day[key] = by_day.get(key, 0.0) + (w.duration_min or 0.0)
            types[w.type or "Other"] = types.get(w.type or "Other", 0) + 1
            # Simple "hard" heuristic
            if last_hard_day_delta is None and ((w.duration_min or 0) >= 60 or (w.heart_rate_avg or 0) >= 155):
                last_hard_day_delta = (today - w.date).days

        # 7-day vs prior 7-day load
        def sum_range(start_offset: int, end_offset: int) -> float:
            start = today - timedelta(days=start_offset)
            end = today - timedelta(days=end_offset)
            total = 0.0
            for i in range((start - end).days):
                d = (end + timedelta(days=i)).isoformat()
                total += by_day.get(d, 0.0)
            return total

        last7 = sum_range(0, 7)
        prev7 = sum_range(7, 14)
        ratio = (last7 / prev7) if prev7 > 0 else None
        load_line = None
        if ratio is not None:
            delta_pct = round((ratio - 1.0) * 100)
            load_line = f"Weekly load change: {delta_pct:+d}% (last 7d vs prior)"
        else:
            load_line = f"Weekly load (last 7d): {int(round(last7))} min"

        # Modality breakdown
        top_mod = sorted(types.items(), key=lambda x: x[1], reverse=True)[:1]
        mod_line = f"Recent focus: {top_mod[0][0]} sessions" if top_mod else None

        hard_line = f"Last hard session: {last_hard_day_delta}d ago" if last_hard_day_delta is not None else None

        bullets = [b for b in [hard_line, load_line, mod_line] if b]
        return bullets[:3] if bullets else ["Balanced session based on recent training."]
    except Exception:
        return ["Context unavailable: using safe defaults."]



class QuestionRequest(BaseModel):
    question: str
    user_data: Dict[str, Any]


class ChatRequest(BaseModel):
    question: str
    race_id: int


class RaceCreateRequest(BaseModel):
    id: Optional[int] = None
    name: str
    date: str  # ISO format date string
    distance_mi: float
    goal_time_seconds: int
    location: Optional[str] = None
    course_elevation_gain_ft: Optional[float] = None
    course_url: Optional[str] = None
    include_cross_training: Optional[bool] = False
    preferred_workout_days: Optional[List[str]] = None


@app.post("/api/ask-question")
def ask_question(req: QuestionRequest):
    """
    Interactive AI chat endpoint - ask questions about your health data
    """
    try:
        # Get LLM
        llm = _init_llm()
        
        # Prepare context from user data
        workouts = req.user_data.get("workouts", [])
        recovery = req.user_data.get("recovery", [])
        nutrition = req.user_data.get("nutrition", [])
        
        # Create context summary
        context = f"""
        User's Health Data Summary:
        - Total workouts: {len(workouts)}
        - Recovery data points: {len(recovery)}
        - Nutrition entries: {len(nutrition)}
        
        Recent workouts: {workouts[-5:] if workouts else "None"}
        Recent recovery: {recovery[-3:] if recovery else "None"}
        Recent nutrition: {nutrition[-3:] if nutrition else "None"}
        """
        
        # Create prompt for question answering
        prompt = f"""You are an AI health coach analyzing a user's fitness data. 

        {context}
        
        User Question: {req.question}
        
        Provide a concise, well-formatted answer following this structure:

        **Key Insight:** [1-2 sentences summarizing the main finding]

        **Details:**
        • [Specific data point or trend]
        • [Another relevant insight]
        • [Additional context if needed]

        **Recommendation:** [1 clear, actionable next step]

        Guidelines:
        - Keep total response under 150 words
        - Use bullet points (•) for lists
        - Include specific numbers from their data
        - Use emojis sparingly (🏃 for running, 🥗 for nutrition, 📈 for trends)
        - Be direct and actionable
        """
        
        # Get AI response
        with using_attributes(
            tags=["chat", "question_answering"],
            session_id=req.user_data.get("user_id", "default"),
            metadata={
                "question_type": "user_question",
                "data_points": len(workouts) + len(recovery) + len(nutrition)
            }
        ):
            if _TRACING:
                current_span = trace.get_current_span()
                if current_span:
                    current_span.set_attribute("chat.question", req.question)
                    current_span.set_attribute("chat.data_points", len(workouts) + len(recovery) + len(nutrition))
            
            with using_prompt_template(template=prompt, variables={"question": req.question}, version="v1.0"):
                response = llm.invoke([HumanMessage(content=prompt)])
        
        return {
            "answer": response.content,
            "question": req.question,
            "data_summary": {
                "workouts": len(workouts),
                "recovery": len(recovery),
                "nutrition": len(nutrition)
            }
        }
        
    except Exception as e:
        return {
            "answer": f"Sorry, I encountered an error analyzing your data: {str(e)}. Please try asking a simpler question.",
            "question": req.question,
            "error": str(e)
        }


@app.post("/api/chat/ask")
def chat_ask(req: ChatRequest, db: Session = Depends(get_db_session)):
    """
    Chat assistant endpoint - ask questions about your race and training
    """
    try:
        # Get race info
        race = db.query(Race).filter(Race.id == req.race_id, Race.user_id == 1).first()
        if not race:
            raise HTTPException(status_code=404, detail="Race not found")
        
        # Get recent workouts
        cutoff_date = datetime.now().date() - timedelta(days=90)
        workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_date,
                Workout.type == "Run"
            )
        ).order_by(Workout.date.desc()).limit(20).all()
        
        # Build context
        workout_summary = ""
        if workouts:
            recent_paces = [w.pace_min_mi for w in workouts[:10] if w.pace_min_mi]
            avg_pace = sum(recent_paces) / len(recent_paces) if recent_paces else None
            total_miles = sum([w.distance_mi for w in workouts if w.distance_mi])
            longest_run = max([w.distance_mi for w in workouts if w.distance_mi]) if workouts else None
            
            # Format pace
            pace_str = ""
            if avg_pace:
                pace_min = int(avg_pace)
                pace_sec = int((avg_pace - pace_min) * 60)
                pace_str = f"{pace_min}:{pace_sec:02d} min/mi"
            
            workout_summary = f"""
Recent Training Summary (last 90 days):
- Total miles: {total_miles:.1f} mi
- Average pace: {pace_str if pace_str else 'N/A'}
- Longest run: {longest_run:.1f} mi
- Number of runs: {len(workouts)}
"""
        
        # Format goal pace
        goal_pace_str = "Not set"
        if race.goal_pace_min_mi:
            pace_min = int(race.goal_pace_min_mi)
            pace_sec = int((race.goal_pace_min_mi - pace_min) * 60)
            goal_pace_str = f"{pace_min}:{pace_sec:02d} min/mi"
        
        race_context = f"""
Race Information:
- Name: {race.name}
- Date: {race.date}
- Distance: {race.distance_mi} miles
- Goal Pace: {goal_pace_str}
- Location: {race.location or 'Not specified'}
- Elevation Gain: {race.course_elevation_gain_ft:.0f} ft if race.course_elevation_gain_ft else 'Not specified'
"""
        
        # Create prompt for LLM
        prompt = f"""You are an expert running coach and race advisor helping a runner prepare for their race.

{race_context}

{workout_summary}

User Question: {req.question}

Please provide helpful, specific advice based on the race information and their recent training. 
Keep your answer concise (2-3 paragraphs max) and actionable.
If the question is about course-specific tips or common race advice, provide general best practices for this type of race."""
        
        # Get LLM response
        llm = _init_llm()
        response = llm.invoke([
            SystemMessage(content="You are an expert running coach providing personalized race and training advice."),
            HumanMessage(content=prompt)
        ])
        
        return {
            "answer": response.content.strip()
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in chat_ask: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.post("/api/analyze-race-strategy", response_model=RaceStrategyResponse)
def analyze_race_strategy(req: RaceStrategyRequest):
    """
    Main race strategy analysis endpoint - runs multi-agent analysis
    
    Performance optimizations:
    - Limits data to most recent 100 workouts
    - Caches results for 1 hour
    - Uses faster LLM settings
    """
    try:
        # Limit data for performance (most recent 30 workouts for faster analysis)
        MAX_WORKOUTS = int(os.getenv("MAX_WORKOUTS_PER_ANALYSIS", "30"))
        req_dict = req.model_dump()
        
        if len(req_dict.get("workouts", [])) > MAX_WORKOUTS:
            # Sort by date and take most recent
            workouts = sorted(req_dict["workouts"], key=lambda x: x.get("date", ""), reverse=True)
            req_dict["workouts"] = workouts[:MAX_WORKOUTS]
        
        # Check cache
        if CACHE_ENABLED:
            cache_key = hash_data(req_dict)
            cached_result = _analysis_cache.get(cache_key)
            
            if cached_result:
                cached_time, cached_response_dict = cached_result
                if (datetime.now().timestamp() - cached_time) < CACHE_MAX_AGE:
                    # Return cached result (reconstruct from dict)
                    return RaceStrategyResponse(**cached_response_dict)
        
        # Run analysis with observability
        graph = build_race_strategy_graph()
        
        state = {
            "messages": [],
            "race_strategy_request": req_dict,
            "tool_calls": []
        }
        
        # Wrap the entire multi-agent workflow with observability
        # Create explicit workflow span for LangGraph execution
        if _TRACING:
            tracer = trace.get_tracer(__name__)
            workflow_span = tracer.start_span("race_strategy_workflow")
            workflow_span.set_attribute(SpanAttributes.OPENINFERENCE_SPAN_KIND, OpenInferenceSpanKindValues.WORKFLOW.value)
            workflow_span.set_attribute("workflow.name", "race_strategy_analysis")
            workflow_span.set_attribute("workflow.type", "langgraph_parallel")
            workflow_span.set_attribute("langgraph.workflow_name", "race_strategy_analysis")
            workflow_span.set_attribute("langgraph.execution_type", "parallel_then_sequential")
            workflow_span.set_attribute("workflow.agents", "training_progress,recovery,race_strategy")
            workflow_span.set_attribute("data.workout_count", len(req_dict.get("workouts", [])))
            workflow_span.set_attribute("data.recovery_count", len(req_dict.get("recovery", [])))
            workflow_span.set_attribute("langgraph.state_keys", ",".join(state.keys()))
            workflow_span.set_attribute("session_id", req_dict.get("user_id", "default"))
            workflow_span.set_attribute("user_id", req_dict.get("user_id", "default"))
            
            # Track workflow start time
            import time
            workflow_start_time = time.time()
        else:
            workflow_span = None
            workflow_start_time = None
        
        try:
            # Use workflow span as active span for LangGraph execution
            if _TRACING and workflow_span:
                span_context = trace.use_span(workflow_span)
            else:
                # Fallback to using_attributes if tracing disabled
                span_context = using_attributes(
                    session_id=req_dict.get("user_id", "default"),
                    user_id=req_dict.get("user_id", "default"),
                    tags=["health_analysis", "multi_agent", "workflow", "langgraph"],
                    metadata={
                        "workflow_type": "health_analysis",
                        "num_workouts": len(req_dict.get("workouts", [])),
                        "num_recovery": len(req_dict.get("recovery", [])),
                        "num_nutrition": len(req_dict.get("nutrition", [])),
                        "parallel_agents": 3
                    }
                )
            
            with span_context:
                if _TRACING and workflow_span:
                    # Set additional attributes on the workflow span
                    current_span = trace.get_current_span()
                    if current_span:
                        current_span.set_attribute("workflow.name", "race_strategy_analysis")
                        current_span.set_attribute("workflow.type", "langgraph_parallel")
                        current_span.set_attribute("workflow.agents", "training_progress,recovery,race_strategy")
                        current_span.set_attribute("data.workout_count", len(req_dict.get("workouts", [])))
                        current_span.set_attribute("data.recovery_count", len(req_dict.get("recovery", [])))
                
                result = graph.invoke(state)
                
                # Track workflow completion metrics
                if _TRACING and workflow_span and workflow_start_time:
                    workflow_duration = time.time() - workflow_start_time
                    workflow_span.set_attribute("workflow.duration_seconds", workflow_duration)
                    workflow_span.set_attribute("workflow.completed", True)
                    workflow_span.set_attribute("workflow.result_keys", ",".join(result.keys()) if isinstance(result, dict) else "non_dict")
        except Exception as e:
            if _TRACING and workflow_span:
                workflow_span.record_exception(e)
                workflow_span.set_status(Status(StatusCode.ERROR, str(e)))
                workflow_span.set_attribute("workflow.completed", False)
                workflow_span.set_attribute("workflow.error", str(e))
            raise
        finally:
            if _TRACING and workflow_span:
                workflow_span.end()
        
        # Build response
        response = RaceStrategyResponse(
            readiness_score=result.get("readiness_score", 7),
            activity_summary=result.get("activity_analysis", "No activity data"),
            recovery_summary=result.get("recovery_analysis", "No recovery data"),
            insights=[result.get("final_insights", "Analysis complete")],
            correlations=result.get("correlations", []),
            recommendations=[],
            tool_calls=result.get("tool_calls", [])
        )
        
        # Cache the result (store as dict to avoid serialization issues)
        if CACHE_ENABLED:
            _analysis_cache[cache_key] = (datetime.now().timestamp(), response.model_dump())
            
            # Cleanup old cache entries (keep cache size reasonable)
            if len(_analysis_cache) > 100:
                # Remove oldest entries
                sorted_cache = sorted(_analysis_cache.items(), key=lambda x: x[1][0])
                for old_key, _ in sorted_cache[:50]:
                    del _analysis_cache[old_key]
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Nutrition endpoints removed - not needed for race strategy planner


# ============================================================================
# WORKOUT API ENDPOINTS
# ============================================================================

@app.get("/api/workouts")
def get_workouts(days: int = 90, db: Session = Depends(get_db_session)):
    """
    Get recent workouts from database
    Returns format compatible with existing frontend (my_strava_data.json format)
    Default to 90 days to capture more historical data
    """
    try:
        # Calculate cutoff date
        cutoff_date = datetime.now().date() - timedelta(days=days)
        
        # Query workouts for user_id=1 (single-user mode)
        workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_date
            )
        ).order_by(Workout.date.desc()).all()
        
        # Convert to dict format compatible with frontend
        workouts_list = []
        for workout in workouts:
            workouts_list.append({
                "date": workout.date.isoformat(),
                "type": workout.type,
                "duration_min": workout.duration_min,
                "distance_mi": workout.distance_mi,
                "pace_min_mi": workout.pace_min_mi,
                "calories_burned": workout.calories_burned,
                "elevation_gain_ft": workout.elevation_gain_ft,
                "heart_rate_avg": workout.heart_rate_avg,
                "strava_activity_id": workout.strava_activity_id
            })
        
        return {
            "workouts": workouts_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading workouts: {str(e)}")


# ============================================================================
# TRAINING PROGRESS & RACE API ENDPOINTS
# ============================================================================

@app.get("/api/training-progress")
def get_training_progress(db: Session = Depends(get_db_session)):
    """
    Get training progress analysis for the user.
    Returns structured data about whether they're on track for their race goals.
    """
    try:
        from sqlalchemy import desc, func
        
        # Get upcoming race
        today = datetime.now().date()
        upcoming_race = db.query(Race).filter(
            Race.user_id == 1,
            Race.date >= today
        ).order_by(Race.date.asc()).first()
        
        # Get recent workouts (last 90 days)
        cutoff_date = today - timedelta(days=90)
        workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_date,
                Workout.type == "Run"  # Focus on running for race training
            )
        ).order_by(desc(Workout.date)).all()
        
        if not workouts:
            return {
                "on_track": None,
                "why_on_track": ["No recent running workouts found"],
                "metrics": {
                    "weekly_volume_miles": 0,
                    "average_pace_min_mi": None,
                    "longest_run_miles": 0,
                    "days_until_race": None,
                    "upcoming_race": None
                },
                "recent_workouts": []
            }
        
        # Calculate metrics
        recent_30_days = [w for w in workouts if (today - w.date).days <= 30]
        weekly_volume = sum([w.distance_mi or 0 for w in recent_30_days]) / 4.3  # Approximate weeks
        avg_pace = sum([w.pace_min_mi for w in recent_30_days if w.pace_min_mi]) / len([w for w in recent_30_days if w.pace_min_mi]) if recent_30_days else None
        longest_run = max([w.distance_mi or 0 for w in recent_30_days]) if recent_30_days else 0
        
        # Determine if on track (simplified logic)
        why_on_track = []
        on_track = True
        
        if upcoming_race:
            goal_pace = upcoming_race.goal_pace_min_mi
            days_until_race = (upcoming_race.date - today).days
            
            if avg_pace and goal_pace:
                pace_diff = avg_pace - goal_pace
                if pace_diff <= 0.5:
                    why_on_track.append(f"Recent average pace ({avg_pace:.2f} min/mi) is close to goal pace ({goal_pace:.2f} min/mi)")
                elif pace_diff <= 1.0:
                    why_on_track.append(f"Recent average pace ({avg_pace:.2f} min/mi) is within 1 min/mi of goal pace")
                    on_track = True
                else:
                    why_on_track.append(f"Recent pace ({avg_pace:.2f} min/mi) is slower than goal ({goal_pace:.2f} min/mi) - need more training")
                    on_track = False
            
            # Check long run distance relative to race distance
            if upcoming_race.distance_mi and longest_run:
                if longest_run >= upcoming_race.distance_mi * 0.75:
                    why_on_track.append(f"Longest recent run ({longest_run:.1f} mi) is {longest_run/upcoming_race.distance_mi*100:.0f}% of race distance")
                elif longest_run >= upcoming_race.distance_mi * 0.5:
                    why_on_track.append(f"Longest recent run ({longest_run:.1f} mi) is {longest_run/upcoming_race.distance_mi*100:.0f}% of race distance - building up")
                else:
                    why_on_track.append(f"Longest recent run ({longest_run:.1f} mi) is less than 50% of race distance - need longer runs")
                    on_track = False
            
            # Weekly volume check
            if weekly_volume >= 20:
                why_on_track.append(f"Consistent weekly volume ({weekly_volume:.1f} miles/week)")
            elif weekly_volume >= 15:
                why_on_track.append(f"Moderate weekly volume ({weekly_volume:.1f} miles/week) - could increase")
            else:
                why_on_track.append(f"Low weekly volume ({weekly_volume:.1f} miles/week) - need more training")
                on_track = False
            
            # Days until race
            if days_until_race > 0:
                why_on_track.append(f"{days_until_race} days until {upcoming_race.name}")
        else:
            why_on_track.append("No upcoming race set - add a race to track progress")
            on_track = None
        
        # Get recent workouts with classification
        recent_workouts_list = []
        for workout in workouts[:20]:  # Last 20 workouts
            recent_workouts_list.append({
                "id": workout.id,
                "date": workout.date.isoformat(),
                "type": workout.type,
                "distance_mi": workout.distance_mi,
                "duration_min": workout.duration_min,
                "pace_min_mi": workout.pace_min_mi,
                "workout_type": workout.workout_type,
                "workout_type_confidence": workout.workout_type_confidence,
                "elevation_gain_ft": workout.elevation_gain_ft
            })
        
        return {
            "on_track": on_track,
            "why_on_track": why_on_track,
            "metrics": {
                "weekly_volume_miles": round(weekly_volume, 1) if weekly_volume else 0,
                "average_pace_min_mi": round(avg_pace, 2) if avg_pace else None,
                "longest_run_miles": round(longest_run, 1) if longest_run else 0,
                "days_until_race": (upcoming_race.date - today).days if upcoming_race else None,
                "upcoming_race": {
                    "name": upcoming_race.name,
                    "date": upcoming_race.date.isoformat(),
                    "distance_mi": upcoming_race.distance_mi,
                    "goal_pace_min_mi": upcoming_race.goal_pace_min_mi
                } if upcoming_race else None
            },
            "recent_workouts": recent_workouts_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating training progress: {str(e)}")


@app.get("/api/races")
def get_races(db: Session = Depends(get_db_session)):
    """Get all races for the user"""
    try:
        races = db.query(Race).filter(
            Race.user_id == 1
        ).order_by(Race.date.asc()).all()
        
        races_list = []
        for race in races:
            # Parse preferred workout days from CSV
            preferred_days = None
            if race.preferred_workout_days_csv:
                preferred_days = [day.strip() for day in race.preferred_workout_days_csv.split(',') if day.strip()]
            
            races_list.append({
                "id": race.id,
                "name": race.name,
                "date": race.date.isoformat(),
                "distance_mi": race.distance_mi,
                "goal_time_seconds": race.goal_time_seconds,
                "goal_pace_min_mi": race.goal_pace_min_mi,
                "location": race.location,
                "course_elevation_gain_ft": race.course_elevation_gain_ft,
                "course_url": race.course_url,
                "include_cross_training": race.include_cross_training,
                "preferred_workout_days": preferred_days
            })
        
        return {"races": races_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading races: {str(e)}")


@app.post("/api/races")
def create_race(race_data: RaceCreateRequest, db: Session = Depends(get_db_session)):
    """Create or update a race"""
    try:
        if race_data.id:
            # Update existing race
            race = db.query(Race).filter(Race.id == race_data.id, Race.user_id == 1).first()
            if not race:
                raise HTTPException(status_code=404, detail="Race not found")
        else:
            # Create new race
            race = Race(user_id=1)
        
        # Update fields
        race.name = race_data.name
        race.date = datetime.fromisoformat(race_data.date).date()
        race.distance_mi = race_data.distance_mi
        race.goal_time_seconds = race_data.goal_time_seconds
        race.location = race_data.location
        race.course_elevation_gain_ft = race_data.course_elevation_gain_ft
        race.course_url = race_data.course_url
        
        # Update race-specific training preferences
        race.include_cross_training = race_data.include_cross_training if race_data.include_cross_training is not None else False
        if race_data.preferred_workout_days:
            race.preferred_workout_days_csv = ','.join(race_data.preferred_workout_days)
        else:
            race.preferred_workout_days_csv = None
        
        # Calculate goal pace
        if race.goal_time_seconds and race.distance_mi:
            race.goal_pace_min_mi = (race.goal_time_seconds / 60) / race.distance_mi
        
        if not race_data.id:
            db.add(race)
        db.commit()
        db.refresh(race)
        
        return {
            "id": race.id,
            "name": race.name,
            "date": race.date.isoformat(),
            "distance_mi": race.distance_mi,
            "goal_time_seconds": race.goal_time_seconds,
            "goal_pace_min_mi": race.goal_pace_min_mi
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving race: {str(e)}")


@app.delete("/api/races/{race_id}")
def delete_race(race_id: int, db: Session = Depends(get_db_session)):
    """Delete a race"""
    try:
        race = db.query(Race).filter(Race.id == race_id, Race.user_id == 1).first()
        if not race:
            raise HTTPException(status_code=404, detail="Race not found")
        
        db.delete(race)
        db.commit()
        
        return {"status": "success", "message": "Race deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting race: {str(e)}")


@app.get("/api/training-preferences")
def get_training_preferences(db: Session = Depends(get_db_session)):
    """Get user's training preferences"""
    try:
        prefs = db.query(UserPreferences).filter(UserPreferences.user_id == 1).first()
        
        if not prefs:
            # Return defaults
            return {
                "include_cross_training": False,
                "preferred_workout_days": None
            }
        
        # Parse preferred workout days from CSV
        preferred_days = None
        if prefs.preferred_workout_days_csv:
            preferred_days = [day.strip() for day in prefs.preferred_workout_days_csv.split(',') if day.strip()]
        
        return {
            "include_cross_training": prefs.include_cross_training,
            "preferred_workout_days": preferred_days
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading preferences: {str(e)}")


@app.post("/api/training-preferences")
def save_training_preferences(preferences: TrainingPlanPreferences, db: Session = Depends(get_db_session)):
    """Save user's training preferences"""
    try:
        prefs = db.query(UserPreferences).filter(UserPreferences.user_id == 1).first()
        
        if not prefs:
            # Create new preferences
            prefs = UserPreferences(user_id=1)
            db.add(prefs)
        
        # Update training preferences
        prefs.include_cross_training = preferences.include_cross_training
        
        # Convert preferred workout days list to CSV
        if preferences.preferred_workout_days:
            prefs.preferred_workout_days_csv = ','.join(preferences.preferred_workout_days)
        else:
            prefs.preferred_workout_days_csv = None
        
        db.commit()
        db.refresh(prefs)
        
        return {
            "status": "success",
            "message": "Training preferences saved successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving preferences: {str(e)}")


@app.get("/api/races/{race_id}/strategy")
def get_race_strategy(race_id: int, db: Session = Depends(get_db_session)):
    """
    Get race strategy with pacing plan for a specific race.
    This will use the race strategy agent to generate a personalized plan.
    """
    try:
        race = db.query(Race).filter(Race.id == race_id, Race.user_id == 1).first()
        if not race:
            raise HTTPException(status_code=404, detail="Race not found")
        
        # Get recent workouts for context
        cutoff_date = datetime.now().date() - timedelta(days=90)
        workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_date,
                Workout.type == "Run"
            )
        ).order_by(Workout.date.desc()).limit(30).all()
        
        # Prepare request for race strategy analysis with full workout details
        workouts_data = []
        for w in workouts:
            workouts_data.append({
                "date": w.date.isoformat(),
                "activity_type": "running",
                "duration_min": int(w.duration_min) if w.duration_min else None,
                "distance_km": (w.distance_mi * 1.60934) if w.distance_mi else None,
                "avg_pace_min_per_km": (w.pace_min_mi / 1.60934) if w.pace_min_mi else None,
                "avg_hr_bpm": int(w.heart_rate_avg) if w.heart_rate_avg else None,
                "workout_type": w.workout_type,  # Include workout classification
                "elevation_gain_ft": w.elevation_gain_ft if w.elevation_gain_ft else None,  # Include elevation
                "calories_burned": w.calories_burned if w.calories_burned else None  # Include calories
            })
        
        # Prepare race goals for agent analysis
        race_goals = None
        if race:
            race_goals = RaceGoals(
                goal_pace_min_mi=race.goal_pace_min_mi,
                goal_time_seconds=race.goal_time_seconds,
                distance_mi=race.distance_mi,
                race_date=race.date,
                course_elevation_gain_ft=race.course_elevation_gain_ft,
                location=race.location,
                race_name=race.name
            )
        
        # Call the race strategy analysis with race context
        req = RaceStrategyRequest(
            workouts=workouts_data,
            recovery=[],  # Can add recovery data later
            race_goals=race_goals
        )
        
        # Run analysis
        try:
            result = analyze_race_strategy(req)
        except Exception as e:
            # If analysis fails, return basic strategy
            print(f"Warning: Race strategy analysis failed: {e}")
            result = None
        
        # Fetch Reddit insights if Reddit is configured
        reddit_insights_data = None
        if reddit_client.is_configured() and race:
            try:
                cache_key = f"reddit_{race.name}_{race.location}_{race.goal_time_seconds}"
                reddit_insights = None
                
                # Check cache
                if cache_key in _reddit_cache:
                    cached_time, cached_data = _reddit_cache[cache_key]
                    if (datetime.now().timestamp() - cached_time) < REDDIT_CACHE_MAX_AGE:
                        reddit_insights = cached_data
                
                # Fetch if not cached
                if not reddit_insights:
                    reddit_insights = search_reddit_race_insights.invoke({
                        "race_name": race.name,
                        "location": race.location,
                        "goal_time_seconds": race.goal_time_seconds
                    })
                
                if reddit_insights and reddit_insights.get("source_count", 0) > 0:
                    cached_until = datetime.now() + timedelta(seconds=REDDIT_CACHE_MAX_AGE)
                    reddit_insights_data = RedditInsights(
                        summary=reddit_insights.get("summary", ""),
                        course_tips=reddit_insights.get("course_tips", []),
                        weather_patterns=reddit_insights.get("weather_patterns", []),
                        pacing_strategies=reddit_insights.get("pacing_strategies", []),
                        common_mistakes=reddit_insights.get("common_mistakes", []),
                        source_count=reddit_insights.get("source_count", 0),
                        subreddits_searched=reddit_insights.get("subreddits_searched", []),
                        cached_until=cached_until
                    )
            except Exception as e:
                print(f"⚠️  Error fetching Reddit insights: {e}")
                # Continue without Reddit insights
        
        # Extract agent-generated pacing strategy if available
        agent_pacing_strategy = None
        if result:
            # Check if pacing_strategy is in the result state
            result_dict = result if isinstance(result, dict) else result.model_dump() if hasattr(result, 'model_dump') else {}
            if 'pacing_strategy' in result_dict and result_dict['pacing_strategy']:
                agent_pacing_strategy = result_dict['pacing_strategy']
            elif hasattr(result, 'pacing_strategy') and result.pacing_strategy:
                agent_pacing_strategy = result.pacing_strategy
            elif 'final_insights' in result_dict:
                # Try to extract from final_insights if pacing_strategy not directly available
                insights_text = result_dict.get('final_insights', '')
                if "pacing strategy" in insights_text.lower():
                    agent_pacing_strategy = insights_text
            elif hasattr(result, 'final_insights'):
                insights_text = result.final_insights if isinstance(result.final_insights, str) else str(result.final_insights)
                if "pacing strategy" in insights_text.lower():
                    agent_pacing_strategy = insights_text
        
        # Build pacing plan with elevation-based adjustments
        # Hybrid approach: API does exact math, agent provides strategic guidance
        pacing_plan = []
        if race.distance_mi and race.goal_pace_min_mi:
            base_pace = race.goal_pace_min_mi
            
            # Calculate elevation profile if available
            elevation_per_mile = None
            total_elevation_gain = race.course_elevation_gain_ft if race.course_elevation_gain_ft else 0
            
            if total_elevation_gain:
                elevation_per_mile = total_elevation_gain / race.distance_mi
            
            # Parse agent's pacing strategy recommendations
            strategy_by_mile = {}
            if agent_pacing_strategy:
                # Extract mile ranges and strategies from agent response
                import re
                # Look for patterns like "Miles 3-5: push harder" or "Early miles: conserve"
                mile_patterns = re.findall(r'(?:miles?|mile)\s+(\d+)(?:-(\d+))?[:\-]\s*([^\n]+)', agent_pacing_strategy, re.IGNORECASE)
                for match in mile_patterns:
                    start_mile = int(match[0])
                    end_mile = int(match[1]) if match[1] else start_mile
                    strategy = match[2].strip()
                    for mile in range(start_mile, end_mile + 1):
                        strategy_by_mile[mile] = strategy
                
                # Look for section-based strategies
                if "early miles" in agent_pacing_strategy.lower():
                    early_strategy = re.search(r'early miles[:\-]\s*([^\n]+)', agent_pacing_strategy, re.IGNORECASE)
                    if early_strategy:
                        early_miles = int(race.distance_mi * 0.25)  # First 25%
                        for mile in range(1, early_miles + 1):
                            if mile not in strategy_by_mile:
                                strategy_by_mile[mile] = early_strategy.group(1).strip()
                
                if "middle miles" in agent_pacing_strategy.lower():
                    middle_strategy = re.search(r'middle miles[:\-]\s*([^\n]+)', agent_pacing_strategy, re.IGNORECASE)
                    if middle_strategy:
                        start_mile = int(race.distance_mi * 0.25)
                        end_mile = int(race.distance_mi * 0.75)
                        for mile in range(start_mile, end_mile + 1):
                            if mile not in strategy_by_mile:
                                strategy_by_mile[mile] = middle_strategy.group(1).strip()
                
                if "final miles" in agent_pacing_strategy.lower() or "last miles" in agent_pacing_strategy.lower():
                    final_strategy = re.search(r'(?:final|last) miles[:\-]\s*([^\n]+)', agent_pacing_strategy, re.IGNORECASE)
                    if final_strategy:
                        start_mile = int(race.distance_mi * 0.75)
                        end_mile = int(race.distance_mi)
                        for mile in range(start_mile, end_mile + 1):
                            if mile not in strategy_by_mile:
                                strategy_by_mile[mile] = final_strategy.group(1).strip()
            
            # More sophisticated elevation-based pacing
            # Uses a formula based on running science: ~1% pace change per 10ft elevation change per mile
            for mile in range(1, int(race.distance_mi) + 1):
                adjusted_pace = base_pace
                notes = f"Mile {mile}"
                
                # Apply agent's strategic adjustments if available
                strategy_adjustment = 0
                if mile in strategy_by_mile:
                    strategy = strategy_by_mile[mile].lower()
                    # Apply pace adjustments based on strategy keywords
                    if "push" in strategy or "faster" in strategy or "accelerate" in strategy:
                        strategy_adjustment = -0.05  # 5% faster
                        notes += " [PUSH]"
                    elif "conserve" in strategy or "easy" in strategy or "slow" in strategy:
                        strategy_adjustment = 0.05  # 5% slower
                        notes += " [CONSERVE]"
                    elif "steady" in strategy or "maintain" in strategy:
                        strategy_adjustment = 0  # No adjustment
                        notes += " [STEADY]"
                
                # Elevation-based pace adjustment (deterministic math)
                if elevation_per_mile:
                    # Formula based on running research:
                    # - Uphill: ~1% slower per 10ft of gain per mile (up to 25% max)
                    # - Downhill: ~0.5% faster per 10ft of loss per mile (up to 15% max, to avoid overstriding)
                    
                    if elevation_per_mile > 0:  # Net uphill course
                        # More conservative: every 10ft gain = 1% slower
                        # For steep hills (>100ft/mi), use slightly more aggressive adjustment
                        if elevation_per_mile > 100:
                            # Very hilly: 1.2% per 10ft for very steep sections
                            elevation_factor = min((elevation_per_mile / 10.0) * 1.2, 25.0) / 100.0
                        else:
                            elevation_factor = min(elevation_per_mile / 10.0, 20.0) / 100.0
                        
                        adjusted_pace = base_pace * (1 + elevation_factor)
                        
                        # Add descriptive notes
                        if elevation_per_mile > 100:
                            notes += f" (very hilly: +{elevation_per_mile:.0f}ft/mi avg)"
                        elif elevation_per_mile > 50:
                            notes += f" (hilly: +{elevation_per_mile:.0f}ft/mi avg)"
                        elif elevation_per_mile > 20:
                            notes += f" (rolling: +{elevation_per_mile:.0f}ft/mi avg)"
                        else:
                            notes += f" (slightly uphill: +{elevation_per_mile:.0f}ft/mi avg)"
                            
                    elif elevation_per_mile < 0:  # Net downhill course
                        # Downhill: can go faster but be conservative to avoid injury
                        # Every 20ft loss = 1% faster (more conservative than uphill)
                        elevation_factor = min(abs(elevation_per_mile) / 20.0, 15.0) / 100.0
                        adjusted_pace = base_pace * (1 - elevation_factor)
                        
                        # Add descriptive notes
                        if elevation_per_mile < -50:
                            notes += f" (very downhill: {abs(elevation_per_mile):.0f}ft/mi avg - be careful!)"
                        elif elevation_per_mile < -30:
                            notes += f" (downhill: {abs(elevation_per_mile):.0f}ft/mi avg)"
                        else:
                            notes += f" (slightly downhill: {abs(elevation_per_mile):.0f}ft/mi avg)"
                    else:
                        notes += " (flat course)"
                else:
                    notes += " (no elevation data)"
                
                # Apply strategic adjustment on top of elevation adjustment
                adjusted_pace = adjusted_pace * (1 + strategy_adjustment)
                
                # Add strategy note if available
                if mile in strategy_by_mile:
                    strategy_note = strategy_by_mile[mile]
                    if len(strategy_note) < 50:  # Keep notes concise
                        notes += f" - {strategy_note}"
                
                pacing_plan.append({
                    "mile": mile,
                    "target_pace_min_mi": round(adjusted_pace, 2),
                    "notes": notes
                })
        
        return {
            "race": {
                "id": race.id,
                "name": race.name,
                "date": race.date.isoformat(),
                "distance_mi": race.distance_mi,
                "goal_time_seconds": race.goal_time_seconds,
                "goal_pace_min_mi": race.goal_pace_min_mi,
                "location": race.location,
                "course_elevation_gain_ft": race.course_elevation_gain_ft,
                "course_url": race.course_url
            },
            "pacing_plan": pacing_plan,
            "pacing_strategy": agent_pacing_strategy,  # Agent-generated strategic guidance
            "reddit_insights": reddit_insights_data.model_dump() if reddit_insights_data else None,
            "strategy_analysis": {
                "readiness_score": result.readiness_score if result else None,
                "activity_summary": result.activity_summary if result else "Analysis unavailable",
                "recovery_summary": result.recovery_summary if result else None,
                "insights": result.insights if result else ["Unable to generate insights at this time"],
                "recommendations": result.recommendations if result else ["Continue training consistently and maintain your goal pace in workouts"]
            } if result else {
                "readiness_score": None,
                "activity_summary": "Analysis unavailable",
                "recovery_summary": None,
                "insights": ["Unable to generate insights at this time"],
                "recommendations": ["Continue training consistently and maintain your goal pace in workouts"]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating race strategy: {str(e)}")


# ============================================================================
# STRAVA OAUTH & INTEGRATION ENDPOINTS
# ============================================================================

@app.get("/auth/strava/login")
def strava_login():
    """
    Redirect user to Strava OAuth authorization page
    """
    # Validate Strava credentials are configured
    from strava_client import STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET
    
    if not STRAVA_CLIENT_ID or not STRAVA_CLIENT_SECRET:
        # Redirect to settings with error message
        return RedirectResponse(url="/settings.html?strava=not_configured")
    
    # Get the base URL from environment or request
    base_url = os.getenv("BASE_URL", "http://localhost:8001")
    redirect_uri = f"{base_url}/auth/strava/callback"
    
    try:
        auth_url = StravaClient.get_authorization_url(redirect_uri, state="auth")
        return RedirectResponse(url=auth_url)
    except Exception as e:
        print(f"❌ Error generating Strava auth URL: {e}")
        return RedirectResponse(url="/settings.html?strava=error")


@app.get("/auth/strava/callback")
def strava_callback(code: str, db: Session = Depends(get_db_session)):
    """
    Handle Strava OAuth callback
    Exchange code for tokens and save to database
    """
    try:
        # Exchange code for tokens
        token_data = StravaClient.exchange_code_for_tokens(code)
        
        # Get or create user (single-user mode)
        user = db.query(User).filter(User.id == 1).first()
        if not user:
            user = User(id=1)
            db.add(user)
        
        # Update user with Strava data
        user.strava_user_id = token_data["athlete"]["id"]
        user.access_token = token_data["access_token"]
        user.refresh_token = token_data["refresh_token"]
        user.token_expires_at = token_data["expires_at"]
        
        db.commit()
        
        # Trigger initial sync of activities
        try:
            StravaClient.sync_recent_activities(user, db, days=30)
        except Exception as e:
            print(f"⚠️  Error syncing activities: {e}")
        
        # Redirect to settings page with success message
        return RedirectResponse(url="/settings.html?strava=connected")
    
    except Exception as e:
        print(f"❌ Error in Strava callback: {e}")
        # Provide more specific error messages
        error_msg = str(e).lower()
        if "invalid" in error_msg or "client_id" in error_msg:
            return RedirectResponse(url="/settings.html?strava=invalid_credentials")
        elif "code" in error_msg or "expired" in error_msg:
            return RedirectResponse(url="/settings.html?strava=expired")
        else:
            return RedirectResponse(url="/settings.html?strava=error")


@app.get("/api/races/{race_id}/training-plan")
def get_training_plan(race_id: int, db: Session = Depends(get_db_session)):
    """
    Get current training plan for a race.
    If no plan exists, generates one automatically.
    """
    from datetime import datetime, timedelta
    import json
    
    try:
        race = db.query(Race).filter(Race.id == race_id, Race.user_id == 1).first()
        if not race:
            raise HTTPException(status_code=404, detail="Race not found")
        
        # Check if plan exists
        plan = db.query(TrainingPlan).filter(
            TrainingPlan.race_id == race_id,
            TrainingPlan.user_id == 1
        ).order_by(TrainingPlan.version.desc()).first()
        
        # If no plan exists, generate one
        if not plan:
            # Get recent workouts for fitness assessment
            cutoff_date = datetime.now().date() - timedelta(days=90)
            workouts = db.query(Workout).filter(
                and_(
                    Workout.user_id == 1,
                    Workout.date >= cutoff_date,
                    Workout.type == "Run"
                )
            ).order_by(Workout.date.desc()).limit(30).all()
            
            # Use race-specific training preferences
            include_cross_training = race.include_cross_training if race.include_cross_training is not None else False
            preferred_workout_days = None
            if race.preferred_workout_days_csv:
                preferred_workout_days = [day.strip() for day in race.preferred_workout_days_csv.split(',') if day.strip()]
            
            # Generate plan with race-specific preferences
            plan_data = training_plan_generator_agent(race, workouts, db, include_cross_training, preferred_workout_days)
            
            if "error" in plan_data:
                raise HTTPException(status_code=400, detail=plan_data["error"])
            
            # Save plan to database
            # Use plan_start_date from plan_data if available, otherwise use today
            plan_start = datetime.fromisoformat(plan_data.get("plan_start_date", datetime.now().date().isoformat())).date() if plan_data.get("plan_start_date") else datetime.now().date()
            plan = TrainingPlan(
                user_id=1,
                race_id=race_id,
                plan_start_date=plan_start,
                plan_data=json.dumps(plan_data),
                version=1
            )
            db.add(plan)
            db.flush()
            
            # Save plan days
            for week in plan_data.get("weeks", []):
                for day_data in week.get("days", []):
                    day_date = datetime.fromisoformat(day_data["date"]).date()
                    pace_data = day_data.get("pace_min_mi", {})
                    
                    plan_day = TrainingPlanDay(
                        plan_id=plan.id,
                        date=day_date,
                        week_number=week["week_number"],
                        day_of_week=day_data.get("day_of_week"),
                        workout_type=day_data.get("workout_type", "rest"),
                        planned_distance_mi=day_data.get("distance_mi"),
                        planned_pace_min_mi_min=pace_data.get("min") if isinstance(pace_data, dict) else None,
                        planned_pace_min_mi_max=pace_data.get("max") if isinstance(pace_data, dict) else None,
                        planned_elevation_ft=day_data.get("elevation_ft"),
                        instructions=day_data.get("instructions")
                    )
                    db.add(plan_day)
            
            db.commit()
            db.refresh(plan)
        
        # Load plan data
        plan_structure = json.loads(plan.plan_data) if plan.plan_data else {}
        
        # Get plan days with completion status
        plan_days = db.query(TrainingPlanDay).filter(
            TrainingPlanDay.plan_id == plan.id
        ).order_by(TrainingPlanDay.date).all()
        
        # Build response with completion status
        weeks_response = []
        for week in plan_structure.get("weeks", []):
            week_days = []
            for day_data in week.get("days", []):
                day_date = datetime.fromisoformat(day_data["date"]).date()
                plan_day = next((pd for pd in plan_days if pd.date == day_date), None)
                
                day_response = {
                    **day_data,
                    "completed": plan_day.completed if plan_day else False,
                    "actual_workout_id": plan_day.actual_workout_id if plan_day else None
                }
                week_days.append(day_response)
            
            weeks_response.append({
                **week,
                "days": week_days
            })
        
        return {
            "plan_id": plan.id,
            "race_id": race_id,
            "version": plan.version,
            "generated_date": plan.plan_start_date.isoformat(),
            "plan_start_date": plan.plan_start_date.isoformat(),
            "last_adjusted": plan.last_adjusted_date.isoformat() if plan.last_adjusted_date else None,
            "last_adjustment_reason": plan.last_adjustment_reason,
            "weeks": weeks_response,
            "rationale": plan_structure.get("rationale"),
            "key_focus_areas": plan_structure.get("key_focus_areas", []),
            "has_existing_races": plan_structure.get("has_existing_races", False)
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error getting training plan: {str(e)}")


@app.post("/api/races/{race_id}/training-plan/generate")
def generate_training_plan(race_id: int, preferences: Optional[TrainingPlanPreferences] = Body(None), db: Session = Depends(get_db_session)):
    """
    Manually trigger training plan generation.
    Creates a new plan version.
    
    Args:
        race_id: Race ID to generate plan for
        preferences: Optional preferences for plan generation (cross-training, preferred days)
        db: Database session
    """
    from datetime import datetime, timedelta
    import json
    
    try:
        race = db.query(Race).filter(Race.id == race_id, Race.user_id == 1).first()
        if not race:
            raise HTTPException(status_code=404, detail="Race not found")
        
        # Get recent workouts
        cutoff_date = datetime.now().date() - timedelta(days=90)
        workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_date,
                Workout.type == "Run"
            )
        ).order_by(Workout.date.desc()).limit(30).all()
        
        # Get preferences: use provided preferences, or use race-specific preferences
        if preferences:
            include_cross_training = preferences.include_cross_training
            preferred_workout_days = preferences.preferred_workout_days
        else:
            # Use race-specific training preferences
            include_cross_training = race.include_cross_training if race.include_cross_training is not None else False
            preferred_workout_days = None
            if race.preferred_workout_days_csv:
                preferred_workout_days = [day.strip() for day in race.preferred_workout_days_csv.split(',') if day.strip()]
        
        # Generate plan with preferences
        plan_data = training_plan_generator_agent(race, workouts, db, include_cross_training, preferred_workout_days)
        
        if "error" in plan_data:
            raise HTTPException(status_code=400, detail=plan_data["error"])
        
        # Get existing plan to determine version
        existing_plan = db.query(TrainingPlan).filter(
            TrainingPlan.race_id == race_id,
            TrainingPlan.user_id == 1
        ).order_by(TrainingPlan.version.desc()).first()
        
        new_version = (existing_plan.version + 1) if existing_plan else 1
        
        # Create new plan
        # Use plan_start_date from plan_data if available
        plan_start = datetime.fromisoformat(plan_data.get("plan_start_date", datetime.now().date().isoformat())).date() if plan_data.get("plan_start_date") else datetime.now().date()
        plan = TrainingPlan(
            user_id=1,
            race_id=race_id,
            plan_start_date=plan_start,
            plan_data=json.dumps(plan_data),
            version=new_version
        )
        db.add(plan)
        db.flush()
        
        # Save plan days
        for week in plan_data.get("weeks", []):
            for day_data in week.get("days", []):
                day_date = datetime.fromisoformat(day_data["date"]).date()
                pace_data = day_data.get("pace_min_mi", {})
                
                plan_day = TrainingPlanDay(
                    plan_id=plan.id,
                    date=day_date,
                    week_number=week["week_number"],
                    day_of_week=day_data.get("day_of_week"),
                    workout_type=day_data.get("workout_type", "rest"),
                    planned_distance_mi=day_data.get("distance_mi"),
                    planned_pace_min_mi_min=pace_data.get("min") if isinstance(pace_data, dict) else None,
                    planned_pace_min_mi_max=pace_data.get("max") if isinstance(pace_data, dict) else None,
                    planned_elevation_ft=day_data.get("elevation_ft"),
                    instructions=day_data.get("instructions")
                )
                db.add(plan_day)
        
        db.commit()
        db.refresh(plan)
        
        return {
            "status": "success",
            "message": "Training plan generated successfully",
            "plan_id": plan.id,
            "version": plan.version
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error generating training plan: {str(e)}")


@app.post("/api/races/{race_id}/training-plan/adjust")
def adjust_training_plan(race_id: int, db: Session = Depends(get_db_session)):
    """
    Manually trigger training plan adjustment.
    Only adjusts if needed (user not on track).
    """
    from datetime import datetime, timedelta
    import json
    
    try:
        race = db.query(Race).filter(Race.id == race_id, Race.user_id == 1).first()
        if not race:
            raise HTTPException(status_code=404, detail="Race not found")
        
        # Get current plan
        plan = db.query(TrainingPlan).filter(
            TrainingPlan.race_id == race_id,
            TrainingPlan.user_id == 1
        ).order_by(TrainingPlan.version.desc()).first()
        
        if not plan:
            raise HTTPException(status_code=404, detail="No training plan found. Generate a plan first.")
        
        # Get recent workouts (last 14 days)
        cutoff_date = datetime.now().date() - timedelta(days=14)
        recent_workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == 1,
                Workout.date >= cutoff_date,
                Workout.type == "Run"
            )
        ).order_by(Workout.date.desc()).all()
        
        # Run adjustment agent
        adjustment_result = training_plan_adjustment_agent(plan, recent_workouts, race, db)
        
        if adjustment_result.get("status") == "error":
            raise HTTPException(status_code=500, detail=adjustment_result.get("message", "Error adjusting plan"))
        
        # If on track, no changes needed
        if adjustment_result.get("plan_unchanged"):
            plan.last_adjusted_date = datetime.now().date()
            plan.last_adjustment_reason = adjustment_result.get("message", "on_track")
            db.commit()
            
            return {
                "status": "on_track",
                "message": adjustment_result.get("message", "Training is on track. No adjustments needed."),
                "plan_unchanged": True
            }
        
        # If adjustments were made, create new version
        adjusted_plan_data = adjustment_result.get("adjusted_plan", {})
        if not adjusted_plan_data:
            raise HTTPException(status_code=500, detail="No adjusted plan data returned")
        
        # Create new plan version
        new_version = plan.version + 1
        today = datetime.now().date()
        
        new_plan = TrainingPlan(
            user_id=1,
            race_id=race_id,
            plan_start_date=plan.plan_start_date,  # Keep original start date
            plan_data=json.dumps(adjusted_plan_data),
            version=new_version,
            last_adjusted_date=today,
            last_adjustment_reason=", ".join(adjustment_result.get("adjustment_reasons", []))
        )
        db.add(new_plan)
        db.flush()
        
        # Save adjusted plan days
        for week in adjusted_plan_data.get("weeks", []):
            for day_data in week.get("days", []):
                day_date = datetime.fromisoformat(day_data["date"]).date()
                pace_data = day_data.get("pace_min_mi", {})
                
                # Check if this day was already completed in old plan
                old_plan_day = db.query(TrainingPlanDay).filter(
                    TrainingPlanDay.plan_id == plan.id,
                    TrainingPlanDay.date == day_date
                ).first()
                
                plan_day = TrainingPlanDay(
                    plan_id=new_plan.id,
                    date=day_date,
                    week_number=week["week_number"],
                    day_of_week=day_data.get("day_of_week"),
                    workout_type=day_data.get("workout_type", "rest"),
                    planned_distance_mi=day_data.get("distance_mi"),
                    planned_pace_min_mi_min=pace_data.get("min") if isinstance(pace_data, dict) else None,
                    planned_pace_min_mi_max=pace_data.get("max") if isinstance(pace_data, dict) else None,
                    planned_elevation_ft=day_data.get("elevation_ft"),
                    instructions=day_data.get("instructions"),
                    completed=old_plan_day.completed if old_plan_day else False,
                    actual_workout_id=old_plan_day.actual_workout_id if old_plan_day else None,
                    adjustment_reason=day_data.get("adjustment_reason")
                )
                db.add(plan_day)
        
        db.commit()
        db.refresh(new_plan)
        
        return {
            "status": "adjusted",
            "message": adjustment_result.get("message", "Plan adjusted successfully"),
            "plan_id": new_plan.id,
            "version": new_version,
            "adjustment_reasons": adjustment_result.get("adjustment_reasons", [])
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error adjusting training plan: {str(e)}")


@app.get("/api/training-plan/current")
def get_current_training_plan(db: Session = Depends(get_db_session)):
    """
    Get the active training plan (for upcoming race).
    Returns the plan for the next upcoming race.
    """
    from datetime import datetime
    
    try:
        today = datetime.now().date()
        
        # Find next upcoming race
        upcoming_race = db.query(Race).filter(
            Race.user_id == 1,
            Race.date >= today
        ).order_by(Race.date.asc()).first()
        
        if not upcoming_race:
            return {"status": "no_race", "message": "No upcoming races found"}
        
        # Get plan for this race
        plan = db.query(TrainingPlan).filter(
            TrainingPlan.race_id == upcoming_race.id,
            TrainingPlan.user_id == 1
        ).order_by(TrainingPlan.version.desc()).first()
        
        if not plan:
            return {
                "status": "no_plan",
                "race_id": upcoming_race.id,
                "race_name": upcoming_race.name,
                "message": "No training plan found. Generate a plan first."
            }
        
        # Return plan summary
        import json
        plan_structure = json.loads(plan.plan_data) if plan.plan_data else {}
        
        return {
            "status": "active",
            "plan_id": plan.id,
            "race_id": upcoming_race.id,
            "race_name": upcoming_race.name,
            "race_date": upcoming_race.date.isoformat(),
            "version": plan.version,
            "last_adjusted": plan.last_adjusted_date.isoformat() if plan.last_adjusted_date else None,
            "last_adjustment_reason": plan.last_adjustment_reason,
            "weeks_count": len(plan_structure.get("weeks", [])),
            "rationale": plan_structure.get("rationale")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting current training plan: {str(e)}")


@app.get("/api/reddit/config")
def get_reddit_config():
    """Check Reddit API configuration status"""
    is_configured = reddit_client.is_configured()
    
    config_status = {
        "configured": is_configured,
        "client_id_set": bool(os.getenv("REDDIT_CLIENT_ID")),
        "client_secret_set": bool(os.getenv("REDDIT_CLIENT_SECRET")),
        "user_agent_set": bool(os.getenv("REDDIT_USER_AGENT"))
    }
    
    if not is_configured:
        config_status["instructions"] = {
            "title": "Reddit API Setup Required",
            "steps": [
                "1. Go to https://www.reddit.com/prefs/apps",
                "2. Click 'create another app' or 'create app'",
                "3. Choose 'script' as the app type",
                "4. Fill in name (e.g., 'Race Strategy Planner') and description",
                "5. Set redirect URI to: http://localhost:8001/auth/reddit/callback",
                "6. Copy the client ID (under the app name) and secret",
                "7. Add to your .env file:",
                "   REDDIT_CLIENT_ID=your_client_id_here",
                "   REDDIT_CLIENT_SECRET=your_client_secret_here",
                "   REDDIT_USER_AGENT=race-strategy-planner/1.0",
                "8. Optional: Add REDDIT_USERNAME and REDDIT_PASSWORD for authenticated access"
            ]
        }
    
    return config_status


@app.get("/api/strava/config")
def strava_config():
    """
    Check if Strava API credentials are configured
    """
    from strava_client import STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET
    
    has_client_id = bool(STRAVA_CLIENT_ID)
    has_client_secret = bool(STRAVA_CLIENT_SECRET)
    is_configured = has_client_id and has_client_secret
    
    return {
        "configured": is_configured,
        "has_client_id": has_client_id,
        "has_client_secret": has_client_secret,
        "message": "Strava API credentials are configured" if is_configured else "Strava API credentials are missing. Please set STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET in your .env file."
    }


@app.get("/auth/strava/status")
def strava_status(db: Session = Depends(get_db_session)):
    """
    Check if user is connected to Strava
    """
    try:
        from strava_client import STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET
        
        # Check if credentials are configured
        if not STRAVA_CLIENT_ID or not STRAVA_CLIENT_SECRET:
            return {
                "connected": False,
                "configured": False,
                "message": "Strava API credentials not configured"
            }
        
        user = db.query(User).filter(User.id == 1).first()
        
        if user and user.strava_user_id and user.access_token:
            return {
                "connected": True,
                "configured": True,
                "strava_user_id": user.strava_user_id,
                "token_expires_at": user.token_expires_at
            }
        else:
            return {
                "connected": False,
                "configured": True
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking Strava status: {str(e)}")


@app.post("/auth/strava/disconnect")
def strava_disconnect(db: Session = Depends(get_db_session)):
    """
    Disconnect Strava account
    """
    try:
        user = db.query(User).filter(User.id == 1).first()
        
        if user:
            user.strava_user_id = None
            user.access_token = None
            user.refresh_token = None
            user.token_expires_at = None
            db.commit()
        
        return {
            "status": "success",
            "message": "Strava disconnected successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error disconnecting Strava: {str(e)}")


def match_workout_to_plan_day(workout: Workout, db: Session) -> None:
    """
    Match a completed workout to a training plan day if one exists.
    Updates the plan day with completion status.
    """
    from datetime import timedelta
    
    # Find active training plans
    today = datetime.now().date()
    active_plans = db.query(TrainingPlan).filter(
        TrainingPlan.user_id == workout.user_id,
        TrainingPlan.plan_start_date <= workout.date
    ).all()
    
    for plan in active_plans:
        # Check if workout date falls within plan range
        race = db.query(Race).filter(Race.id == plan.race_id).first()
        if not race or workout.date > race.date:
            continue
        
        # Find plan day for this date (allow ±1 day flexibility)
        plan_day = db.query(TrainingPlanDay).filter(
            TrainingPlanDay.plan_id == plan.id,
            TrainingPlanDay.date >= workout.date - timedelta(days=1),
            TrainingPlanDay.date <= workout.date + timedelta(days=1),
            TrainingPlanDay.workout_type != "rest"
        ).first()
        
        if plan_day and not plan_day.completed:
            # Match workout to plan day
            plan_day.completed = True
            plan_day.actual_workout_id = workout.id
            db.commit()


def trigger_plan_adjustment_if_needed(user_id: int, db: Session) -> Dict[str, Any]:
    """
    After Strava sync, check if any active training plans need adjustment.
    Only adjusts if user is not on track.
    """
    from datetime import datetime, timedelta
    
    today = datetime.now().date()
    
    # Find active training plans
    active_plans = db.query(TrainingPlan).filter(
        TrainingPlan.user_id == user_id
    ).all()
    
    adjustment_results = []
    
    for plan in active_plans:
        race = db.query(Race).filter(Race.id == plan.race_id).first()
        if not race or race.date < today:
            continue  # Skip past races
        
        # Get recent workouts (last 14 days)
        cutoff_date = today - timedelta(days=14)
        recent_workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == user_id,
                Workout.date >= cutoff_date,
                Workout.type == "Run"
            )
        ).order_by(Workout.date.desc()).all()
        
        # Run adjustment agent
        adjustment_result = training_plan_adjustment_agent(plan, recent_workouts, race, db)
        
        if adjustment_result.get("status") == "on_track":
            adjustment_results.append({
                "race_id": race.id,
                "race_name": race.name,
                "status": "on_track",
                "message": adjustment_result.get("message")
            })
        elif adjustment_result.get("status") == "adjusted":
            # Plan was adjusted - new version created
            adjustment_results.append({
                "race_id": race.id,
                "race_name": race.name,
                "status": "adjusted",
                "message": adjustment_result.get("message"),
                "adjustment_reasons": adjustment_result.get("adjustment_reasons", [])
            })
    
    return {
        "adjustments_made": len([r for r in adjustment_results if r.get("status") == "adjusted"]),
        "on_track": len([r for r in adjustment_results if r.get("status") == "on_track"]),
        "results": adjustment_results
    }


@app.post("/auth/strava/sync")
def strava_sync_now(days: int = Query(default=30), db: Session = Depends(get_db_session)):
    """
    Manually trigger sync of Strava activities.
    After syncing, matches workouts to plan days and triggers plan adjustment if needed.
    
    Args:
        days: Number of days to sync (default 30)
    """
    try:
        user = db.query(User).filter(User.id == 1).first()
        
        if not user or not user.access_token:
            raise HTTPException(status_code=400, detail="Strava not connected")
        
        new_count = StravaClient.sync_recent_activities(user, db, days=days)
        
        # Automatically re-classify all workouts with improved logic
        # Get goal race pace for better classification
        today = datetime.now().date()
        upcoming_race = db.query(Race).filter(
            Race.user_id == user.id,
            Race.date >= today
        ).order_by(Race.date.asc()).first()
        goal_race_pace = upcoming_race.goal_pace_min_mi if upcoming_race else None
        
        # Get all running workouts to re-classify
        all_workouts = db.query(Workout).filter(
            and_(
                Workout.user_id == user.id,
                Workout.type == "Run",
                Workout.strava_activity_id.isnot(None)
            )
        ).all()
        
        # Get fresh access token
        access_token = StravaClient.ensure_fresh_token(user, db)
        
        reclassified_count = 0
        for workout in all_workouts:
            try:
                # Fetch detailed activity from Strava
                detailed_activity = StravaClient.get_activity_details(access_token, int(workout.strava_activity_id))
                
                # Re-classify using the improved logic
                classification = classify_run_type_with_splits(detailed_activity, {}, goal_race_pace)
                
                # Update workout if classification changed
                if workout.workout_type != classification.get("workout_type"):
                    workout.workout_type = classification.get("workout_type", "unknown")
                    workout.workout_type_confidence = classification.get("confidence", 0.5)
                    reclassified_count += 1
            except Exception as e:
                # Skip workouts that can't be re-classified (e.g., deleted from Strava)
                print(f"⚠️  Could not re-classify workout {workout.id}: {e}")
                continue
        
        db.commit()
        
        # Match newly synced workouts to plan days
        if new_count > 0:
            # Get recently synced workouts
            cutoff_date = datetime.now().date() - timedelta(days=days)
            recent_workouts = db.query(Workout).filter(
                and_(
                    Workout.user_id == user.id,
                    Workout.date >= cutoff_date,
                    Workout.type == "Run"
                )
            ).all()
            
            # Match each workout to plan days
            for workout in recent_workouts:
                match_workout_to_plan_day(workout, db)
        
        # Trigger plan adjustment if needed
        adjustment_result = trigger_plan_adjustment_if_needed(user.id, db)
        
        message = f"Synced {new_count} new activities from Strava"
        
        if reclassified_count > 0:
            message += f". Re-classified {reclassified_count} workouts."
        
        if adjustment_result["adjustments_made"] > 0:
            message += f" Adjusted {adjustment_result['adjustments_made']} training plan(s)."
        elif adjustment_result["on_track"] > 0:
            message += f" Training plans are on track."
        
        return {
            "status": "success",
            "message": message,
            "new_activities": new_count,
            "plan_adjustments": adjustment_result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error syncing Strava activities: {str(e)}")




@app.get("/api/strava/debug")
def strava_debug(db: Session = Depends(get_db_session)):
    """
    Debug endpoint to see raw Strava data and diagnose sync issues
    """
    try:
        user = db.query(User).filter(User.id == 1).first()
        
        if not user or not user.access_token:
            return {
                "error": "Strava not connected",
                "solution": "Visit /auth/strava/login to connect your Strava account"
            }
        
        # Get fresh token
        access_token = StravaClient.ensure_fresh_token(user, db)
        
        # Fetch recent activities from Strava API (summary)
        activities = StravaClient.get_athlete_activities(
            access_token,
            per_page=10  # Just 10 for debugging
        )
        
        # Test detailed fetch for first activity to show calories
        detailed_activity = None
        if activities:
            try:
                detailed_activity = StravaClient.get_activity_details(access_token, activities[0]["id"])
            except Exception as e:
                print(f"Debug: Failed to fetch detailed activity: {e}")
        
        # Check database workouts
        db_workouts = db.query(Workout).filter(
            Workout.user_id == 1
        ).order_by(Workout.date.desc()).limit(10).all()
        
        return {
            "strava_connection": {
                "connected": True,
                "strava_user_id": user.strava_user_id,
                "token_expires_at": user.token_expires_at,
                "token_expired": user.token_expires_at < int(datetime.utcnow().timestamp()) if user.token_expires_at else True
            },
            "raw_strava_activities": [
                {
                    "id": a.get("id"),
                    "name": a.get("name"),
                    "type": a.get("type"),
                    "date": a.get("start_date"),
                    "distance_meters": a.get("distance"),
                    "distance_miles": round(a.get("distance", 0) / 1609.34, 2),
                    "moving_time_sec": a.get("moving_time"),
                    "duration_min": round(a.get("moving_time", 0) / 60, 1),
                    "average_heartrate": a.get("average_heartrate"),
                    "calories": a.get("calories")
                } for a in activities[:10]
            ],
            "detailed_activity_test": {
                "activity_id": detailed_activity.get("id") if detailed_activity else None,
                "calories": detailed_activity.get("calories") if detailed_activity else None,
                "kilojoules": detailed_activity.get("kilojoules") if detailed_activity else None,
                "has_detailed_data": detailed_activity is not None
            },
            "database_workouts": [
                {
                    "id": w.id,
                    "date": str(w.date),
                    "type": w.type,
                    "distance_mi": w.distance_mi,
                    "duration_min": w.duration_min,
                    "pace_min_mi": w.pace_min_mi,
                    "heart_rate_avg": w.heart_rate_avg,
                    "strava_activity_id": w.strava_activity_id
                } for w in db_workouts
            ],
            "diagnosis": {
                "strava_activities_fetched": len(activities),
                "database_workouts_stored": len(db_workouts),
                "total_database_workouts": db.query(Workout).filter(Workout.user_id == 1).count(),
                "issue_detected": _diagnose_sync_issue(len(activities), len(db_workouts)),
                "recommendation": _get_sync_recommendation(len(activities), len(db_workouts))
            }
        }
    except Exception as e:
        return {
            "error": str(e),
            "type": type(e).__name__,
            "solution": "Check server logs for detailed error"
        }


def _diagnose_sync_issue(strava_count: int, db_count: int) -> str:
    """Helper function to diagnose sync issues"""
    if strava_count == 0 and db_count == 0:
        return "No activities found in Strava OR no activities in date range"
    elif strava_count > 0 and db_count == 0:
        return "Activities exist in Strava but not syncing to database"
    elif strava_count == 0 and db_count > 0:
        return "Database has old workouts but no recent Strava activities"
    elif strava_count == db_count:
        return "Sync appears to be working correctly"
    elif db_count < strava_count:
        return "Some activities not synced (check deduplication or sync days parameter)"
    else:
        return "More database workouts than Strava activities (manual uploads?)"


def _get_sync_recommendation(strava_count: int, db_count: int) -> str:
    """Helper function to get sync recommendations"""
    if strava_count == 0 and db_count == 0:
        return "1. Check if you have activities on Strava.com 2. Try increasing days parameter: /auth/strava/sync?days=90"
    elif strava_count > 0 and db_count == 0:
        return "Run manual sync: curl -X POST https://your-domain.com/auth/strava/sync?days=90"
    elif strava_count > db_count:
        return "Run manual sync with more days: curl -X POST https://your-domain.com/auth/strava/sync?days=180"
    else:
        return "Sync is working! Check training progress at /training-progress.html"


# ============================================================================
# STRAVA WEBHOOK ENDPOINTS
# ============================================================================

@app.get("/webhooks/strava")
def strava_webhook_verify(
    hub_mode: str = Query(alias="hub.mode"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
    hub_challenge: str = Query(alias="hub.challenge")
):
    """
    Verify Strava webhook subscription
    """
    if hub_verify_token == STRAVA_WEBHOOK_VERIFY_TOKEN:
        return JSONResponse(content={"hub.challenge": hub_challenge})
    else:
        raise HTTPException(status_code=403, detail="Invalid verify token")


@app.post("/webhooks/strava")
async def strava_webhook_event(event: Dict[str, Any], db: Session = Depends(get_db_session)):
    """
    Handle Strava webhook events (activity created/updated)
    """
    try:
        object_type = event.get("object_type")
        aspect_type = event.get("aspect_type")
        object_id = event.get("object_id")
        owner_id = event.get("owner_id")
        
        # Only process activity events
        if object_type != "activity":
            return {"status": "ignored", "reason": "not an activity event"}
        
        # Only process create and update events
        if aspect_type not in ["create", "update"]:
            return {"status": "ignored", "reason": f"aspect_type {aspect_type} not handled"}
        
        # Find user by Strava user ID
        user = db.query(User).filter(User.strava_user_id == owner_id).first()
        
        if not user:
            return {"status": "ignored", "reason": "user not found"}
        
        # Get fresh access token
        access_token = StravaClient.ensure_fresh_token(user, db)
        
        # Fetch full activity details
        activity = StravaClient.get_activity_details(access_token, object_id)
        
        # Check if workout already exists
        existing = db.query(Workout).filter(
            Workout.strava_activity_id == str(object_id)
        ).first()
        
        if existing and aspect_type == "update":
            # Update existing workout
            workout_data = StravaClient.activity_to_workout(activity, user.id, db)
            existing.date = workout_data.date
            existing.type = workout_data.type
            existing.duration_min = workout_data.duration_min
            existing.distance_mi = workout_data.distance_mi
            existing.pace_min_mi = workout_data.pace_min_mi
            existing.calories_burned = workout_data.calories_burned
            existing.elevation_gain_ft = workout_data.elevation_gain_ft
            existing.heart_rate_avg = workout_data.heart_rate_avg
            existing.workout_type = workout_data.workout_type
            existing.workout_type_confidence = workout_data.workout_type_confidence
            
            # Update splits - delete old ones and add new ones
            db.query(WorkoutSplit).filter(WorkoutSplit.workout_id == existing.id).delete()
            
            # Match workout to plan day
            match_workout_to_plan_day(existing, db)
            
            # Trigger plan adjustment if needed (async, don't block webhook response)
            try:
                trigger_plan_adjustment_if_needed(user.id, db)
            except Exception as e:
                print(f"⚠️  Error triggering plan adjustment in webhook: {e}")
            StravaClient.store_workout_splits(activity, existing, db)
            db.commit()
            return {"status": "updated", "workout_id": existing.id}
        
        elif not existing and aspect_type == "create":
            # Create new workout
            workout = StravaClient.activity_to_workout(activity, user.id, db)
            db.add(workout)
            db.flush()
            
            # Fetch and save splits if available
            StravaClient.store_workout_splits(activity, workout, db)
            db.commit()
            
            # Match workout to plan day
            match_workout_to_plan_day(workout, db)
            
            # Trigger plan adjustment if needed (async, don't block webhook response)
            try:
                trigger_plan_adjustment_if_needed(user.id, db)
            except Exception as e:
                print(f"⚠️  Error triggering plan adjustment in webhook: {e}")
            
            return {"status": "created", "workout_id": workout.id}
        
        else:
            return {"status": "ignored", "reason": "workout already exists or wrong event type"}
    
    except Exception as e:
        print(f"❌ Error processing webhook event: {e}")
        db.rollback()
        # Return 200 to avoid Strava retrying
        return {"status": "error", "message": str(e)}


# ============================================================================
# WORKOUT SPLITS ENDPOINTS
# ============================================================================

@app.get("/api/workouts/{workout_id}/splits")
def get_workout_splits(workout_id: int, db: Session = Depends(get_db_session)):
    """
    Get splits/laps for a specific workout.
    If splits not in DB and workout has Strava ID, fetch from Strava.
    """
    workout = db.query(Workout).filter(Workout.id == workout_id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    # If splits not in DB, try to fetch from Strava
    if workout.strava_activity_id and not workout.splits:
        user = db.query(User).filter(User.id == workout.user_id).first()
        if user and user.access_token:
            try:
                access_token = StravaClient.ensure_fresh_token(user, db)
                activity = StravaClient.get_activity_details(access_token, int(workout.strava_activity_id))
                
                # Store splits in database
                StravaClient.store_workout_splits(activity, workout, db)
                db.commit()
            except Exception as e:
                print(f"⚠️ Failed to fetch splits from Strava: {e}")
    
    # Return splits
    splits = db.query(WorkoutSplit).filter(
        WorkoutSplit.workout_id == workout_id
    ).order_by(WorkoutSplit.split_number).all()
    
    return {
        "workout_id": workout_id,
        "splits": [
            {
                "split_number": split.split_number,
                "distance_mi": split.distance_mi,
                "duration_min": split.duration_min,
                "pace_min_mi": split.pace_min_mi,
                "elevation_gain_ft": split.elevation_gain_ft,
                "heart_rate_avg": split.heart_rate_avg
            }
            for split in splits
        ],
        "count": len(splits)
    }


# ============================================================================
# FILE UPLOAD ENDPOINTS
# ============================================================================

@app.post("/api/upload-data")
async def upload_data(file: UploadFile = File(...)):
    """
    Upload CSV/Excel file with health data
    """
    try:
        # Read file
        contents = await file.read()
        
        # Determine file type
        if file.filename.endswith('.csv'):
            df = pd.read_csv(pd.io.common.BytesIO(contents))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(pd.io.common.BytesIO(contents))
        else:
            raise HTTPException(status_code=400, detail="File must be CSV or Excel")
        
        # Validate required columns
        if 'date' not in df.columns:
            raise HTTPException(status_code=400, detail="Missing required column: date")
        
        # TODO: Parse and store data
        rows_processed = len(df)
        
        return {
            "status": "success",
            "message": f"Processed {rows_processed} rows",
            "filename": file.filename
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)


